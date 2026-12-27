"""Prova a conferência de roteiros de `demonstrar` sem abrir o navegador."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from check import ROOT


SOURCE = ROOT / "skills/development/demonstrar/record.mjs"
NODE = shutil.which("node")
VALID = {
    "title": "Cadastrar um cliente",
    "baseUrl": "${DEMO_BASE_URL}",
    "setup": [{"action": "goto", "value": "/login"},
              {"action": "fill", "target": {"label": "Senha"}, "value": "${DEMO_PASSWORD}"}],
    "steps": [{"chapter": "Cadastrar um cliente", "narration": "Veja como cadastrar."},
              {"action": "click", "target": {"role": "button", "name": "Novo"}, "caption": "Abra"},
              {"action": "wait", "target": {"text": "Salvo."}},
              {"action": "highlight", "target": {"text": "Salvo."}, "badge": "Depois", "tone": "after"},
              {"chapter": "Busca", "tag": "Novo", "items": ["Filtra a lista"], "tone": "neutral"},
              {"badge": ""},
              {"caption": "Pronto"}],
}


@unittest.skipUnless(NODE, "Node.js ausente")
class StoryboardTests(unittest.TestCase):
    def setUp(self):
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.base = Path(workspace.name)

    def run_recorder(self, command, script, *args, env=None):
        path = self.base / "roteiro.json"
        path.write_text(json.dumps(script), encoding="utf-8")
        environment = {key: value for key, value in os.environ.items() if not key.startswith("DEMO_")}
        return subprocess.run([NODE, str(SOURCE), command, str(path), *args], cwd=self.base,
                              env=environment | (env or {}), capture_output=True, text=True,
                              encoding="utf-8")

    def errors(self, **changes):
        result = self.run_recorder("check", VALID | changes)
        self.assertEqual(result.returncode, 1, result.stdout)
        return result.stderr

    def test_check_summarizes_a_valid_storyboard(self):
        result = self.run_recorder("check", VALID, env={"DEMO_PASSWORD": "s3gredo"})
        self.assertEqual(result.returncode, 0, result.stderr)
        summary = json.loads(result.stdout)
        self.assertEqual((summary["setup"], summary["steps"], summary["narrated"]), (2, 7, 1))
        self.assertEqual(summary["variables"], [{"name": "DEMO_BASE_URL", "defined": False},
                                                {"name": "DEMO_PASSWORD", "defined": True}])
        self.assertNotIn("s3gredo", result.stdout)

    def test_check_rejects_malformed_storyboards(self):
        cases = [
            ({"title": " "}, "title: informe"),
            ({"steps": []}, "steps: informe ao menos um passo"),
            ({"extra": 1}, "extra: campo desconhecido"),
            ({"viewport": {"width": 1281, "height": 720}}, "devem ser pares"),
            ({"narration": {"command": "piper"}}, "narration.command"),
            ({"steps": [{"action": "tap"}]}, "steps[0].action"),
            ({"steps": [{"action": "click"}]}, "click exige target"),
            ({"steps": [{"action": "fill", "target": {"label": "Nome"}}]}, "fill exige value"),
            ({"steps": [{"action": "click", "target": {"role": "button", "css": "#a"}}]},
             "steps[0].target: informe exatamente um"),
            ({"steps": [{"action": "wait", "value": 100, "url": "**/x"}]}, "wait exige só um"),
            ({"steps": [{"chapter": "Início", "action": "click"}]}, "um capítulo não executa ação"),
            ({"steps": [{"pause": 100}]}, "informe action, chapter"),
            ({"setup": [{"action": "goto", "value": "/", "caption": "Abrir"}]}, "a preparação não é gravada"),
            ({"setup": [{"action": "highlight", "target": {"css": "#a"}}]}, "a preparação não é gravada"),
            ({"steps": [{"action": "highlight"}]}, "highlight exige target"),
            ({"steps": [{"chapter": "Início", "items": []}]}, "steps[0].items"),
            ({"steps": [{"chapter": "Início", "badge": "Antes"}]}, "um capítulo não muda o selo"),
            ({"steps": [{"chapter": "Início", "tone": "red"}]}, "steps[0].tone"),
            ({"steps": [{"caption": "Veja", "tag": "Novo"}]}, "tag e items pertencem a um capítulo"),
            ({"steps": [{"caption": "Veja", "badge": 1}]}, "steps[0].badge"),
        ]
        for changes, expected in cases:
            with self.subTest(expected=expected):
                self.assertIn(expected, self.errors(**changes))

    def test_record_stops_before_the_browser_without_variables(self):
        result = self.run_recorder("record", VALID, "--out", "video.mp4")
        self.assertEqual(result.returncode, 1)
        self.assertIn("DEMO_BASE_URL, DEMO_PASSWORD", result.stderr)
        self.assertEqual(sorted(path.name for path in self.base.iterdir()), ["roteiro.json"])

    def test_record_requires_playwright_in_the_project(self):
        result = self.run_recorder("record", VALID, "--out", "video.mp4",
                                   env={"DEMO_BASE_URL": "http://localhost", "DEMO_PASSWORD": "x"})
        self.assertEqual(result.returncode, 1)
        self.assertIn("Playwright não encontrado", result.stderr)

    def test_record_requires_an_mp4_output(self):
        result = self.run_recorder("record", VALID, "--out", "video.gif")
        self.assertEqual(result.returncode, 1)
        self.assertIn(".mp4", result.stderr)


if __name__ == "__main__":
    unittest.main()
