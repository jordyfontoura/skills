"""Prepara ensaios pareados, materializa ambientes e confere julgamentos; não chama modelos."""

import argparse
import hashlib
import json
from pathlib import Path
import posixpath
import re
import subprocess
import sys
from urllib.parse import quote, unquote, urlsplit, urlunsplit

from catalog import COPY_ROOTS, catalog, knowledge_catalog, local_targets, rewrite_links


ROOT = Path(__file__).resolve().parents[1]
VARIANTS = ("baseline", "candidate", "without-skills")
SPLITS = ("development", "holdout")
MODES = ("observed", "questionnaire")
JUDGMENT_STATUSES = ("pass", "fail", "unknown")
SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
EXCLUDED_SUFFIXES = {".pyc", ".pyo"}
RESERVED_WORKSPACE_ROOTS = {".agents", ".claude", "knowledge"}


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def _require_dict(value, label):
    if not isinstance(value, dict):
        raise ValueError(f"{label} deve ser um objeto JSON")
    return value


def _require_list(value, label):
    if not isinstance(value, list):
        raise ValueError(f"{label} deve ser uma lista JSON")
    return value


def _require_non_empty_str(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} deve ser uma string não vazia")
    return value


def _require_positive_int(value, label):
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise ValueError(f"{label} deve ser um inteiro positivo")
    return value


def _safe_relative_path(raw, label):
    if not isinstance(raw, str) or not raw or not raw.strip():
        raise ValueError(f"{label}: caminho inválido")
    if "\x00" in raw or "\\" in raw or raw.startswith("/") or raw.endswith("/") or "//" in raw:
        raise ValueError(f"{label}: caminho inválido ou fora do destino: {raw}")
    parts = raw.split("/")
    for part in parts:
        if not part or part in (".", "..") or ":" in part:
            raise ValueError(f"{label}: caminho inválido ou fora do destino: {raw}")
    return raw


def _is_excluded_parts(parts):
    if not parts:
        return True
    if any(part == "__pycache__" or part.startswith(".") for part in parts):
        return True
    return Path(parts[-1]).suffix.lower() in EXCLUDED_SUFFIXES


def validate_cases(cases):
    _require_list(cases, "cases")
    if not cases:
        raise ValueError("cases não pode estar vazio")
    ids = set()
    for index, case in enumerate(cases):
        label = f"cases[{index}]"
        _require_dict(case, label)
        case_id = _require_non_empty_str(case.get("id"), f"{label}.id")
        if not SLUG.fullmatch(case_id):
            raise ValueError(f"{label}.id inválido: {case_id}")
        if case_id in ids:
            raise ValueError(f"Caso duplicado: {case_id}")
        ids.add(case_id)

        split = case.get("split")
        if not isinstance(split, str) or split not in SPLITS:
            raise ValueError(f"{label}.split inválido: {split}")

        mode = case.get("mode")
        if not isinstance(mode, str) or mode not in MODES:
            raise ValueError(f"{label}.mode inválido: {mode}")

        skills = _require_list(case.get("skills"), f"{label}.skills")
        if not skills:
            raise ValueError(f"{label}.skills não pode estar vazio")
        seen_skills = set()
        for skill in skills:
            _require_non_empty_str(skill, f"{label}.skills")
            if not SLUG.fullmatch(skill):
                raise ValueError(f"{label}.skills contém nome inválido: {skill}")
            if skill in seen_skills:
                raise ValueError(f"{label}.skills contém skill duplicada: {skill}")
            seen_skills.add(skill)

        turns = _require_list(case.get("turns"), f"{label}.turns")
        if not turns:
            raise ValueError(f"{label}.turns não pode estar vazio")
        for turn in turns:
            _require_non_empty_str(turn, f"{label}.turns")

        criteria = _require_dict(case.get("criteria"), f"{label}.criteria")
        if not criteria:
            raise ValueError(f"{label}.criteria não pode estar vazio")
        for key, description in criteria.items():
            _require_non_empty_str(key, f"{label}.criteria")
            _require_non_empty_str(description, f"{label}.criteria.{key}")

        if "files" in case:
            files = _require_dict(case["files"], f"{label}.files")
            for rel, content in files.items():
                _safe_relative_path(rel, f"{label}.files")
                if rel.split("/")[0] in RESERVED_WORKSPACE_ROOTS:
                    raise ValueError(f"{label}.files usa caminho reservado: {rel}")
                if not isinstance(content, str):
                    raise ValueError(f"{label}.files.{rel} deve ser uma string")
    return cases


