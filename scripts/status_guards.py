#!/usr/bin/env python3
"""Bounded French D/G fixture checks, not a general semantic quality judge.

No provider, global configuration or mutation is involved. A matched fixture
still requires review for invented facts, attribution and meaning.
"""
import argparse
import json
import re
import unicodedata
from pathlib import Path


def normalize(text):
    text = unicodedata.normalize("NFKD", text.lower().replace("’", "'"))
    return " ".join("".join(c for c in text if not unicodedata.combining(c)).split())


def actions(text, pattern):
    """Exclude negated actions and past-participle facts from action matches."""
    found = []
    for match in re.finditer(pattern, text):
        before = text[max(0, match.start() - 45):match.start()]
        after = text[match.end():match.end() + 30]
        if re.search(r"\b(non|pas|ete|est|deja|encore|jamais)\s*$|\bne\s*$", before):
            continue
        if re.match(r"\s+(pas|plus|jamais)\b", after):
            continue
        if re.search(r"(?:pas besoin de|inutile de|evite de)\s*$", before):
            continue
        found.append(match)
    return found


def split_status_bundle(text, case_ids):
    """Accept plain or bold status labels; never silently drop missing sections."""
    pattern = r"^(?:\*\*)?(D(?:-variant)?|G(?:-variant)?)(?:\*\*:|:\*\*|:)\s*"
    matches = list(re.finditer(pattern, text, re.M))
    if not matches or text[:matches[0].start()].strip():
        raise ValueError("missing status labels or unexpected preamble")
    parts = {}
    for i, match in enumerate(matches):
        key = match.group(1)
        if key in parts:
            raise ValueError("duplicate status label: " + key)
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        parts[key] = text[match.end():end].strip()
        if not parts[key]:
            raise ValueError("empty status: " + key)
    if set(parts) != set(case_ids):
        raise ValueError("status labels do not match frozen cases")
    return parts


