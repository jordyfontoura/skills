"""Prova o comando `agentes` de `usar-persona` sem acessar o GitHub."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from check import ROOT


SOURCE = ROOT / "skills/development/usar-persona/agentes.mjs"
NODE = shutil.which("node")
PERSONA = {"id": 7, "slug": "time-exemplo",
           "email": "9+time-exemplo[bot]@users.noreply.github.com"}


@unittest.skipUnless(NODE, "Node.js ausente")
class PersonaTests(unittest.TestCase):
    def setUp(self):
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.base = Path(workspace.name)

    def evaluate(self, code):
        script = f"import * as a from {json.dumps(SOURCE.as_uri())};\n{code}"
        result = subprocess.run([NODE, "--input-type=module", "-e", script], cwd=self.base,
                                capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def environment(self):
        inherited = {**os.environ, "GITHUB_TOKEN": "da-pessoa", "GIT_AUTHOR_NAME": "Pessoa",
                     "GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "user.name",
                     "GIT_CONFIG_VALUE_0": "Pessoa"}
        return self.evaluate("console.log(JSON.stringify(a.childEnvironment("
                             f"{json.dumps(inherited)}, {json.dumps(PERSONA)}, 'ficticio')))")

    def git(self, *args, env=None, stdin=None):
        result = subprocess.run(["git", *args], cwd=self.base, env=env, input=stdin,
                                capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout.strip()

    def test_repository_address(self):
        found = self.evaluate("""console.log(JSON.stringify([
          'git@github.com:dono/app.git', 'https://github.com/dono/app', 'https://x@github.com/dono/app.git',
          'ssh://git@github.com/dono/app.git', 'dono/app', 'https://gitlab.com/dono/app',
          'https://github.com.example/dono/app', '',
        ].map((x) => a.parseRepository(x))))""")
        self.assertEqual(found, [{"owner": "dono", "repo": "app"}] * 5 + [None] * 3)

    def test_repository_in_gh_arguments(self):
        found = self.evaluate("""console.log(JSON.stringify([
          ['gh', 'pr', 'list', '-R', 'dono/app'], ['gh', 'pr', 'list', '--repo=dono/app'],
          ['gh', 'pr', 'view', 'https://github.com/dono/app/pull/3'], ['gh', 'pr', 'list'],
        ].map(a.repositoryFromArguments)))""")
        self.assertEqual(found, [{"owner": "dono", "repo": "app"}] * 3 + [None])

    def test_commit_belongs_to_the_persona(self):
        env = self.environment()
        self.assertNotIn("GITHUB_TOKEN", env)
        self.git("init", "-q")
        self.git("commit", "-q", "--allow-empty", "-m", "teste", env=env)
        self.assertEqual(self.git("log", "-1", "--format=%an|%ae|%cn|%ce"),
                         "|".join(["time-exemplo[bot]", PERSONA["email"]] * 2))

    def test_credential_replaces_the_one_from_the_person(self):
        env = self.environment()
        self.git("init", "-q")
        self.git("config", "credential.helper", "!echo password=da-pessoa #")
        self.git("remote", "add", "origin", "git@github.com:dono/app.git")
        self.assertEqual(self.git("remote", "get-url", "--push", "origin", env=env),
                         "https://github.com/dono/app.git")
        answer = self.git("credential", "fill", env=env, stdin="protocol=https\nhost=github.com\n\n")
        self.assertIn("username=x-access-token\npassword=ficticio", answer)
        self.assertNotIn("da-pessoa", answer)

    def test_credential_is_not_offered_to_other_hosts(self):
        env = self.environment()
        self.git("init", "-q")
        result = subprocess.run(["git", "credential", "fill"], cwd=self.base, env=env,
                                input="protocol=https\nhost=exemplo.invalid\n\n",
                                capture_output=True, text=True)
        self.assertNotIn("ficticio", result.stdout)

    def test_app_token_is_signed_and_short_lived(self):
        verified = self.evaluate("""
          import { createVerify, generateKeyPairSync } from 'node:crypto';
          const { privateKey, publicKey } = generateKeyPairSync('rsa', { modulusLength: 2048 });
          const [h, p, s] = a.appToken(7, privateKey, 1e12).split('.');
          const claims = JSON.parse(Buffer.from(p, 'base64url'));
          console.log(JSON.stringify([createVerify('RSA-SHA256').update(h + '.' + p)
            .verify(publicKey, s, 'base64url'), claims.iss, claims.exp - claims.iat]));""")
        self.assertEqual(verified, [True, "7", 600])

    def test_without_persona_it_stops_instead_of_using_the_person(self):
        result = subprocess.run([NODE, str(SOURCE), "git", "status"], cwd=self.base,
                                env={**os.environ, "AGENTES_HOME": str(self.base / "vazio")},
                                capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Nenhuma persona", result.stderr)


if __name__ == "__main__":
    unittest.main()