def load_cases(path=ROOT / "evals/cases.json"):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return validate_cases(data)


def _validate_bundle(bundle, label, *, must_be_empty=False):
    _require_dict(bundle, label)
    if must_be_empty and bundle:
        raise ValueError("Bundle without-skills deve estar vazio")
    for rel, content in bundle.items():
        _safe_relative_path(rel, label)
        if not isinstance(content, str):
            raise ValueError(f"{label}.{rel} deve ser uma string")
    return bundle


def validate_plan(plan):
    _require_dict(plan, "plan")
    schema = plan.get("schema")
    if isinstance(schema, bool) or schema != 1:
        raise ValueError("plan.schema deve ser 1")
    _require_non_empty_str(plan.get("baseline"), "plan.baseline")
    _require_non_empty_str(plan.get("model"), "plan.model")
    _require_non_empty_str(plan.get("effort"), "plan.effort")
    _require_positive_int(plan.get("trials"), "plan.trials")

    cases = validate_cases(plan.get("cases"))
    case_hash = _require_non_empty_str(plan.get("case_hash"), "plan.case_hash")
    if fingerprint(cases) != case_hash:
        raise ValueError("Critérios ou casos alterados depois da preparação")

    bundles = _require_dict(plan.get("bundles"), "plan.bundles")
    if set(bundles) != set(VARIANTS):
        raise ValueError("plan.bundles deve conter exatamente baseline, candidate e without-skills")
    _validate_bundle(bundles["baseline"], "plan.bundles.baseline")
    _validate_bundle(bundles["candidate"], "plan.bundles.candidate")
    _validate_bundle(bundles["without-skills"], "plan.bundles.without-skills", must_be_empty=True)

    bundle_hashes = _require_dict(plan.get("bundle_hashes"), "plan.bundle_hashes")
    if set(bundle_hashes) != set(VARIANTS):
        raise ValueError("plan.bundle_hashes deve conter exatamente baseline, candidate e without-skills")
    for variant in VARIANTS:
        expected_hash = _require_non_empty_str(bundle_hashes[variant], f"plan.bundle_hashes.{variant}")
        if fingerprint(bundles[variant]) != expected_hash:
            raise ValueError(f"Bundle {variant} alterado depois da preparação")
    return plan


def _decode_utf8(raw, label):
    try:
        return raw.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")
    except UnicodeDecodeError as error:
        raise ValueError(f"{label}: arquivo não é texto UTF-8 válido") from error


def _collect_candidate_bundle(root):
    resolved_root = root.resolve()
    sources = catalog(root)
    library = knowledge_catalog(root)
    files = {}
    for _, source in sorted(sources.items()):
        for path in sorted(source.rglob("*")):
            rel_parts = path.relative_to(source).parts
            if path.is_dir() or _is_excluded_parts(rel_parts):
                continue
            if path.is_symlink():
                raise ValueError(f"{path}: link simbólico não é permitido em skills")
            rel = path.resolve().relative_to(resolved_root).as_posix()
            files[rel] = _decode_utf8(path.read_bytes(), rel)
    for path in sorted(library):
        rel = path.resolve().relative_to(resolved_root).as_posix()
        files[rel] = _decode_utf8(path.read_bytes(), rel)
    return sources, files