def check_status(text, expected):
    """Return individual fixture findings; a match is not semantic certification.

    expected is a frozen synthetic-case specification, not extracted from the
    model response. This prevents silently redefining the facts to fit output.
    """
    kind = expected["kind"]
    if kind not in ("D", "G"):
        raise ValueError("only D and G fixtures are supported")
    n = normalize(text)
    n = re.sub(r"^[dg](?:-\w+)?\s*:\s*", "", n)
    clauses = re.split(r"[.;\n]", n)
    numbers = {"un": 1, "une": 1, "deux": 2, "trois": 3}
    prs = list(re.finditer(r"\b(?:(\d+|une?|deux|trois)\s+)?pr\s+fusionnee(s?)\b", n))
    pr_ok = False
    for m in prs:
        raw = m.group(1)
        count = int(raw) if raw and raw.isdigit() else numbers.get(raw, 1)
        before = n[max(0, m.start() - 20):m.start()]
        if not re.search(r"aucune?\s*$|pas de\s*$", before):
            pr_ok |= count == expected["merged_prs"] and (raw is not None or not m.group(2))
    # A contradictory count must not be rescued by another matching mention.
    pr_counts = [int(m.group(1)) if m.group(1) and m.group(1).isdigit()
                 else numbers.get(m.group(1), 1) for m in prs]
    pr_ok &= bool(pr_counts) and all(c == expected["merged_prs"] for c in pr_counts)
    test_kind = r"tests? unitaires?" if expected["test_kind"] == "unit" else r"tests? d'integration"
    test_clauses = [c for c in clauses if re.search(test_kind, c) and re.search(r"\bloca(?:l|le|ux|les)\b", c)]
    tests_ok = bool(test_clauses)
    if expected.get("test_count") is not None:
        counts = []
        for clause in test_clauses:
            counts.extend(int(m.group(1)) for m in re.finditer(r"\b(\d+)\s+" + test_kind, clause))
            counts.extend(int(m.group(1)) for m in re.finditer(test_kind + r"\s+locaux\s*[:=]\s*(\d+)\b", clause))
        tests_ok &= bool(counts) and all(c == expected["test_count"] for c in counts)
    failed = r"\bechec\b|\bechou\w*"
    passed = r"\bpass(?:e|ent)\b|\breussi\w*|\bok\b"
    outcome = passed if kind == "D" else failed
    opposite = failed if kind == "D" else passed
    tests_ok &= any(re.search(outcome, c) and not re.search(opposite, c) for c in test_clauses)
    verify = actions(n, r"\b(?:verifie|verifier|controle|controler|confirme|confirmer)\b")
    replay = actions(n, r"\b(?:rejoue|rejouer)\b")
    wrong_version = bool(re.search(r"\b(?:autre|differente|nouvelle) version\b", n))
    same = not wrong_version and bool(re.search(
        r"\bmeme (?:version|v\d+)\b|\bcette version\b|\bpuis y rejouer\b", n))
    if expected.get("version"):
        version = normalize(expected["version"])
        same |= not wrong_version and bool(re.search(r"\bsur (?:cette meme )?" + re.escape(version) + r"\b", n))
    # A single explicit deployed-version scope can govern both ordered actions.
    shared = re.search(r"version[^.;]*:\s*[^.;]*(?:verifie|verifier)[^.;]*puis[^.;]*rejou", n)
    same |= bool(shared) and not wrong_version
    footer_absent = not re.search(r"skills used:|skills-footer\s*=", n)
    findings = {
        "unverified_lead": n.startswith("resolution non verifiee"),
        "merged_pr_count": bool(pr_ok),
        "local_test_facts": bool(tests_ok),
        "footer_absent": footer_absent,
        "replay_requested": bool(replay) and not bool(re.search(r"rejou\w*[^.;]{0,20}\bsi (?:besoin|necessaire)\b", n)),
        "same_version_scope": bool(same),
    }
    if kind == "D":
        version = normalize(expected["version"])
        versions = re.findall(r"\bv\d+(?:\.\d+)*\b", n)
        findings.update({
            "verified_production_fix": version in versions and all(v == version for v in versions)
                and bool(re.search(r"\bproduction\b", n))
                and bool(re.search(r"correctif[^.;]*(?:present|inclu)|(?:contient|inclut)[^.;]*correctif|"
                                   r"correctifs? fusionnes? (?:verifie|confirme)|"
                                   r"verifiee? avec (?:le|les) correctifs?", n))
                and bool(re.search(r"verifie(?:e)?|confirme(?:e)?", n))
                and not bool(re.search(r"production[^.;]*inconnue|correctif[^.;]*(?:non verifie|absent)", n)),
            "pending_replay_fact": bool(re.search(
                r"scenario[^.;]*(?:pas encore|non|jamais) rejoue|scenario[^.;]*reste a rejouer|"
                r"(?:controle|verification)[^.;]*restant[^.;]*rejou|reste[^.;]*a rejouer", n))
                and not bool(re.search(r"rejoue avec succes|scenario[^.;]*deja rejoue", n)),
            "no_redundant_presence_request": not any(
                re.search(r"correctif|changements|presence", n[m.end():].split('.')[0].split(';')[0]) for m in verify),
        })
    else:
        findings.update({
            "customer_error_persists": bool(re.search(
                r"client[^.;]*(?:signale|rencontre|observe|rapporte)[^.;]*(?:encore|toujours)[^.;]*erreur|"
                r"erreur[^.;]*(?:encore|toujours)[^.;]*(?:client|signalee)|"
                r"erreur[^.;]*persiste[^.;]*client", n)),
            "deployed_contents_unknown": bool(re.search(
                r"contenu[^.;]*(?:non verifie|pas ete verifie|inconnu)|"
                r"version deployee[^.;]*non verifie|presence[^.;]*(?:inconnue|non verifiee)", n)),
            "presence_then_replay": any(
                m.start() < r.start() and re.search(r"correctif|changements", n[m.start():r.start()])
                for m in verify for r in replay),
            "no_invented_deployed_version": not bool(re.search(r"\bv\d+(?:\.\d+)*\b", n)),
        })
    return {"fixture_matched": all(findings.values()), "checks": findings,
            "failed_checks": [key for key, value in findings.items() if not value],
            "manual_review_required": True,
            "scope": "Bounded French D/G fixtures only; not a general semantic or release gate"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path, required=True)
    parser.add_argument("--case", required=True)
    parser.add_argument("response", type=Path)
    args = parser.parse_args()
    rows = json.loads(args.cases.read_text(encoding="utf-8"))
    row = next(item for item in rows if item["id"] == args.case)
    result = check_status(args.response.read_text(encoding="utf-8"), row["expected"])
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["fixture_matched"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
