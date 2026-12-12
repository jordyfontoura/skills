"""Verifica herança, alternativas ordenadas e falhas da política de modelos."""

import copy
import json
from pathlib import Path
import unittest

from model_policy import families, load_policy, resolve_ladder, resolve_policy, validate_policy


ROOT = Path(__file__).resolve().parents[1]


class ModelPolicyTests(unittest.TestCase):
    def setUp(self):
        # Fixture da v1: compatibilidade independente da política pessoal.
        self.policy = {
            "version": 1,
            "defaults": {"provider": "inherit", "model": "inherit", "effort": "inherit"},
            "roles": {name: {"when": "Trabalho autorizado.", "fallbacks": []} for name in
                      ("orchestrator", "planner", "implementer", "reviewer", "evaluator", "representative", "council")},
        }

    def test_initial_roles_inherit_without_pin_or_fallback(self):
        for role in self.policy["roles"]:
            with self.subTest(role=role):
                options = resolve_policy(self.policy, role)["candidates"]
                self.assertEqual(options, [{"provider": "inherit", "model": "inherit", "effort": "inherit"}])

    def test_legacy_result_shape_and_selection_remain_unchanged(self):
        expected = {"role": "implementer", "when": "Trabalho autorizado.",
                    "candidates": [dict(self.policy["defaults"])]}
        self.assertEqual(resolve_policy(self.policy, "implementer"), expected)
        self.assertEqual(resolve_policy(self.policy, "implementer", "hard"), expected)
        with self.assertRaisesRegex(ValueError, "nível desconhecido"):
            resolve_policy(self.policy, "implementer", "typo")

    def test_role_override_preserves_defaults_and_other_roles(self):
        self.policy["roles"]["representative"].update(provider="provider-a", model="model-a", effort="high")
        self.assertEqual(resolve_policy(self.policy, "representative")["candidates"][0],
                         {"provider": "provider-a", "model": "model-a", "effort": "high"})
        self.assertEqual(resolve_policy(self.policy, "implementer")["candidates"][0]["model"], "inherit")

    def test_explicit_defaults_and_effort_override_are_combined(self):
        self.policy["defaults"].update(provider="provider-a", model="model-a", effort="medium")
        self.policy["roles"]["planner"]["effort"] = "high"
        self.assertEqual(resolve_policy(self.policy, "planner")["candidates"][0],
                         {"provider": "provider-a", "model": "model-a", "effort": "high"})
        self.assertEqual(resolve_policy(self.policy, "implementer")["candidates"][0]["effort"], "medium")

    def test_fallback_order_and_explicit_effort_are_preserved(self):
        options = [{"provider": "provider-b", "model": "model-b", "effort": "medium"},
                   {"provider": "provider-a", "model": "model-c", "effort": "inherit"}]
        self.policy["roles"]["evaluator"]["fallbacks"] = options
        resolved = resolve_policy(self.policy, "evaluator")["candidates"]
        self.assertEqual(resolved[1:], options)
        resolved[1]["model"] = "edited"
        self.assertEqual(options[0]["model"], "model-b")

    def test_unknown_role_reference_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "sem configuração"):
            resolve_policy(self.policy, "unconfigured")
        with self.assertRaisesRegex(ValueError, "sem configuração"):
            validate_policy(self.policy, required_roles=["unconfigured"])

    def test_invalid_configurations_are_rejected(self):
        mutations = [
            lambda p: p.update(version=True),
            lambda p: p.update(version=3),
            lambda p: p["defaults"].update(provder="typo"),
            lambda p: p["defaults"].update(model=""),
            lambda p: p["roles"]["representative"].update(provider="provider-a"),
            lambda p: p["roles"]["council"].update(when=""),
            lambda p: p["roles"]["council"].update(modle="typo"),
            lambda p: p["roles"]["council"].update(effort=False),
            lambda p: p["roles"]["council"].update(fallbacks="model-a"),
            lambda p: p["roles"]["council"].update(fallbacks=[{"model": "model-a"}]),
            lambda p: p["roles"]["council"].update(fallbacks=[dict(p["defaults"])]),
        ]
        for mutation in mutations:
            policy = copy.deepcopy(self.policy)
            mutation(policy)
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                validate_policy(policy)

    def test_repeated_fallback_is_rejected(self):
        option = {"provider": "provider-a", "model": "model-a", "effort": "high"}
        self.policy["roles"]["reviewer"]["fallbacks"] = [option, dict(option)]
        with self.assertRaisesRegex(ValueError, "alternativa repetida"):
            validate_policy(self.policy)

    def test_explicit_primary_cannot_be_its_own_fallback(self):
        role = self.policy["roles"]["reviewer"]
        option = {"provider": "provider-a", "model": "model-a", "effort": "inherit"}
        role.update(option)
        role["fallbacks"] = [dict(option)]
        with self.assertRaisesRegex(ValueError, "alternativa repetida"):
            validate_policy(self.policy)


