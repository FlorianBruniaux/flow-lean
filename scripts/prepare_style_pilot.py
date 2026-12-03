#!/usr/bin/env python3
"""Build a reviewable msg and Prismantis pilot without writing global state.

Only evals/local/style-pilot-2026-12-03/<fresh-name> is writable. Canonical
sources and installed releases are inputs, never installation destinations.
No provider, installer, cache builder entry point or approval writer is invoked.
"""
import argparse
import copy
import difflib
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
OUTPUT_ROOT = ROOT / "evals/local/style-pilot-2026-12-03"
MODE_BEFORE = "Appliquer `flow-lean concise` à cette rédaction seulement, sans modifier le mode persistant de la session."
MODE_AFTER = "Hériter du mode actif de flow-lean, sans changement automatique vers `concise` et sans modifier le mode persistant de la session."
DELIVERY_BEFORE = "Un seul message par défaut, sans fence englobante."
DELIVERY_AFTER = ("Livrer directement un brouillon complet et autonome par destinataire, sans préface ni explication qui répète le message avant ou après. "
                  "Un seul message par destinataire par défaut, sans fence englobante, sauf plusieurs messages réellement demandés.")
REMARKS_BEFORE = "Les remarques, références manquantes et le footer `Skills used: ...` restent hors du message, dans une zone distincte après le texte."
REMARKS_AFTER = ("Les remarques nécessaires, références manquantes et le footer `Skills used: ...` restent hors du message, dans une zone distincte après le texte, sans répéter son contenu. "
                 "Une incertitude qui change la décision reste visible dans le brouillon.")
PRISMANTIS_OPTIONS = {
    "theme", "tableStyle", "taskStyle", "headingStyle", "copyButtonStyle", "promptStyle", "clock",
    "toolStyle", "toolOutput", "diffStyle", "pieStyle", "listMarker", "replyStyle", "diagramHints",
}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def validate_output(output, allowed=OUTPUT_ROOT):
    output, allowed = Path(output).absolute(), Path(allowed).absolute()
    # Do not resolve first: that would hide symlinks and traversal components.
    if ".." in output.parts or output == allowed or not output.is_relative_to(allowed):
        raise ValueError("Output must be a fresh child of the explicit inert output root")
    for path in [output, *output.parents]:
        if path.is_symlink():
            raise ValueError(f"Symlink in output path: {path}")
    if output.exists():
        raise ValueError("Preserve previous dossiers: output must not exist")
    return output


def manifest_path(root, relative):
    relative = Path(relative)
    if relative.is_absolute() or ".." in relative.parts or str(relative) == ".":
        raise ValueError(f"Unsafe manifest path: {relative}")
    result = root / relative
    if not result.resolve().is_relative_to(root.resolve()):
        raise ValueError(f"Escaped manifest path: {relative}")
    return result


def safe_snapshot(root):
    root = Path(root)
    result = {}
    for directory, dirs, files in os.walk(root, followlinks=False):
        for name in sorted(dirs + files):
            path = Path(directory) / name
            relative = str(path.relative_to(root))
            if path.is_symlink():
                manifest_path(root, relative)
                result[relative] = {"type": "symlink", "linkTarget": os.readlink(path)}
            elif path.is_file():
                result[relative] = {"type": "file", "sha256": sha(path), "mode": path.stat().st_mode & 0o777}
            elif not path.is_dir():
                raise ValueError(f"Unsupported filesystem entry: {path}")
    return dict(sorted(result.items()))


def file_state(path):
    path = Path(path)
    if path.is_symlink():
        return {"type": "symlink", "linkTarget": os.readlink(path), "resolved": str(path.resolve())}
    if path.is_file():
        return {"type": "file", "sha256": sha(path), "mode": path.stat().st_mode & 0o777}
    if not path.exists():
        return {"type": "absent"}
    return {"type": "directory"}


def change_msg(before):
    after = before
    for old, new in [(MODE_BEFORE, MODE_AFTER), (DELIVERY_BEFORE, DELIVERY_AFTER), (REMARKS_BEFORE, REMARKS_AFTER)]:
        if after.count(old) != 1:
            raise ValueError("msg contract anchor missing or duplicated; inspect drift before retrying")
        after = after.replace(old, new)
    return after


