"""Offline, descriptive response measurements. No provider calls or input writes.

Offsets are half-open Python Unicode code-point offsets into the exact source,
not UTF-8 bytes or UTF-16 units. Annotations are non-overlapping objects with
start/end/kind, optional exact text, and optional unwrap_blockquote for drafts.
Unannotated gaps default to assistant prose, or unknown when explicitly chosen.
Markdown code refines prose/draft ranges. Quotation syntax without attribution
is unknown, never proof of a draft or a true quotation. Explicit literal,
quotation, schema, code and unknown annotations are authoritative opaque ranges.

by_kind partitions source characters without overlap. drafts additionally keeps
each complete annotated container (including its internal code/unknown ranges),
so draft-container totals must not be added to by_kind. Words are NFC Unicode
letter/number runs, with internal ASCII/curly apostrophes retained. Hyphens and
underscores separate words. Source text is never normalized. Words split by an
annotation boundary can differ from total words. Lines use str.splitlines().
These are reading-volume observations, not fidelity, cost or usefulness scores.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys
import unicodedata
from typing import Any

import editorial

KINDS = ("prose", "draft", "code", "quotation", "literal", "unknown", "schema")
_WORDS = re.compile(r"[^\W_]+(?:['’][^\W_]+)*", re.UNICODE)
_FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
_QUOTE_LINE = re.compile(r"^[ \t]*>")
_QUOTED = re.compile(r'"[^"\n]*"|“[^”\n]*”|«[^»\n]*»')


def counts(text: str) -> dict[str, int]:
    """Count source characters/UTF-8 bytes/lines and NFC word runs."""
    return {"characters": len(text), "utf8_bytes": len(text.encode("utf-8")),
            "lines": len(text.splitlines()),
            "words": len(_WORDS.findall(unicodedata.normalize("NFC", text)))}


def _boolean(value: Any, name: str) -> None:
    if type(value) is not bool:
        raise ValueError(f"{name} must be a boolean")


def _schema(text: str) -> None:
    try:
        value = json.loads(text, parse_constant=_reject_constant,
                           object_pairs_hook=_unique_object)
    except (ValueError, RecursionError) as exc:
        raise ValueError("schema segment must contain valid JSON") from exc
    if not isinstance(value, (dict, list)):
        raise ValueError("schema segment must contain a JSON object or array")


def _annotations(text: str, annotations: Any) -> list[dict[str, Any]]:
    if annotations is None:
        return []
    if not isinstance(annotations, list):
        raise ValueError("annotations must be an array")
    result = []
    for item in annotations:
        if not isinstance(item, dict) or set(item) - {"start", "end", "kind", "text", "unwrap_blockquote"}:
            raise ValueError("annotation must be an object with supported fields")
        start, end, kind = (item.get(key) for key in ("start", "end", "kind"))
        if type(start) is not int or type(end) is not int or not 0 <= start < end <= len(text):
            raise ValueError("annotation start/end must be nonempty in-range integer offsets")
        if kind not in KINDS:
            raise ValueError("annotation kind is invalid")
        if "text" in item and item["text"] != text[start:end]:
            raise ValueError("annotation text does not match the source offsets")
        unwrap = item.get("unwrap_blockquote", False)
        _boolean(unwrap, "unwrap_blockquote")
        if unwrap and kind != "draft":
            raise ValueError("unwrap_blockquote is supported only for draft annotations")
        if kind == "schema":
            _schema(text[start:end])
        result.append(dict(item))
    result.sort(key=lambda item: item["start"])
    if any(left["end"] > right["start"] for left, right in zip(result, result[1:])):
        raise ValueError("annotation ranges overlap")
    return result


def _unwrap(text: str, unwrap: bool) -> tuple[str, list[int]]:
    if not unwrap:
        return text, list(range(len(text)))
    content, mapping, offset = [], [], 0
    for line in text.splitlines(keepends=True):
        marker = re.match(r"^[ \t]*> ?", line)
        if not marker and line.strip():
            raise ValueError("unwrap_blockquote requires one blockquote marker on each nonempty line")
        skip = marker.end() if marker else 0
        content.append(line[skip:])
        mapping.extend(range(offset + skip, offset + len(line)))
        offset += len(line)
    return "".join(content), mapping


def _lexical(text: str) -> tuple[list[tuple[int, int, str]], list[dict[str, Any]]]:
    """Recognize bounded Markdown code and expose unresolved quotation syntax."""
    spans, issues = [], []
    lines, offset, index = text.splitlines(keepends=True), 0, 0
    while index < len(lines):
        line = lines[index]
        body = line.rstrip("\r\n")
        opener = _FENCE.fullmatch(body)
        if opener:
            fence = opener[1]
            if fence[0] == "`" and "`" in opener[2]:
                spans.append((offset, len(text), "unknown"))
                issues.append({"code": "malformed-fence", "start": offset, "end": len(text)})
                break
            closing = re.compile(r" {0,3}" + re.escape(fence[0]) + "{" + str(len(fence)) + r",}[ \t]*")
            end, cursor = offset + len(line), index + 1
            while cursor < len(lines) and not closing.fullmatch(lines[cursor].rstrip("\r\n")):
                end += len(lines[cursor])
                cursor += 1
            if cursor == len(lines):
                spans.append((offset, len(text), "unknown"))
                issues.append({"code": "unclosed-fence", "start": offset, "end": len(text)})
                break
            end += len(lines[cursor])
            spans.append((offset, end, "code"))
            offset, index = end, cursor + 1
            continue
        if _QUOTE_LINE.match(line):
            spans.append((offset, offset + len(line), "unknown"))
            issues.append({"code": "ambiguous-quotation", "start": offset, "end": offset + len(line)})
        offset += len(line)
        index += 1

    # Only scan gaps: quoted strings inside code are part of the code payload.
    gaps, cursor = [], 0
    for start, end, _ in spans:
        gaps.append((cursor, start))
        cursor = end
    gaps.append((cursor, len(text)))
    for start, end in gaps:
        cursor = start
        while cursor < end:
            tick = re.search(r"`+", text[cursor:end])
            if tick is None:
                break
            opening = cursor + tick.start()
            run = tick.group()
            close = re.search(r"(?<!`)" + re.escape(run) + r"(?!`)", text[opening + len(run):end])
            if close is None:
                cursor = opening + len(run)
                continue
            closing = opening + len(run) + close.end()
            spans.append((opening, closing, "code"))
            cursor = closing
        code = sorted((s, e) for s, e, kind in spans if kind == "code" and start <= s < end)
        cursor = start
        for left, right in code + [(end, end)]:
            for match in _QUOTED.finditer(text, cursor, left):
                spans.append((match.start(), match.end(), "unknown"))
                issues.append({"code": "ambiguous-quotation", "start": match.start(), "end": match.end()})
            cursor = right
    return sorted(spans), issues


def _check(text: str, tokens: list[str]) -> dict[str, Any]:
    # Prevent editorial's automatic JSON exemption. Schema attribution here is
    # explicit. The harmless prefix contributes no banned token or em dash.
    return editorial.check("#\n" + text, tokens)


def measure_response(text: str, *, annotations: list[dict[str, Any]] | None = None,
                     default_kind: str = "prose", output_schema: bool = False,
                     truncated: bool = False, tokens: list[str] | None = None) -> dict[str, Any]:
    """Return exact source partitions, explicit draft containers and observations.

    No quote-wrapper removal is inferred. `unwrap_blockquote: true` removes one
    level only for the annotated draft's content/editorial view. Raw partitions
    always preserve the original source. Invalid annotations raise ValueError.
    """
    if not isinstance(text, str):
        raise ValueError("response must be a string")
    _boolean(output_schema, "output_schema")
    _boolean(truncated, "truncated")
    if default_kind not in ("prose", "unknown"):
        raise ValueError("default_kind must be prose or unknown")
    annotations = _annotations(text, annotations)
    if output_schema:
        if annotations:
            raise ValueError("output_schema cannot be combined with segment annotations")
        _schema(text)
        annotations = [{"start": 0, "end": len(text), "kind": "schema"}]
    if tokens is None:
        tokens = editorial.banned_tokens()
    if not isinstance(tokens, list) or not tokens or any(not isinstance(token, str) or not token for token in tokens):
        raise ValueError("tokens must be a nonempty array of nonempty strings")

    segments, drafts, issues, checks = [], [], [], []

    def add(start: int, end: int, kind: str, source: str) -> None:
        if start < end:
            body = text[start:end]
            segments.append({"start": start, "end": end, "kind": kind,
                             "source": source, "text": body, "counts": counts(body)})

    def partition(start: int, end: int, kind: str, source: str, unwrap: bool = False) -> None:
        body = text[start:end]
        if kind not in ("prose", "draft"):
            add(start, end, kind, source)
            return
        view, mapping = _unwrap(body, unwrap)
        lexical, local_issues = _lexical(view)
        for issue in local_issues:
            issues.append({**issue, "start": start + mapping[issue["start"]],
                           "end": start + mapping[issue["end"] - 1] + 1})
        cursor = start
        for left, right, child_kind in lexical:
            left, right = start + mapping[left], start + mapping[right - 1] + 1
            add(cursor, left, kind, source)
            add(left, right, child_kind, "markdown")
            cursor = right
        add(cursor, end, kind, source)
        if kind == "draft":
            checked = _check(view, tokens)
            drafts.append({"start": start, "end": end, "text": body,
                           "content": view, "counts": counts(body), "editorial": checked})
            checks.append(checked)

    cursor = 0
    for item in annotations:
        partition(cursor, item["start"], default_kind, "default")
        partition(item["start"], item["end"], item["kind"], "annotation", item.get("unwrap_blockquote", False))
        cursor = item["end"]
    partition(cursor, len(text), default_kind, "default")
    checks.extend(_check(segment["text"], tokens) for segment in segments if segment["kind"] == "prose")
    if truncated:
        issues.append({"code": "truncated", "start": 0, "end": len(text)})
    if not text.strip():
        issues.append({"code": "empty-response", "start": 0, "end": len(text)})
    by_kind = {kind: counts("".join(segment["text"] for segment in segments if segment["kind"] == kind))
               for kind in KINDS}
    # Concatenating distant ranges could join words. Count each range separately.
    for kind in KINDS:
        by_kind[kind]["words"] = sum(segment["counts"]["words"] for segment in segments if segment["kind"] == kind)
    incomplete = any(issue["code"] in ("empty-response", "truncated", "unclosed-fence", "malformed-fence")
                     for issue in issues)
    return {"schema_version": 1, "text": text, "status": "incomplete" if incomplete else "complete",
            "total": counts(text), "by_kind": by_kind, "segments": segments, "drafts": drafts,
            "issues": sorted(issues, key=lambda issue: (issue["start"], issue["code"])),
            "editorial": {"exempt": "output-schema" if output_schema else None,
                          "em_dashes": sum(check["em_dashes"] for check in checks),
                          "banned": [token for check in checks for token in check["banned"]]},
            "fidelity": "NOT_MEASURED", "cost": "NOT_MEASURED"}


def _reject_constant(value: str) -> None:
    raise ValueError(f"non-finite JSON constant: {value}")


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def load_jsonl(path: Path | str) -> list[dict[str, Any]]:
    """Read strict JSON objects. Blank lines are ignored, never rewritten."""
    rows = []
    for number, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line, parse_constant=_reject_constant, object_pairs_hook=_unique_object)
            if not isinstance(row, dict):
                raise ValueError("response row must be an object")
            rows.append(row)
        except (ValueError, RecursionError) as exc:
            raise ValueError(f"{path}:{number}: {exc}") from exc
    return rows


def measure_records(rows: list[dict[str, Any]], *, tokens: list[str] | None = None) -> dict[str, Any]:
    """Measure validated rows, preserving response metadata beside metrics.

    Each row requires string response. Optional annotations/default_kind/
    output_schema/truncated use measure_response's contract. Other row fields
    are opaque metadata, such as case_id, condition, trial or provider evidence.
    A bad row rejects the complete batch before the CLI prints any JSON.
    """
    if not isinstance(rows, list):
        raise ValueError("responses must be an array")
    measured = []
    for index, row in enumerate(rows, 1):
        if not isinstance(row, dict) or not isinstance(row.get("response"), str):
            raise ValueError(f"response row {index} requires a string response")
        if "metrics" in row:
            raise ValueError(f"response row {index} uses reserved field metrics")
        options = {key: row[key] for key in ("annotations", "default_kind", "output_schema", "truncated") if key in row}
        try:
            report = measure_response(row["response"], tokens=tokens, **options)
        except ValueError as exc:
            raise ValueError(f"response row {index}: {exc}") from exc
        measured.append({**row, "metrics": report})
    return {"schema_version": 1, "responses": measured, "fidelity": "NOT_MEASURED", "cost": "NOT_MEASURED"}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--jsonl", action="store_true", help="validated response objects rather than a text file")
    parser.add_argument("--annotations", type=Path, help="JSON array of explicit source annotations (text input only)")
    parser.add_argument("--default-kind", choices=("prose", "unknown"), default="prose")
    parser.add_argument("--output-schema", action="store_true")
    parser.add_argument("--truncated", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.jsonl:
            if args.annotations or args.output_schema or args.truncated or args.default_kind != "prose":
                raise ValueError("JSONL measurement options belong in each response row")
            report = measure_records(load_jsonl(args.input))
        else:
            annotations = None
            if args.annotations:
                annotations = json.loads(args.annotations.read_text(encoding="utf-8"),
                                         parse_constant=_reject_constant, object_pairs_hook=_unique_object)
            # read_text's universal newline conversion would invalidate offsets.
            text = args.input.read_bytes().decode("utf-8")
            report = measure_response(text, annotations=annotations, default_kind=args.default_kind,
                                      output_schema=args.output_schema, truncated=args.truncated)
        print(json.dumps(report, ensure_ascii=False, allow_nan=False, indent=2))
    except (OSError, UnicodeError, ValueError, RecursionError) as exc:
        parser.exit(2, f"response metrics: {exc}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