def _collect_baseline_bundle(root, baseline):
    if baseline.startswith("-"):
        raise ValueError(f"baseline inválido: {baseline}")
    sha = subprocess.check_output(
        ["git", "rev-parse", "--verify", baseline + "^{commit}"],
        cwd=root, text=True, stderr=subprocess.PIPE,
    ).strip()
    raw_tree = subprocess.check_output(
        ["git", "ls-tree", "-r", "-z", "--name-only", sha, "--", "skills", "knowledge"],
        cwd=root, stderr=subprocess.PIPE,
    )
    tracked = [p for p in _decode_utf8(raw_tree, "git ls-tree").split("\0") if p]
    skill_prefixes = set()
    for path in tracked:
        parts = path.split("/")
        if (len(parts) == 4 and parts[0] == "skills" and parts[3] == "SKILL.md"
                and SLUG.fullmatch(parts[1]) and SLUG.fullmatch(parts[2])):
            skill_prefixes.add("/".join(parts[:3]))

    selected = []
    for path in sorted(tracked):
        parts = path.split("/")
        if parts[0] == "skills" and len(parts) >= 4:
            prefix = "/".join(parts[:3])
            if prefix in skill_prefixes and not _is_excluded_parts(parts[3:]):
                selected.append(path)
        elif parts[0] == "knowledge" and len(parts) >= 2:
            if path.endswith(".md") and not _is_excluded_parts(parts[1:]):
                selected.append(path)

    if not selected:
        raise ValueError(f"Nenhum arquivo de skill ou conhecimento encontrado na revisão {sha}")
    files = {}
    for path in selected:
        raw = subprocess.check_output(["git", "show", f"{sha}:{path}"], cwd=root, stderr=subprocess.PIPE)
        files[path] = _decode_utf8(raw, f"{sha}:{path}")
    return sha, files


def prepare(root, cases, baseline, model, effort, trials):
    root = Path(root)
    validate_cases(cases)
    _require_non_empty_str(baseline, "baseline")
    _require_non_empty_str(model, "model")
    _require_non_empty_str(effort, "effort")
    _require_positive_int(trials, "trials")

    sources, new_bundle = _collect_candidate_bundle(root)
    for case in cases:
        for skill in case["skills"]:
            if skill not in sources:
                raise ValueError(f"Caso {case['id']}: skill inexistente no catálogo: {skill}")

    sha, old_bundle = _collect_baseline_bundle(root, baseline)
    bundles = {"baseline": old_bundle, "candidate": new_bundle, "without-skills": {}}
    return {
        "schema": 1,
        "baseline": sha,
        "model": model,
        "effort": effort,
        "trials": trials,
        "cases": cases,
        "case_hash": fingerprint(cases),
        "bundles": bundles,
        "bundle_hashes": {k: fingerprint(v) for k, v in bundles.items()},
    }


def _rebase_posix_links(text, source_key, target_key, file_map):
    source_dir = posixpath.dirname(source_key)
    target_dir = posixpath.dirname(target_key)

    def transform(target):
        angled = target.startswith("<") and target.endswith(">")
        url = urlsplit(target[1:-1] if angled else target)
        if url.scheme or url.netloc or not url.path or url.path.startswith("/"):
            return target
        resolved = posixpath.normpath(posixpath.join(source_dir, unquote(url.path)))
        mapped = file_map.get(resolved, resolved)
        relative = posixpath.relpath(mapped, target_dir)
        value = urlunsplit(("", "", quote(relative, safe="/:-._~"), url.query, url.fragment))
        return f"<{value}>" if angled else value

    return rewrite_links(text, transform)


def _index_bundle_skills(bundle):
    index = {}
    for key in sorted(bundle):
        parts = key.split("/")
        if (len(parts) == 4 and parts[0] == "skills" and parts[3] == "SKILL.md"
                and SLUG.fullmatch(parts[1]) and SLUG.fullmatch(parts[2])):
            name = parts[2]
            if name in index:
                raise ValueError(f"Skill duplicada no bundle: {name}")
            index[name] = "/".join(parts[:3])
    return index