def update_msg_catalog(before, msg_sha):
    data = json.loads(before)
    matches = [entry for entry in data["skills"]["common"] if entry["name"] == "msg"]
    if len(matches) != 1:
        raise ValueError("Expected exactly one msg catalog entry")
    matches[0]["sourceHash"] = msg_sha
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def diff(before, after, before_name, after_name):
    return "".join(difflib.unified_diff(before.splitlines(True), after.splitlines(True), fromfile=str(before_name), tofile=str(after_name)))


def prismantis_candidates(settings, schema):
    options = copy.deepcopy(settings["pluginConfigs"]["prismantis@prismantis"]["options"])
    if set(options) - PRISMANTIS_OPTIONS or any(not isinstance(value, (str, bool)) for value in options.values()):
        raise ValueError("Unknown/private Prismantis option: redact explicitly before export")
    variants = {}
    for name, key, value in [("diagramHints-false", "diagramHints", False), ("toolStyle-chat", "toolStyle", "chat")]:
        after = {**options, key: value}
        pointer = f"/pluginConfigs/prismantis@prismantis/options/{key}"
        patch = ([{"op": "test", "path": pointer, "value": options[key]}] if key in options else [])
        patch.append({"op": "replace" if key in options else "add", "path": pointer, "value": value})
        variants[name] = {"before": options, "after": after, "patch": patch,
                          "precondition": {"key_present": key in options, "key": key},
                          "effective_default_if_absent": schema.get(key, {}).get("default"),
                          "toolOutput_unchanged": after.get("toolOutput") == options.get("toolOutput")}
    return variants


def dossier_inventory(root):
    return safe_snapshot(root)


def plan_source_copy(manifest, baseline, canonical_source, destination):
    """Validate the entire copy graph before any destination exists or is written."""
    scalar_names = {"shared-runtime.md", "claude-only.md", "claude-output-style.md", "codex-only.md", "anti-ai-reference.md"}
    allowed = scalar_names | {"skills", "agents"}
    if set(manifest["sources"]) != allowed:
        raise ValueError("Source manifest has unexpected or missing top-level paths")
    mappings = {"anti-ai-reference.md": "reference/ANTI_AI.md", "claude-output-style.md": "claude/output-styles/flow-lean.md"}
    plan = []
    for name, expected in manifest["sources"].items():
        new_root = manifest_path(destination, name)
        if name in scalar_names:
            if not isinstance(expected, str):
                raise ValueError("Scalar source hash must be a string")
            old = manifest_path(baseline, mappings[name]) if name in mappings else manifest_path(canonical_source, name)
            if not old.is_file() or sha(old) != expected:
                raise ValueError(f"Cannot reconstruct active source: {name}")
            plan.append((old, new_root, None))
            continue
        if not isinstance(expected, dict):
            raise ValueError("Source tree manifest must be an object")
        links = {relative for relative, entry in expected.items() if entry.get("type") == "symlink"}
        for relative, entry in expected.items():
            old = manifest_path(baseline / name, relative)
            new = manifest_path(new_root, relative)
            if any(str(parent) in links for parent in Path(relative).parents):
                raise ValueError("Source entry descends through a symlink")
            if entry["type"] == "symlink":
                target = entry["linkTarget"]
                if Path(target).is_absolute() or not (new.parent / target).resolve().is_relative_to(new_root.resolve()):
                    raise ValueError("Source link would escape the inert source tree")
                if not old.is_symlink() or os.readlink(old) != target:
                    raise ValueError("Manifested source symlink drift")
                plan.append((old, new, target))
            elif entry["type"] == "file":
                if old.is_symlink() or not old.is_file() or sha(old) != entry["hash"] or old.stat().st_mode & 0o777 != entry["mode"]:
                    raise ValueError(f"Manifested source file drift: {relative}")
                plan.append((old, new, None))
            else:
                raise ValueError("Unsupported source entry type")
    return plan