class ProfilePolicyTests(unittest.TestCase):
    def setUp(self):
        self.policy = load_policy(ROOT / "knowledge/agents/model-selection.md")

    def test_shared_cli_contract_cases(self):
        fixture = json.loads((ROOT / "cli/test/fixtures/policy-cases.json").read_text(encoding="utf-8"))
        for case in fixture["cases"]:
            policy = copy.deepcopy(fixture["base"])
            for change in case["changes"]:
                target = policy
                for key in change["path"][:-1]:
                    target = target[key]
                if change.get("delete"):
                    del target[change["path"][-1]]
                else:
                    target[change["path"][-1]] = change["value"]
            with self.subTest(case=case["name"]):
                if case["valid"]:
                    validate_policy(policy)
                else:
                    with self.assertRaises(ValueError):
                        validate_policy(policy)

    def test_personal_preferences_and_order(self):
        expected = {
            "simple": [("gpt-6-luna", "medium"), ("claude-haiku-5-5", "medium")],
            "default": [("gpt-6.1-sol", "medium"), ("claude-sonnet-5-5", "high")],
            "hard": [("claude-opus-5-5", "high"), ("gpt-6.1-sol", "high")],
            "orchestrator": [("claude-opus-5-5", "high"), ("gpt-6.1-sol", "high")],
            "representative": [("claude-opus-5-5", "high"), ("gpt-6.1-sol", "high")],
            "evaluator": [("claude-opus-5-5", "high"), ("gpt-6.1-sol", "high")],
        }
        for profile, pairs in expected.items():
            options = self.policy["profiles"][profile]["candidates"]
            self.assertEqual([(o["model"], o["effort"]) for o in options], pairs)
            for option in options:
                self.assertEqual(option["provider"], "codex" if option["model"].startswith("gpt-") else "claudeAgent")

    def test_personal_ladder_keeps_stage_order_and_limit(self):
        ladder = resolve_ladder(self.policy, "padrao")
        self.assertEqual(ladder["max_cycles"], 3)
        self.assertEqual([[(e["family"], e["model"], e["effort"]) for e in panel]
                          for panel in ladder["stages"]], [
            [("gpt", "gpt-6-luna", "xhigh"), ("claude", "claude-haiku-5-5", "xhigh")],
            [("gpt", "gpt-6.1-terra", "low"), ("claude", "claude-sonnet-5-5", "low")],
            [("gpt", "gpt-6.1-sol", "medium"), ("claude", "claude-opus-5-5", "medium"),
             ("gemini", "gemini-4-hydrogen", "low")],
            [("gpt", "gpt-6.2-astra", "low"), ("claude", "claude-fable-5-2", "medium"),
             ("gemini", "gemini-4-neon", "medium")],
        ])
        providers = {"gpt": "codex", "claude": "claudeAgent", "gemini": "antigravity"}
        for panel in ladder["stages"]:
            self.assertGreaterEqual(len(families(panel)), 2)
            for evaluator in panel:
                self.assertEqual(evaluator["provider"], providers[evaluator["family"]])
                self.assertNotIn("stage", evaluator)

    def test_legacy_ladder_has_one_evaluator_per_stage(self):
        legacy = copy.deepcopy(self.policy)
        legacy["ladders"]["padrao"]["stages"] = [
            {"provider": "codex", "model": "gpt-6-luna", "effort": "xhigh"},
            {"provider": "claudeAgent", "model": "claude-haiku-5-5", "effort": "xhigh"}]
        panels = resolve_ladder(legacy, "padrao")["stages"]
        self.assertEqual([[e["model"] for e in panel] for panel in panels],
                         [["gpt-6-luna"], ["claude-haiku-5-5"]])
        self.assertEqual(families(panels[0]), set())

    def test_ladder_panels_reject_inconsistent_stages(self):
        cases = {
            "todos os avaliadores ou em nenhum": lambda s: s[0].pop("stage"),
            "consecutivos": lambda s: s[-1].update(stage=6),
            "começam em 1": lambda s: [e.update(stage=e["stage"] + 1) for e in s],
            "nome inválido": lambda s: s[0].update(family="GPT 6"),
            "campos desconhecidos": lambda s: s[0].update(weight=2),
        }
        for message, change in cases.items():
            policy = copy.deepcopy(self.policy)
            change(policy["ladders"]["padrao"]["stages"])
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                validate_policy(policy)

    def test_ladders_are_optional_and_isolated(self):
        ladder = resolve_ladder(self.policy, "padrao")
        ladder["stages"][0][0]["effort"] = "low"
        self.assertEqual(self.policy["ladders"]["padrao"]["stages"][0]["effort"], "xhigh")
        without = copy.deepcopy(self.policy)
        del without["ladders"]["padrao"]["max_cycles"]
        self.assertIsNone(resolve_ladder(without, "padrao")["max_cycles"])
        del without["ladders"]
        validate_policy(without)
        with self.assertRaisesRegex(ValueError, "Escada sem configuração"):
            resolve_ladder(without, "padrao")

    def test_ladders_do_not_extend_version_1(self):
        policy = {"version": 1, "defaults": {"provider": "inherit", "model": "inherit", "effort": "inherit"},
                  "roles": {"planner": {"when": "Planejar.", "fallbacks": []}},
                  "ladders": copy.deepcopy(self.policy["ladders"])}
        with self.assertRaisesRegex(ValueError, "campos desconhecidos"):
            validate_policy(policy)

    def test_complexity_routing_and_protected_roles(self):
        for role in ("implementer", "reviewer"):
            for level in ("simple", "default", "hard"):
                result = resolve_policy(self.policy, role, level)
                self.assertEqual(result["profile"], level)
                self.assertEqual(result["complexity_applied"], level != "default")
        for role, profile in (("representative", "representative"), ("evaluator", "evaluator"),
                              ("council", "evaluator"), ("orchestrator", "orchestrator")):
            result = resolve_policy(self.policy, role, "hard")
            self.assertEqual(result["profile"], profile)
            self.assertFalse(result["complexity_applied"])

    def test_planner_routes_candidates_by_complexity(self):
        for level in ("simple", "default", "hard"):
            with self.subTest(level=level):
                result = resolve_policy(self.policy, "planner", level)
                self.assertEqual(result["profile"], level)
                self.assertEqual(result["candidates"], self.policy["profiles"][level]["candidates"])
                self.assertEqual(result["complexity_applied"], level != "default")
        self.assertEqual(resolve_policy(self.policy, "planner"),
                         resolve_policy(self.policy, "planner", "default"))

    def test_known_level_without_override_preserves_role(self):
        del self.policy["roles"]["implementer"]["complexity"]["hard"]
        result = resolve_policy(self.policy, "implementer", "hard")
        self.assertEqual(result["profile"], "default")
        self.assertFalse(result["complexity_applied"])
        with self.assertRaisesRegex(ValueError, "nível desconhecido"):
            resolve_policy(self.policy, "implementer", "medium")

    def test_resolved_options_are_isolated(self):
        result = resolve_policy(self.policy, "council")
        original = copy.deepcopy(resolve_policy(self.policy, "evaluator"))
        result["candidates"][0]["effort"] = "low"
        self.assertEqual(resolve_policy(self.policy, "evaluator"), original)

    def test_profile_names_do_not_imply_complexity(self):
        self.policy["roles"]["implementer"]["complexity"]["hard"] = "simple"
        self.assertEqual(resolve_policy(self.policy, "implementer", "hard")["profile"], "simple")

    def test_neutral_and_custom_roles(self):
        self.policy["profiles"]["neutral"] = {"candidates": [
            {"provider": "inherit", "model": "inherit", "effort": "inherit"}]}
        self.policy["roles"]["researcher"] = {"when": "Pesquisar fontes.", "profile": "neutral",
                                               "complexity": {"hard": "hard"}}
        self.assertEqual(resolve_policy(self.policy, "researcher")["candidates"][0]["model"], "inherit")
        self.assertEqual(resolve_policy(self.policy, "researcher", "hard")["profile"], "hard")

    def test_invalid_profile_policies_are_rejected(self):
        mutations = [
            lambda p: p.update(version=3),
            lambda p: p.update(defaults={}),
            lambda p: p.update(profiles={}),
            lambda p: p.update(roles={}),
            lambda p: p["profiles"].update({"Invalid": {"candidates": []}}),
            lambda p: p["profiles"]["simple"].update(candidates=[]),
            lambda p: p["profiles"]["simple"].update(candidates="typo"),
            lambda p: p["profiles"]["simple"]["candidates"][0].update(provider="inherit"),
            lambda p: p["profiles"]["simple"]["candidates"][1].update(provider="inherit", model="inherit"),
            lambda p: p["profiles"]["simple"]["candidates"].append(dict(p["profiles"]["simple"]["candidates"][0])),
            lambda p: p["roles"]["planner"].update(profile="absent"),
            lambda p: p["roles"]["planner"].update(profile=[]),
            lambda p: p["roles"]["planner"].update(fallbacks=[]),
            lambda p: p["roles"]["planner"].update(when=""),
            lambda p: p["roles"]["implementer"]["complexity"].update(default="default"),
            lambda p: p["roles"]["implementer"]["complexity"].update(medium="simple"),
            lambda p: p["roles"]["implementer"]["complexity"].update(hard="absent"),
            lambda p: p["roles"]["planner"].update(complexity=[]),
        ]
        for role in ("representative", "evaluator", "council"):
            policy = copy.deepcopy(self.policy)
            policy["roles"][role]["complexity"] = {}
            with self.assertRaisesRegex(ValueError, "não aceita mapa"):
                validate_policy(policy)
        for mutation in mutations:
            policy = copy.deepcopy(self.policy)
            mutation(policy)
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                validate_policy(policy)


if __name__ == "__main__":
    unittest.main()