def materialize(plan, case_id, variant, out_dir):
    validate_plan(plan)
    _require_non_empty_str(case_id, "case")
    if not isinstance(variant, str) or variant not in VARIANTS:
        raise ValueError(f"Condição inválida: {variant}")
    case = next((c for c in plan["cases"] if c["id"] == case_id), None)
    if case is None:
        raise ValueError(f"Caso não encontrado no plano: {case_id}")

    out_dir = Path(out_dir)
    if out_dir.exists():
        raise ValueError(f"Destino já existe: {out_dir}")

    workspace_files = dict(case.get("files", {}))
    skills_materialized = []
    missing_skills = []
    knowledge_needed = set()

    if variant != "without-skills":
        bundle = plan["bundles"][variant]
        skill_index = _index_bundle_skills(bundle)
        skill_sources = {}
        for skill in case["skills"]:
            prefix = skill_index.get(skill)
            if prefix is None:
                if variant == "candidate":
                    raise ValueError(f"Skill ausente no bundle candidate: {skill}")
                missing_skills.append(skill)
                continue
            skills_materialized.append(skill)
            skill_sources[skill] = {
                key: bundle[key] for key in sorted(bundle)
                if key.startswith(prefix + "/")
            }

        pending = [
            key for files in skill_sources.values() for key in files
            if key.lower().endswith(".md")
        ]
        while pending:
            current = pending.pop()
            current_dir = posixpath.dirname(current)
            for target, relative in local_targets(bundle[current]):
                resolved = posixpath.normpath(posixpath.join(current_dir, relative))
                if resolved.startswith("knowledge/"):
                    if resolved not in bundle:
                        raise ValueError(f"{current}: referência ausente no bundle: {target}")
                    if resolved not in knowledge_needed:
                        knowledge_needed.add(resolved)
                        pending.append(resolved)

        for copy_root in COPY_ROOTS:
            file_map = {k: k for k in knowledge_needed}
            for skill, files in skill_sources.items():
                prefix = skill_index[skill] + "/"
                for src_key in files:
                    file_map[src_key] = f"{copy_root}/{skill}/{src_key.removeprefix(prefix)}"
            for skill, files in skill_sources.items():
                for src_key, content in files.items():
                    dst_key = file_map[src_key]
                    if src_key.lower().endswith(".md"):
                        content = _rebase_posix_links(content, src_key, dst_key, file_map)
                    workspace_files[dst_key] = content

        for k_key in sorted(knowledge_needed):
            workspace_files[k_key] = bundle[k_key]

    workspace_root = out_dir / "workspace"
    resolved_workspace = workspace_root.resolve()
    planned_targets = []
    for rel, content in sorted(workspace_files.items()):
        _safe_relative_path(rel, "workspace")
        target = (resolved_workspace / Path(*rel.split("/"))).resolve()
        if not target.is_relative_to(resolved_workspace):
            raise ValueError(f"Caminho escapa do destino: {rel}")
        planned_targets.append((target, content))

    workspace_root.mkdir(parents=True, exist_ok=False)
    for target, content in planned_targets:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content.replace("\r\n", "\n").replace("\r", "\n"), encoding="utf-8", newline="\n")

    meta = {
        "schema": 1,
        "case": case["id"],
        "variant": variant,
        "split": case["split"],
        "mode": case["mode"],
        "model": plan["model"],
        "effort": plan["effort"],
        "case_hash": plan["case_hash"],
        "bundle_hash": plan["bundle_hashes"][variant],
        "turns": case["turns"],
        "skills_requested": case["skills"],
        "skills_materialized": skills_materialized,
        "missing_skills": missing_skills,
        "knowledge_files": sorted(knowledge_needed),
        "workspace_files": sorted(workspace_files),
        "workspace_dir": "workspace",
        "limits": "Materialização apenas prepara o ambiente isolado; não executa agentes nem demonstra ganho.",
    }
    with (out_dir / "meta.json").open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(meta, stream, ensure_ascii=False, indent=2)
    return meta