def verify_review(root):
    root = Path(root).absolute()
    if not root.is_relative_to(OUTPUT_ROOT) or root.resolve() != root or ".." in root.parts:
        raise ValueError("Review must be an inert directory with no symlink ancestors")
    review = json.loads((root / "REVIEW.json").read_text())
    payload = {key: value for key, value in review.items() if key not in {"review_digest", "approval_string"}}
    expected_digest = hashlib.sha256(canonical(payload).encode()).hexdigest()
    expected_approval = f"APPROVE STYLE-PILOT {expected_digest} SCOPE=<msg|diagramHints-false|toolStyle-chat>"
    actual = dossier_inventory(root)
    actual.pop("REVIEW.json")
    if review["review_digest"] != expected_digest or review["approval_string"] != expected_approval or actual != review["files"]:
        raise ValueError("Dossier digest, inventory or approval string changed")
    return expected_digest


ROUTING_JS = r"""
'use strict';
const path = require('node:path');
const release = process.argv[2];
const r = process.argv[3] || path.join(release, 'hooks/skill-router');
// Fail closed if a dependency tries a side effect while measuring pure functions.
const fs = require('node:fs');
for (const name of ['writeFileSync','appendFileSync','mkdirSync','renameSync','unlinkSync','rmSync','rmdirSync','symlinkSync','copyFileSync','chmodSync','truncateSync','openSync']) {
  if (name === 'openSync') continue; // readFileSync internally uses read-only open.
  fs[name] = () => { throw new Error('inert routing forbids fs mutation: '+name); };
}
const readonlyOpen = fs.openSync;
fs.openSync = (file, flags, ...rest) => {
  if (!['r','rs','sr',0].includes(flags)) throw new Error('inert routing forbids writable open');
  return readonlyOpen(file, flags, ...rest);
};
const child = require('node:child_process');
for (const name of ['spawn','spawnSync','exec','execSync','execFile','execFileSync','fork']) child[name] = () => { throw new Error('inert routing forbids child execution'); };
const { discoverSkills, discoverCorpora } = require(path.join(r, 'routing/discovery.js'));
const { tokenizeScenarios, calibrateThresholds, selectEligibleSkills } = require(path.join(r, 'routing/build-index.js'));
const { buildIndex, scoreSkills } = require(path.join(r, 'routing/bm25.js'));
const { filterEligible } = require(path.join(r, 'bm25-suggest.js'));
// Pure functions only. Never call build(), ensureFresh(), or bm25-suggest main.
const hosts = {};
for (const host of ['claude', 'codex']) {
  const projection = path.join(release, 'skills/projections', host);
  const skills = discoverSkills([{ path: projection, scope: 'inert-'+host, precedence: 5000, host }], {host});
  const corpora = discoverCorpora({skills: skills.skills, overlayRoots: [path.join(r, 'corpus')]});
  const scenarios = tokenizeScenarios(corpora.sources);
  const index = buildIndex(scenarios);
  const thresholds = calibrateThresholds(scenarios, index);
  const quality = selectEligibleSkills(scenarios, index, thresholds);
  const active = Object.fromEntries([...skills.skills].map(([name, value]) => [name, {skillMd:value.skillMd}]));
  const probes = scenarios.filter(s => s.skill === 'msg').map((probe, i) => {
    const ranked = filterEligible(scoreSkills(probe.tokens, scenarios.filter(s => s !== probe), index), thresholds, active).slice(0,3).map(s => s.skill);
    return {caseId:'msg-corpus-'+(i+1), polarity:probe.polarity, ranked, msgSelected:ranked.includes('msg')};
  });
  const positive = probes.filter(p => p.polarity === 'pos'), negative = probes.filter(p => p.polarity === 'neg');
  hosts[host] = {skills: skills.skills.size, discoveryProblems: skills.problems, corpusProblems: corpora.problems,
    corpusCount: corpora.sources.length, scenariosCount: scenarios.length,
    msgThreshold: thresholds.msg || null, msgEligible: quality.eligible.includes('msg'),
    msgLeaveOneOut:{positiveSelected:positive.filter(p=>p.msgSelected).length, positiveCount:positive.length,
      negativeSelected:negative.filter(p=>p.msgSelected).length, negativeCount:negative.length, probes,
      evidence:'Calibration corpus reused with each probe excluded from scoring. Diagnostic only, not independent routing qualification.'},
    global: quality.final.global, index, thresholds, quality};
}
process.stdout.write(JSON.stringify({status:'INERT_MEASUREMENT_ONLY', runtimeCacheUsed:false, hosts})+'\n');
"""


