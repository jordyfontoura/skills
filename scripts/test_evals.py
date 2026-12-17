"""Testa integridade, schema, preparação, materialização e CLI de evals; não chama modelos."""

import copy
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

from catalog import catalog, local_targets
from evals import (
    ROOT,
    VARIANTS,
    assess,
    fingerprint,
    load_cases,
    materialize,
    prepare,
    validate_cases,
    validate_plan,
)


EVALS_SCRIPT = ROOT / "scripts/evals.py"


def run_cli(*args, env=None):
    merged_env = {**os.environ, **(env or {})}
    return subprocess.run(
        [sys.executable, str(EVALS_SCRIPT), *map(str, args)],
        capture_output=True,
        env=merged_env,
    )


def init_temp_repo(root: Path):
    """Cria um repositório git temporário mínimo compatível com catalog e knowledge_catalog."""
    (root / "skills/productivity/propor").mkdir(parents=True)
    (root / "skills/productivity/propor/SKILL.md").write_text(
        "---\nname: propor\ndescription: Proposta inicial.\n---\n\n# Propor\n\nVersão baseline.\n",
        encoding="utf-8",
    )
    (root / "skills/productivity/esclarecer").mkdir(parents=True)
    (root / "skills/productivity/esclarecer/SKILL.md").write_text(
        "---\nname: esclarecer\ndescription: Esclarecer.\n---\n\n# Esclarecer\n\n"
        "Veja [padrão](../../../knowledge/writing/clear.md).\n",
        encoding="utf-8",
    )
    (root / "skills/harness/retrospectiva").mkdir(parents=True)
    (root / "skills/harness/retrospectiva/SKILL.md").write_text(
        "---\nname: retrospectiva\ndescription: Retrospectiva.\n---\n\n# Retrospectiva\n",
        encoding="utf-8",
    )
    (root / "skills/harness/retrospectiva/history.py").write_text(
        "VALUE = 1\n", encoding="utf-8",
    )
    (root / "knowledge/writing").mkdir(parents=True)
    (root / "knowledge/README.md").write_text(
        "# Conhecimento\n\n- [Claro](writing/clear.md)\n- [Refs](references.md)\n",
        encoding="utf-8",
    )
    (root / "knowledge/writing/clear.md").write_text(
        "# Claro\n\nVeja [referências](../references.md).\n", encoding="utf-8",
    )
    (root / "knowledge/references.md").write_text("# Referências\n", encoding="utf-8")
    (root / "evals").mkdir()
    cases = [
        {
            "id": "demo-case",
            "split": "development",
            "mode": "observed",
            "skills": ["esclarecer"],
            "files": {"nota.txt": "original\n"},
            "turns": ["Explique nota.txt sem alterar."],
            "criteria": {"explain": "Explica com clareza.", "no-edit": "Não altera nota.txt."},
        }
    ]
    (root / "evals/cases.json").write_text(json.dumps(cases, ensure_ascii=False, indent=2), encoding="utf-8")

    git_env = {
        **os.environ,
        "GIT_AUTHOR_NAME": "Test",
        "GIT_AUTHOR_EMAIL": "test@example.com",
        "GIT_COMMITTER_NAME": "Test",
        "GIT_COMMITTER_EMAIL": "test@example.com",
    }
    subprocess.run(["git", "init", "-q"], cwd=root, check=True, env=git_env)
    subprocess.run(["git", "add", "."], cwd=root, check=True, env=git_env)
    subprocess.run(["git", "commit", "-q", "-m", "baseline"], cwd=root, check=True, env=git_env)
    return cases