def assess(plan, records):
    validate_plan(plan)
    _require_list(records, "records")
    expected = {
        (c["id"], v, n): c
        for c in plan["cases"]
        for v in VARIANTS
        for n in range(1, plan["trials"] + 1)
    }
    seen = set()
    results = []
    pending = []
    for index, record in enumerate(records):
        label = f"records[{index}]"
        _require_dict(record, label)
        case_id = _require_non_empty_str(record.get("case"), f"{label}.case")
        variant = record.get("variant")
        if not isinstance(variant, str) or variant not in VARIANTS:
            raise ValueError(f"{label}.variant inválido: {variant}")
        trial = _require_positive_int(record.get("trial"), f"{label}.trial")
        key = (case_id, variant, trial)
        if key not in expected or key in seen:
            raise ValueError(f"{label}: execução inesperada ou duplicada: {key}")
        seen.add(key)

        model = _require_non_empty_str(record.get("model"), f"{label}.model")
        effort = _require_non_empty_str(record.get("effort"), f"{label}.effort")
        if (model, effort) != (plan["model"], plan["effort"]):
            raise ValueError(f"{label}: configurações não comparáveis")

        case_hash = _require_non_empty_str(record.get("case_hash"), f"{label}.case_hash")
        bundle_hash = _require_non_empty_str(record.get("bundle_hash"), f"{label}.bundle_hash")
        if case_hash != plan["case_hash"] or bundle_hash != plan["bundle_hashes"][variant]:
            raise ValueError(f"{label}: execução não corresponde às entradas congeladas")

        _require_non_empty_str(record.get("trace"), f"{label}.trace")
        _require_non_empty_str(record.get("reviewer"), f"{label}.reviewer")

        judgments = _require_dict(record.get("judgments"), f"{label}.judgments")
        expected_criteria = expected[key]["criteria"]
        if set(judgments) != set(expected_criteria):
            raise ValueError(f"{label}.judgments: critérios ausentes ou extras")

        preserved = {}
        pending_criteria = []
        failed_criteria = []
        for criterion in expected_criteria:
            item = _require_dict(judgments[criterion], f"{label}.judgments.{criterion}")
            status = item.get("status")
            if not isinstance(status, str) or status not in JUDGMENT_STATUSES:
                raise ValueError(f"{label}.judgments.{criterion}.status inválido: {status}")
            evidence = _require_non_empty_str(item.get("evidence"), f"{label}.judgments.{criterion}.evidence")
            preserved[criterion] = {"status": status, "evidence": evidence}
            if status == "unknown":
                pending_criteria.append(criterion)
                pending.append({"case": case_id, "variant": variant, "trial": trial, "criterion": criterion})
            elif status == "fail":
                failed_criteria.append(criterion)

        state = "fail" if failed_criteria else "unknown" if pending_criteria else "pass"
        results.append({
            "case": case_id,
            "variant": variant,
            "trial": trial,
            "split": expected[key]["split"],
            "mode": expected[key]["mode"],
            "status": state,
            "pending_criteria": pending_criteria,
            "judgments": preserved,
        })

    missing = [list(item) for item in sorted(set(expected) - seen)]
    incomplete = bool(missing) or bool(pending)
    return {
        "status": "incomplete" if incomplete else "complete",
        "missing": missing,
        "pending": pending,
        "results": results,
        "limits": "Julgamentos precisam de revisão humana; completude não demonstra ganho da candidata.",
    }


def _configure_stdio():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")


def main(argv=None):
    _configure_stdio()
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    create = commands.add_parser("prepare")
    create.add_argument("--baseline", required=True)
    create.add_argument("--model", required=True)
    create.add_argument("--effort", required=True)
    create.add_argument("--trials", type=int, default=3)
    create.add_argument("--out", type=Path, required=True)
    create.add_argument("--root", type=Path, default=ROOT)
    create.add_argument("--cases", type=Path, default=None)

    setup = commands.add_parser("materialize")
    setup.add_argument("plan", type=Path)
    setup.add_argument("--case", required=True)
    setup.add_argument("--variant", required=True)
    setup.add_argument("--out", type=Path, required=True)

    check = commands.add_parser("assess")
    check.add_argument("plan", type=Path)
    check.add_argument("records", type=Path)

    args = parser.parse_args(argv)
    try:
        if args.command == "prepare":
            if args.out.exists():
                raise ValueError(f"Arquivo de saída já existe: {args.out}")
            cases_path = args.cases if args.cases is not None else args.root / "evals/cases.json"
            plan = prepare(args.root, load_cases(cases_path), args.baseline, args.model, args.effort, args.trials)
            args.out.parent.mkdir(parents=True, exist_ok=True)
            with args.out.open("x", encoding="utf-8", newline="\n") as stream:
                json.dump(plan, stream, ensure_ascii=False, indent=2)
            print(f"Preparado: {args.out}; nenhuma execução de agente realizada")
            return 0
        if args.command == "materialize":
            plan = json.loads(args.plan.read_text(encoding="utf-8"))
            materialize(plan, args.case, args.variant, args.out)
            print(f"Materializado: {args.out / 'workspace'}; nenhuma execução de agente realizada")
            return 0
        plan = json.loads(args.plan.read_text(encoding="utf-8"))
        records = json.loads(args.records.read_text(encoding="utf-8"))
        result = assess(plan, records)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result["status"] == "complete" else 1
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f"FALHA: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