def run(command, cwd):
    # Explicit vector, no shell, and no global cache or model CLI entry points.
    result = subprocess.run(command, cwd=cwd, capture_output=True, text=True, check=False)
    return {"command": command, "exit_code": result.returncode, "stdout": result.stdout, "stderr": result.stderr}


def prepare(config, output, home):
    config, home = Path(config).absolute(), Path(home).absolute()
    if config != home / ".config/ai-agents":
        raise ValueError("Read whitelist: config must be <home>/.config/ai-agents")
    if config.is_symlink() or (config / "src").is_symlink():
        raise ValueError("Canonical config/source must not be a symlink")
    output = validate_output(output)
    baseline = (config / "current").resolve()
    if not baseline.is_relative_to(config / "releases") or baseline.is_symlink():
        raise ValueError("Current release escapes config/releases")
    manifest = json.loads((baseline / "artifact-manifest.json").read_text())
    baseline_snapshot = safe_snapshot(baseline)
    for relative, expected in manifest["artifacts"].items():
        actual = baseline_snapshot[relative]
        target = manifest_path(baseline, relative)
        if expected["type"] == "symlink":
            if actual != {"type": "symlink", "linkTarget": expected["linkTarget"]}:
                raise ValueError(f"Baseline artifact drift: {relative}")
        elif actual != {"type": "file", "sha256": expected["hash"], "mode": expected["mode"]}:
            raise ValueError(f"Baseline artifact drift: {relative}")
    source_snapshot = safe_snapshot(config / "src")
    plugin = home / ".claude/plugins/cache/prismantis/prismantis/0.38.2/.claude-plugin/plugin.json"
    settings_path = home / ".claude/settings.json"
    settings = json.loads(settings_path.read_text())
    configured_hooks = re.findall(r'(/[^\s"\x27]+/bm25-suggest\.js)', json.dumps(settings.get("hooks", {})))
    effective_hook = Path(configured_hooks[0]) if len(set(configured_hooks)) == 1 else None
    if effective_hook is not None and not effective_hook.resolve().is_relative_to(config / "releases"):
        raise ValueError("Configured router escapes read whitelist")
    effective_root = effective_hook.parent if effective_hook else None
    read_files = [settings_path, plugin, config / "current", config / "scripts/render.mjs", config / "scripts/check.mjs",
                  config / "tests/msg-fidelity.test.mjs", home / ".claude/CLAUDE.md", home / ".codex/AGENTS.md",
                  home / ".claude/output-styles/flow-lean.md", home / ".agents/skills", home / ".claude/rules/copy-paste-messages.md"]
    watched = {str(path): file_state(path) for path in read_files}
    for name in ["msg", "flow-lean"]:
        for relative, state in safe_snapshot(home / ".claude/skills" / name).items():
            watched[str(home / ".claude/skills" / name / relative)] = state
    before = {"source": source_snapshot, "active_release": baseline_snapshot, "watched_paths": watched,
              "tooling_lib": safe_snapshot(config / "lib"),
              "effective_claude_router": safe_snapshot(effective_root) if effective_root else None}
    copy_plan = plan_source_copy(manifest, baseline, config / "src", output / "source")
    output.mkdir(parents=True)
    save(output / "preimages.json", before)
    # Source reconstruction preserves the manifested active runtime, including guards
    # missing from the working canonical source. Never copy a drifted source blindly.
    source = output / "source"
    source.mkdir()
    shutil.copy2(Path(__file__), output / "prepare_style_pilot.py")
    shutil.copy2(ROOT / "tests/test_style_pilot.py", output / "test_style_pilot.py")
    for old, new, link_target in copy_plan:
        new.parent.mkdir(parents=True, exist_ok=True)
        if link_target is None:
            shutil.copy2(old, new)
        else:
            new.symlink_to(link_target)
    safe_snapshot(source)
    msg = source / "skills/common/msg/SKILL.md"
    active_msg = msg.read_text()
    msg.write_text(change_msg(active_msg))
    catalog = source / "skills/catalog-manifest.json"
    catalog.write_text(update_msg_catalog(catalog.read_text(), sha(msg)))
    (output / "msg-runtime-only.diff").write_text(diff(active_msg, msg.read_text(), baseline / "skills/common/msg/SKILL.md", msg))
    source_msg = config / "src/skills/common/msg/SKILL.md"
    (output / "msg-preexisting-drift.diff").write_text(diff(source_msg.read_text(), active_msg, source_msg, baseline / "skills/common/msg/SKILL.md"))
    # Canonical proposal is independent of the runtime reconstruction: preserve all
    # unrelated pending catalog entries and expose restored active guards explicitly.
    source_updates, patches = [], []
    for relative, after in [("skills/common/msg/SKILL.md", msg.read_text()),
                            ("skills/catalog-manifest.json", update_msg_catalog((config / "src/skills/catalog-manifest.json").read_text(), sha(msg)))]:
        live = config / "src" / relative
        candidate = output / "canonical-source-candidate" / relative
        candidate.parent.mkdir(parents=True, exist_ok=True)
        candidate.write_text(after)
        patches.append(diff(live.read_text(), after, live, candidate))
        source_updates.append({"target": str(live), "preimage_sha256": sha(live), "candidate": str(candidate), "postimage_sha256": sha(candidate)})
    (output / "canonical-source.diff").write_text("".join(patches))
    scalar_drift = {}
    for name, expected in manifest["sources"].items():
        if not isinstance(expected, dict):
            scalar_drift[name] = {"active_source_sha256": expected, "canonical_source_sha256": sha(config / "src" / name), "candidate_sha256": sha(source / name)}
    save(output / "source-reconciliation.json", {
        "strategy": "Reconstruct active manifested release; modify only msg contract + catalog hash. Canonical proposal restores existing active msg guards visibly; unrelated canonical drift is preserved and not proposed for activation.",
        "scalar_sources": scalar_drift, "source_updates": source_updates,
        "old_builder": "prepare_global_candidate.py assumes undrifted canonical scalar sources and modifies the Flow Lean kernel. It is not executed and is unsuitable for this msg-only contrast.",
        "baseline_unmanifested": sorted(set(baseline_snapshot) - set(manifest["artifacts"]) - {"artifact-manifest.json"})})
    # Snapshot exact tooling into the dossier before executing it against inert paths.
    tooling = output / "tooling"
    (tooling / "scripts").mkdir(parents=True)
    for name in ["render.mjs", "check.mjs"]:
        shutil.copy2(config / "scripts" / name, tooling / "scripts" / name)
    shutil.copytree(config / "lib", tooling / "lib", symlinks=True)
    if effective_root:
        shutil.copytree(effective_root, tooling / "effective-router", symlinks=True)
    safe_snapshot(tooling)
    render = run(["node", str(tooling / "scripts/render.mjs"), "--source", str(source), "--hooks", str(baseline / "hooks"),
                  "--output", str(output / "releases"), "--source-commit", manifest["sourceCommit"]], output)
    save(output / "render.json", render)
    if render["exit_code"]:
        raise ValueError("Renderer failed; inspect inert render.json")
    release = Path(json.loads(render["stdout"])["releasePath"])
    if not release.is_relative_to(output / "releases"):
        raise ValueError("Renderer output escaped inert release directory")
    rendered = safe_snapshot(release)
    changed = [path for path in sorted(set(baseline_snapshot) | set(rendered)) if baseline_snapshot.get(path) != rendered.get(path)]
    expected_changes = {"artifact-manifest.json", "skills/catalog-manifest.json", "skills/common/msg/SKILL.md", "skills/projections/claude/msg/SKILL.md"}
    if set(changed) != expected_changes:
        raise ValueError(f"Unexpected render delta: {changed}")
    (output / "release-exact.diff").write_text("".join(diff((baseline / path).read_text(), (release / path).read_text(), baseline / path, release / path) for path in changed))
    save(output / "release-delta.json", {"changed_artifacts": changed, "kernel_and_host_instructions_unchanged": True,
                                       "claude_msg_sha256": sha(release / "skills/projections/claude/msg/SKILL.md"),
                                       "codex_msg_sha256": sha(release / "skills/projections/codex/msg/SKILL.md")})
    checks = {}
    for name, target in [("baseline", baseline), ("candidate", release)]:
        args = ["node", str(tooling / "scripts/check.mjs"), "--release", str(target)]
        if name == "candidate":
            args += ["--source", str(source)]
        checks[name] = run(args, output)
    save(output / "release-checks.json", checks)
    (output / "routing-measure.cjs").write_text(ROUTING_JS)
    routing = {}
    for name, target in [("baseline", baseline), ("candidate", release)]:
        result = run(["node", str(output / "routing-measure.cjs"), str(target)], output)
        if result["exit_code"]:
            save(output / f"routing-{name}-failure.json", result)
            raise ValueError("Routing measurement failed; inspect inert failure report")
        routing[name] = json.loads(result["stdout"])
        save(output / f"routing-{name}.json", routing[name])
    # The routing corpus and frontmatter do not change. Check actual metrics, rather
    # than claiming a body-only change necessarily leaves BM25 unchanged.
    routing_same = routing["baseline"]["hosts"] == routing["candidate"]["hosts"]
    effective_routing = {}
    if effective_root:
        for name, target in [("baseline", baseline), ("candidate", release)]:
            result = run(["node", str(output / "routing-measure.cjs"), str(target), str(tooling / "effective-router")], output)
            if result["exit_code"]:
                save(output / f"routing-effective-{name}-failure.json", result)
                raise ValueError("Configured router inert measurement failed")
            effective_routing[name] = json.loads(result["stdout"])
            save(output / f"routing-effective-{name}.json", effective_routing[name])
    save(output / "routing-comparison.json", {"identical": routing_same, "cache_writes": 0,
        "configured_claude_router": str(effective_hook) if effective_hook else "UNKNOWN",
        "configured_claude_router_distinct_from_current": effective_root != baseline / "hooks/skill-router",
        "configured_router_metrics_identical": effective_routing.get("baseline") == effective_routing.get("candidate") if effective_routing else None,
        "hosts": {host: {"msgEligible": routing["candidate"]["hosts"][host]["msgEligible"],
                           "globalGatePassed": routing["candidate"]["hosts"][host]["global"]["f1"] >= 0.70,
                           "msgThreshold": routing["candidate"]["hosts"][host]["msgThreshold"],
                           "msgLeaveOneOut": routing["candidate"]["hosts"][host]["msgLeaveOneOut"],
                           "global": routing["candidate"]["hosts"][host]["global"]} for host in ["claude", "codex"]},
        "limits": "Active manifested release projections and bundled corpora only. No project/plugin overlays or native activation. These metrics do not prove host instruction loading or message quality."})
    (output / "tests").mkdir()
    shutil.copy2(config / "tests/msg-fidelity.test.mjs", output / "tests/msg-fidelity.test.mjs")
    # The existing source-only fidelity tests are read-only and use ../src.
    (output / "src").symlink_to("source", target_is_directory=True)
    fidelity = run(["node", "--test", str(output / "tests/msg-fidelity.test.mjs")], output)
    save(output / "msg-existing-contract-tests.json", fidelity)
    plugin_data = json.loads(plugin.read_text())
    if plugin_data["version"] != "0.38.2" or "rows" in plugin_data["userConfig"]["toolOutput"]["options"]:
        raise ValueError("Prismantis installed schema changed; qualify options before retrying")
    variants = prismantis_candidates(settings, plugin_data["userConfig"])
    for name, variant in variants.items():
        variant.update({"settings_target": str(settings_path), "entire_settings_preimage_sha256": sha(settings_path),
                        "installed_plugin_version": plugin_data["version"], "plugin_manifest_sha256": sha(plugin),
                        "status": "INERT_NOT_APPLIED", "native_loaded_version": "UNKNOWN"})
        save(output / "prismantis" / f"{name}.json", variant)
        (output / "prismantis" / f"{name}.diff").write_text(diff(
            json.dumps({"options": variant["before"]}, indent=2) + "\n", json.dumps({"options": variant["after"]}, indent=2) + "\n",
            "settings.json [SCOPED options only, other keys redacted]", f"{name} [SCOPED options only]"))
    after = {"source": safe_snapshot(config / "src"), "active_release": safe_snapshot(baseline),
             "watched_paths": {path: file_state(path) for path in watched}, "tooling_lib": safe_snapshot(config / "lib"),
             "effective_claude_router": safe_snapshot(effective_root) if effective_root else None}
    unchanged = before == after
    save(output / "preimages-rechecked.json", {"unchanged": unchanged, "snapshot": after})
    if not unchanged:
        raise ValueError("Global input changed concurrently; candidate must not be activated")
    save(output / "preparation.json", {"status": "PREPARED_NOT_INSTALLED", "scope": "GLOBAL_SHARED_MSG",
        "provider_calls": 0, "global_mutations": 0, "baseline_release": str(baseline), "candidate_release": str(release),
        "source_updates": source_updates, "routing_identical": routing_same,
        "release_checks_pass": all(item["exit_code"] == 0 for item in checks.values()), "existing_msg_tests_pass": fidelity["exit_code"] == 0,
        "global_inputs_unchanged": unchanged, "model_quality": "UNKNOWN", "native_activation": "NOT_TESTED"})
    (output / "ACTIVATION-NOT-EXECUTED.md").write_text(
        "# Future activation protocol, not executed\n\n"
        "Scope: global shared msg and two independent Prismantis experiments. No installer or cache rebuild was called.\n\n"
        "1. Review msg-runtime-only.diff, msg-preexisting-drift.diff, canonical-source.diff, source-reconciliation.json and release-exact.diff. The canonical proposal restores active guards missing from the working source. Do not copy the full reconstructed source over canonical src.\n"
        "2. Verify every file/hash and link in REVIEW.json, then obtain the exact approval string bound to its digest. Approval for one independent Prismantis option does not approve the other or msg.\n"
        "3. Reinventory all live preimages and symlink targets immediately before any write. Any changed or missing preimage stops that action. Preserve concurrent changes. Snapshot recoverable originals outside the public repository.\n"
        "4. For msg, reconcile canonical source drift explicitly before using the existing release/install mechanism. A release must have exactly the approved active artifact delta. Do not run a full build of drifted canonical src and mistake its other changes for approval. Build indexes only after explicit approval and only for the approved release.\n"
        "5. For Prismantis, parse settings in memory, verify the entire settings hash, test the scoped key/absence preconditions, then apply only that option. Never serialize this redacted excerpt as the full settings file. toolOutput remains quiet and rows is excluded for 0.38.2.\n"
        "6. Verify postimages, exact hooks hashes/trust if hooks were installed, and native loading separately on each host. Structural PASS does not prove runtime behavior. No plugin update is included.\n"
        "7. Roll back only if each current postimage still matches the approved installed postimage. Restore the exact recorded preimage, preserve unrelated keys and links, then verify both filesystem state and a fresh native session. Concurrent change stops automatic restoration.\n\n"
        "Missing: generation budget/model approval, human confirmation evidence and native rendering/activation. These remain UNKNOWN or NOT TESTED.\n")
    # No self-reference: REVIEW binds all preceding files and their paths. Its own
    # review_digest hashes schemaVersion/status/scope/files only. Generated digest
    # and approval_string fields are excluded from that payload.
    review = {"schemaVersion": 1, "status": "REVIEW_ONLY_NO_ACTIVATION", "scope": "GLOBAL_SHARED_MSG_AND_INDEPENDENT_PRISMANTIS_OPTIONS",
              "files": dossier_inventory(output)}
    review["review_digest"] = hashlib.sha256(canonical(review).encode()).hexdigest()
    review["approval_string"] = f"APPROVE STYLE-PILOT {review['review_digest']} SCOPE=<msg|diagramHints-false|toolStyle-chat>"
    save(output / "REVIEW.json", review)
    verify_review(output)
    checks_pass = (all(item["exit_code"] == 0 for item in checks.values()) and fidelity["exit_code"] == 0
                   and routing_same and all(routing["candidate"]["hosts"][host]["msgEligible"]
                       and routing["candidate"]["hosts"][host]["global"]["f1"] >= 0.70 for host in ["claude", "codex"]))
    print(json.dumps({"status": "PREPARED_NOT_INSTALLED", "output": str(output), "review_digest": review["review_digest"],
                      "checks_pass": checks_pass, "global_inputs_unchanged": unchanged}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=Path.home() / ".config/ai-agents")
    parser.add_argument("--home", type=Path, default=Path.home())
    operation = parser.add_mutually_exclusive_group(required=True)
    operation.add_argument("--output", type=Path)
    operation.add_argument("--verify", type=Path)
    args = parser.parse_args()
    if args.verify:
        print(json.dumps({"status": "DOSSIER_VERIFIED", "review_digest": verify_review(args.verify)}))
    else:
        prepare(args.config, args.output, args.home)