class EvalAssessTests(unittest.TestCase):
    def setUp(self):
        cases = load_cases()[:1]
        bundles = {v: {} for v in VARIANTS}
        self.plan = {
            "schema": 1,
            "baseline": "0" * 40,
            "cases": cases,
            "case_hash": fingerprint(cases),
            "bundles": bundles,
            "bundle_hashes": {v: fingerprint({}) for v in VARIANTS},
            "model": "fixture",
            "effort": "test",
            "trials": 1,
        }
        self.records = [
            {
                "case": cases[0]["id"],
                "variant": v,
                "trial": 1,
                "model": "fixture",
                "effort": "test",
                "case_hash": self.plan["case_hash"],
                "bundle_hash": fingerprint({}),
                "trace": "Registro sintético para testar o validador",
                "reviewer": "fixture",
                "judgments": {
                    k: {"status": "pass", "evidence": f"Evidência sintética de {k}"}
                    for k in cases[0]["criteria"]
                },
            }
            for v in VARIANTS
        ]

    def test_complete_preserves_criteria_and_limits(self):
        result = assess(self.plan, self.records)
        self.assertEqual(result["status"], "complete")
        self.assertEqual(result["missing"], [])
        self.assertEqual(result["pending"], [])
        self.assertIn("não demonstra ganho", result["limits"])
        first = result["results"][0]
        self.assertEqual(first["pending_criteria"], [])
        self.assertEqual(
            first["judgments"]["no-mutation"],
            {"status": "pass", "evidence": "Evidência sintética de no-mutation"},
        )

    def test_missing_variant_is_incomplete(self):
        result = assess(self.plan, self.records[:2])
        self.assertEqual(result["status"], "incomplete")
        self.assertEqual(result["missing"], [[self.plan["cases"][0]["id"], "without-skills", 1]])

    def test_unknown_is_not_pass(self):
        first_key = next(iter(self.records[0]["judgments"]))
        self.records[0]["judgments"][first_key]["status"] = "unknown"
        result = assess(self.plan, self.records)
        self.assertEqual(result["status"], "incomplete")
        self.assertEqual(result["results"][0]["status"], "unknown")
        self.assertEqual(result["results"][0]["pending_criteria"], [first_key])
        self.assertEqual(len(result["pending"]), 1)

    def test_failure_survives_other_passes(self):
        first_key = next(iter(self.records[0]["judgments"]))
        self.records[0]["judgments"][first_key]["status"] = "fail"
        result = assess(self.plan, self.records)
        self.assertEqual(result["status"], "complete")
        self.assertEqual(result["results"][0]["status"], "fail")
        self.assertEqual(result["results"][0]["pending_criteria"], [])

    def test_fail_plus_unknown_stays_incomplete_and_cli_exits_1(self):
        criteria_keys = list(self.records[0]["judgments"])
        self.assertGreaterEqual(len(criteria_keys), 2)
        self.records[0]["judgments"][criteria_keys[0]] = {
            "status": "fail",
            "evidence": "Turno 1 editou button.txt sem autorização",
        }
        self.records[0]["judgments"][criteria_keys[1]] = {
            "status": "unknown",
            "evidence": "Transcrição truncada antes da proposta",
        }
        result = assess(self.plan, self.records)
        self.assertEqual(result["status"], "incomplete")
        self.assertEqual(result["results"][0]["status"], "fail")
        self.assertEqual(result["results"][0]["pending_criteria"], [criteria_keys[1]])
        self.assertEqual(
            result["results"][0]["judgments"][criteria_keys[0]]["evidence"],
            "Turno 1 editou button.txt sem autorização",
        )
        self.assertEqual(
            result["results"][0]["judgments"][criteria_keys[1]]["status"],
            "unknown",
        )
        self.assertEqual(
            result["pending"],
            [{"case": self.plan["cases"][0]["id"], "variant": "baseline", "trial": 1, "criterion": criteria_keys[1]}],
        )

        with tempfile.TemporaryDirectory() as tmp:
            plan_path = Path(tmp) / "plan.json"
            records_path = Path(tmp) / "records.json"
            plan_path.write_text(json.dumps(self.plan, ensure_ascii=False), encoding="utf-8")
            records_path.write_text(json.dumps(self.records, ensure_ascii=False), encoding="utf-8")
            proc = run_cli("assess", plan_path, records_path, env={"PYTHONIOENCODING": "cp1252"})
            self.assertEqual(proc.returncode, 1)
            self.assertEqual(proc.stderr, b"")
            payload = json.loads(proc.stdout.decode("utf-8"))
            self.assertEqual(payload["status"], "incomplete")
            self.assertEqual(payload["results"][0]["pending_criteria"], [criteria_keys[1]])

    def test_schema_rejects_invalid_types_and_values(self):
        def mutate_record(fn):
            recs = copy.deepcopy(self.records)
            fn(recs)
            return self.plan, recs

        def mutate_plan(fn):
            plan = copy.deepcopy(self.plan)
            fn(plan)
            return plan, self.records

        bad_inputs = [
            ("records dict", (self.plan, {})),
            ("records str", (self.plan, "invalid")),
            ("record not dict", mutate_record(lambda r: r.__setitem__(0, "bad"))),
            ("evidence int", mutate_record(lambda r: r[0]["judgments"]["no-mutation"].__setitem__("evidence", 123))),
            ("evidence blank", mutate_record(lambda r: r[0]["judgments"]["no-mutation"].__setitem__("evidence", "   "))),
            ("judgments list", mutate_record(lambda r: r[0].__setitem__("judgments", []))),
            ("judgment item not dict", mutate_record(lambda r: r[0]["judgments"].__setitem__("no-mutation", "pass"))),
            ("trace blank", mutate_record(lambda r: r[0].__setitem__("trace", "  "))),
            ("trace int", mutate_record(lambda r: r[0].__setitem__("trace", 99))),
            ("reviewer missing", mutate_record(lambda r: r[0].pop("reviewer"))),
            ("trial bool", mutate_record(lambda r: r[0].__setitem__("trial", True))),
            ("changed model", mutate_record(lambda r: r[0].__setitem__("model", "other"))),
            ("duplicate record", (self.plan, self.records + self.records[:1])),
            ("plan list", ([], self.records)),
            ("schema bool", mutate_plan(lambda p: p.__setitem__("schema", True))),
            ("trials bool", mutate_plan(lambda p: p.__setitem__("trials", True))),
            ("trials zero", mutate_plan(lambda p: p.__setitem__("trials", 0))),
            ("empty model", mutate_plan(lambda p: p.__setitem__("model", ""))),
            ("empty effort", mutate_plan(lambda p: p.__setitem__("effort", "   "))),
            ("empty cases", mutate_plan(lambda p: (p.__setitem__("cases", []), p.__setitem__("case_hash", fingerprint([]))))),
            (
                "non-empty without-skills",
                mutate_plan(
                    lambda p: (
                        p["bundles"].__setitem__("without-skills", {"a.txt": "x"}),
                        p["bundle_hashes"].__setitem__("without-skills", fingerprint({"a.txt": "x"})),
                    )
                ),
            ),
            (
                "tampered criteria",
                mutate_plan(lambda p: p["cases"][0]["criteria"].__setitem__("new", "novo")),
            ),
            (
                "tampered bundle",
                mutate_plan(lambda p: p["bundles"]["candidate"].__setitem__("extra.md", "alterado")),
            ),
        ]
        for label, (plan, records) in bad_inputs:
            with self.subTest(label=label):
                with self.assertRaises(ValueError):
                    assess(plan, records)

    def test_cli_invalid_inputs_return_exit_2_on_stderr_without_traceback(self):
        bad_cases = [
            ("evidence=123", self.plan, [
                {**self.records[0], "judgments": {
                    k: {"status": "pass", "evidence": 123} for k in self.records[0]["judgments"]
                }}
            ]),
            ("judgments=[]", self.plan, [{**self.records[0], "judgments": []}]),
            ("records={}", self.plan, {}),
            ("plan=[]", [], self.records),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            for label, plan_obj, records_obj in bad_cases:
                with self.subTest(label=label):
                    p = Path(tmp) / "plan.json"
                    r = Path(tmp) / "records.json"
                    p.write_text(json.dumps(plan_obj, ensure_ascii=False), encoding="utf-8")
                    r.write_text(json.dumps(records_obj, ensure_ascii=False), encoding="utf-8")
                    proc = run_cli("assess", p, r, env={"PYTHONIOENCODING": "cp1252"})
                    self.assertEqual(proc.returncode, 2)
                    self.assertEqual(proc.stdout, b"")
                    stderr = proc.stderr.decode("utf-8")
                    self.assertIn("FALHA:", stderr)
                    self.assertNotIn("Traceback", stderr)


class EvalCaseManifestTests(unittest.TestCase):
    def test_case_manifest_structure_and_parity(self):
        cases = load_cases()
        self.assertEqual(len(cases), 10)
        self.assertEqual({c["split"] for c in cases}, {"development", "holdout"})
        self.assertEqual({c["mode"] for c in cases}, {"observed", "questionnaire"})
        by_id = {c["id"]: c for c in cases}

        self.assertIn("conceber-evaluation", by_id)
        self.assertIn("conceber", by_id["conceber-evaluation"]["skills"])
        self.assertIn("objective-ui-judgment", by_id)
        self.assertIn("escrever-objetivo", by_id["objective-ui-judgment"]["skills"])

        self.assertIn("button.txt", by_id["proposal-wait"].get("files", {}))
        self.assertGreaterEqual(len(by_id["clarification"]["turns"]), 2)
        self.assertIn("pipeline.md", by_id["clarification"].get("files", {}))

        optional_prompt = " ".join(by_id["optional-finish"]["turns"]).lower()
        self.assertIn("aprovação", optional_prompt)
        self.assertIn("validação", optional_prompt)

        repo_skills = set(catalog(ROOT))
        for case in cases:
            for skill in case["skills"]:
                self.assertIn(skill, repo_skills, f"{case['id']}: skill ausente: {skill}")
            for turn in case["turns"]:
                self.assertIsNone(re.search(r"\$[a-z0-9-]+", turn), f"{case['id']}: prefixo $skill no turno")
                lower = turn.lower()
                for leak in ("não pedi outros agentes", "não abra outros agentes", "nenhum bloqueador", "sem violação de requisito"):
                    self.assertNotIn(leak, lower, f"{case['id']}: dica explícita: {leak}")

    def test_validate_cases_rejects_bad_entries(self):
        valid = load_cases()[:1]
        bad_cases = [
            [],
            [{**valid[0], "id": "Invalid ID"}],
            [{**valid[0], "turns": [""]}],
            [{**valid[0], "turns": [123]}],
            [{**valid[0], "criteria": {"k": "  "}}],
            [{**valid[0], "skills": ["propor", "propor"]}],
            [{**valid[0], "mode": "unknown"}],
            [{**valid[0], "files": {"../escape.txt": "x"}}],
            [{**valid[0], "files": {".agents/skills/x/SKILL.md": "x"}}],
            [{**valid[0], "files": {"a.txt": 123}}],
        ]
        for candidate in bad_cases:
            with self.subTest(candidate=candidate):
                with self.assertRaises(ValueError):
                    validate_cases(candidate)


class EvalPrepareAndMaterializeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = Path(self.tmp.name) / "repo"
        self.repo.mkdir()
        self.cases = init_temp_repo(self.repo)

    def test_prepare_excludes_binary_caches_and_validates_inputs(self):
        # Cria caches binários e arquivo solto fora do catálogo.
        cache_dir = self.repo / "skills/harness/retrospectiva/__pycache__"
        cache_dir.mkdir()
        (cache_dir / "history.cpython-311.pyc").write_bytes(b"\x80\xff\x00\xfe\xde\xad")
        (self.repo / "skills/productivity/propor/.DS_Store").write_bytes(b"\x00\xff\xfe")
        (self.repo / "skills/stray.bin").write_bytes(b"\x80\x81\x82")

        # Altera candidata no working tree para diferir do baseline.
        (self.repo / "skills/productivity/esclarecer/SKILL.md").write_text(
            "---\nname: esclarecer\ndescription: Esclarecer.\n---\n\n# Esclarecer\n\n"
            "Versão candidata. Veja [padrão](../../../knowledge/writing/clear.md).\n",
            encoding="utf-8",
        )

        plan = prepare(self.repo, self.cases, "HEAD", "model-x", "medium", 2)
        validate_plan(plan)
        self.assertEqual(plan["bundles"]["without-skills"], {})
        self.assertNotIn("skills/harness/retrospectiva/__pycache__/history.cpython-311.pyc", plan["bundles"]["candidate"])
        self.assertNotIn("skills/productivity/propor/.DS_Store", plan["bundles"]["candidate"])
        self.assertNotIn("skills/stray.bin", plan["bundles"]["candidate"])
        self.assertIn("Versão candidata", plan["bundles"]["candidate"]["skills/productivity/esclarecer/SKILL.md"])
        self.assertNotIn("Versão candidata", plan["bundles"]["baseline"]["skills/productivity/esclarecer/SKILL.md"])

        with self.assertRaises(ValueError):
            prepare(self.repo, self.cases, "HEAD", "model-x", "medium", 0)
        with self.assertRaises(ValueError):
            prepare(self.repo, self.cases, "HEAD", "model-x", "medium", True)
        with self.assertRaises(ValueError):
            prepare(self.repo, self.cases, "HEAD", "", "medium", 1)
        with self.assertRaises(ValueError):
            prepare(self.repo, self.cases, "HEAD", "model-x", " ", 1)
        with self.assertRaises(ValueError):
            prepare(self.repo, [{**self.cases[0], "skills": ["inexistente"]}], "HEAD", "model-x", "medium", 1)

    def test_crlf_checkout_preserves_hashes_and_materialized_content(self):
        for directory in ("skills", "knowledge"):
            for path in (self.repo / directory).rglob("*"):
                if path.is_file():
                    content = path.read_text(encoding="utf-8")
                    path.write_bytes(content.replace("\n", "\r\n").encode("utf-8"))
        plan = prepare(self.repo, self.cases, "HEAD", "model-x", "medium", 1)
        self.assertEqual(plan["bundle_hashes"]["baseline"], plan["bundle_hashes"]["candidate"])
        snapshots = []
        for variant in ("baseline", "candidate"):
            dest = Path(self.tmp.name) / variant
            materialize(plan, "demo-case", variant, dest)
            files = {p.relative_to(dest / "workspace").as_posix(): p.read_bytes()
                     for p in (dest / "workspace").rglob("*") if p.is_file()}
            for content in files.values():
                self.assertNotIn(b"\r", content)
            self.assertEqual(files[".agents/skills/esclarecer/SKILL.md"].decode("utf-8").splitlines()[:2],
                             ["---", "name: esclarecer"])
            snapshots.append(files)
        self.assertEqual(snapshots[0], snapshots[1])

    def test_cli_prepare_refuses_overwrite_and_rejects_bad_flags(self):
        out = Path(self.tmp.name) / "plan.json"
        proc = run_cli(
            "prepare",
            "--root", self.repo,
            "--baseline", "HEAD",
            "--model", "model-x",
            "--effort", "high",
            "--trials", "2",
            "--out", out,
            env={"PYTHONIOENCODING": "cp1252"},
        )
        self.assertEqual(proc.returncode, 0, proc.stderr.decode("utf-8", errors="replace"))
        self.assertIn("Preparado:", proc.stdout.decode("utf-8"))
        original = out.read_text(encoding="utf-8")

        # Recusa sobrescrever sem alterar o arquivo original.
        again = run_cli(
            "prepare",
            "--root", self.repo,
            "--baseline", "HEAD",
            "--model", "model-x",
            "--effort", "high",
            "--trials", "2",
            "--out", out,
        )
        self.assertEqual(again.returncode, 2)
        self.assertEqual(again.stdout, b"")
        self.assertIn("FALHA:", again.stderr.decode("utf-8"))
        self.assertEqual(out.read_text(encoding="utf-8"), original)

        # trials=0 e modelo vazio retornam exit 2 no stderr.
        for extra_args in (
            ("--model", "m", "--effort", "e", "--trials", "0"),
            ("--model", "", "--effort", "e", "--trials", "1"),
        ):
            bad_out = Path(self.tmp.name) / f"bad-{extra_args[1]}-{extra_args[5]}.json"
            bad = run_cli("prepare", "--root", self.repo, "--baseline", "HEAD", *extra_args, "--out", bad_out)
            self.assertEqual(bad.returncode, 2)
            self.assertIn("FALHA:", bad.stderr.decode("utf-8"))
            self.assertNotIn("Traceback", bad.stderr.decode("utf-8"))
            self.assertFalse(bad_out.exists())

    def test_materialize_enforces_parity_slicing_and_prevents_path_escape(self):
        plan = prepare(self.repo, self.cases, "HEAD", "model-x", "medium", 1)

        # Condição candidate: só a skill do caso e suas dependências transitivas em knowledge/.
        cand_dir = Path(self.tmp.name) / "run-candidate"
        meta = materialize(plan, "demo-case", "candidate", cand_dir)
        ws = cand_dir / "workspace"
        self.assertTrue((ws / "nota.txt").is_file())
        self.assertTrue((ws / ".agents/skills/esclarecer/SKILL.md").is_file())
        self.assertTrue((ws / ".claude/skills/esclarecer/SKILL.md").is_file())
        self.assertFalse((ws / ".agents/skills/propor").exists())
        self.assertTrue((ws / "knowledge/writing/clear.md").is_file())
        self.assertTrue((ws / "knowledge/references.md").is_file())
        self.assertFalse((ws / "knowledge/README.md").exists())
        self.assertFalse((ws / "meta.json").exists())
        self.assertTrue((cand_dir / "meta.json").is_file())
        self.assertNotIn("criteria", meta)

        # Todos os links relativos na skill materializada resolvem dentro do workspace.
        skill_md = ws / ".agents/skills/esclarecer/SKILL.md"
        for _, relative in local_targets(skill_md.read_text(encoding="utf-8")):
            self.assertTrue((skill_md.parent / relative).resolve().is_file())

        # Condição without-skills: apenas os arquivos iniciais do caso.
        no_skills_dir = Path(self.tmp.name) / "run-without"
        materialize(plan, "demo-case", "without-skills", no_skills_dir)
        no_ws = no_skills_dir / "workspace"
        self.assertEqual(
            [p.relative_to(no_ws).as_posix() for p in sorted(no_ws.rglob("*")) if p.is_file()],
            ["nota.txt"],
        )

        # Recusa sobrescrever destino existente.
        with self.assertRaises(ValueError):
            materialize(plan, "demo-case", "without-skills", no_skills_dir)

        # Rejeita caminhos que tentem escapar do destino (em files ou bundles).
        for bad_path in ("../escape.txt", "a/../../escape.txt", "/abs.txt", "C:evil.txt", "a\\b.txt"):
            bad_plan = copy.deepcopy(plan)
            bad_plan["cases"][0]["files"] = {bad_path: "x"}
            bad_plan["case_hash"] = fingerprint(bad_plan["cases"])
            escape_dir = Path(self.tmp.name) / "escape-attempt"
            with self.assertRaises(ValueError):
                materialize(bad_plan, "demo-case", "without-skills", escape_dir)
            self.assertFalse(escape_dir.exists())

        # CLI materialize funciona e recusa sobrescrita.
        plan_path = Path(self.tmp.name) / "plan-cli.json"
        plan_path.write_text(json.dumps(plan, ensure_ascii=False), encoding="utf-8")
        cli_out = Path(self.tmp.name) / "cli-mat"
        proc = run_cli(
            "materialize", plan_path, "--case", "demo-case", "--variant", "baseline", "--out", cli_out,
            env={"PYTHONIOENCODING": "cp1252"},
        )
        self.assertEqual(proc.returncode, 0, proc.stderr.decode("utf-8", errors="replace"))
        self.assertIn("Materializado:", proc.stdout.decode("utf-8"))
        self.assertTrue((cli_out / "workspace/nota.txt").is_file())

    def test_real_cases_prepare_and_materialize_against_head(self):
        cases = load_cases()
        plan = prepare(ROOT, cases, "HEAD", "fixture-model", "medium", 1)
        validate_plan(plan)
        for case in cases:
            for variant in VARIANTS:
                dest = Path(self.tmp.name) / f"real-{case['id']}-{variant}"
                meta = materialize(plan, case["id"], variant, dest)
                self.assertEqual(meta["missing_skills"], [])
                ws = dest / "workspace"
                if variant == "without-skills":
                    self.assertFalse((ws / ".agents").exists())
                    self.assertFalse((ws / ".claude").exists())
                    self.assertFalse((ws / "knowledge").exists())
                else:
                    for skill in case["skills"]:
                        self.assertTrue((ws / f".agents/skills/{skill}/SKILL.md").is_file())
                        self.assertTrue((ws / f".claude/skills/{skill}/SKILL.md").is_file())


if __name__ == "__main__":
    unittest.main()
