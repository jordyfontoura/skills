#!/usr/bin/env node
// Roda git e gh como a persona dos agentes, um GitHub App, sem mudar a conta da pessoa.
// Sem dependências: precisa só de Node.js 22+, git e gh.
import { spawn, spawnSync } from "node:child_process";
import { createSign, randomBytes } from "node:crypto";
import { chmodSync, copyFileSync, existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { createServer } from "node:http";
import { homedir } from "node:os";
import { join } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const API = "https://api.github.com";
const HELP = `Uso:
  agentes git <argumentos>    roda o git como a persona
  agentes gh <argumentos>     roda o gh como a persona
  agentes status              mostra a persona e se ela acessa o repositório atual
  agentes criar "<nome>"      cria o GitHub App da persona pelo navegador
  agentes comando <pasta>     instala o comando "agentes" numa pasta do PATH

A persona fica em ~/.agentes (ou em AGENTES_HOME). A chave não sai dessa pasta.`;

export const PERMISSIONS = {
  metadata: "read",
  contents: "write",
  pull_requests: "write",
  issues: "write",
  workflows: "write",
  actions: "read",
  checks: "read",
  statuses: "read",
};

const home = () => process.env.AGENTES_HOME || join(homedir(), ".agentes");

/** Dono e nome a partir do endereço de um repositório do GitHub, ou null. */
export function parseRepository(address = "") {
  const match = address
    .trim()
    .match(/^(?:(?:https:\/\/|ssh:\/\/)?(?:[^@/\s]+@)?github\.com[/:])?([\w.-]+)\/([\w.-]+?)(?:\.git)?\/?$/i);
  return match ? { owner: match[1], repo: match[2] } : null;
}

/** O repositório citado no comando do gh. */
export function repositoryFromArguments(args) {
  for (const [index, arg] of args.entries()) {
    if (arg === "-R" || arg === "--repo") return parseRepository(args[index + 1]);
    if (arg.startsWith("--repo=")) return parseRepository(arg.slice(7));
    const url = arg.match(/^https:\/\/github\.com\/([\w.-]+\/[\w.-]+)\/(?:pull|issues)\/\d+/i);
    if (url) return parseRepository(url[1]);
  }
  return null;
}

/** Assina o pedido do App. O GitHub aceita no máximo 10 minutos de validade. */
export function appToken(id, key, now = Date.now()) {
  const encode = (value) => Buffer.from(JSON.stringify(value)).toString("base64url");
  const seconds = Math.floor(now / 1000);
  const body = `${encode({ alg: "RS256", typ: "JWT" })}.${encode({ iat: seconds - 60, exp: seconds + 540, iss: String(id) })}`;
  return `${body}.${createSign("RSA-SHA256").update(body).sign(key, "base64url")}`;
}

/** O ambiente do git e do gh: identidade e credencial só para este processo. */
export function childEnvironment(base, persona, token) {
  const env = { ...base };
  // Variáveis da pessoa que mudariam o autor ou a conta usada.
  for (const name of Object.keys(env))
    if (/^(GITHUB_TOKEN|GH_ENTERPRISE_TOKEN|GITHUB_ENTERPRISE_TOKEN|GIT_ASKPASS|SSH_ASKPASS|GIT_CONFIG_(COUNT|KEY_\d+|VALUE_\d+|PARAMETERS)|GIT_(AUTHOR|COMMITTER)_\w+)$/i.test(name))
      delete env[name];
  const config = [
    // Endereços SSH usariam a chave da pessoa. Por HTTPS vale a credencial da persona.
    ["url.https://github.com/.insteadOf", "git@github.com:"],
    ["url.https://github.com/.insteadOf", "ssh://git@github.com/"],
    // O valor vazio descarta os guardadores de senha da pessoa.
    ["credential.helper", ""],
    ["credential.https://github.com.helper", ""],
    [
      "credential.https://github.com.helper",
      '!f() { test "$1" = get && printf "username=x-access-token\\npassword=%s\\n" "$GH_TOKEN"; }; f',
    ],
    ["commit.gpgsign", "false"],
    ["tag.gpgsign", "false"],
  ];
  config.forEach(([key, value], index) => {
    env[`GIT_CONFIG_KEY_${index}`] = key;
    env[`GIT_CONFIG_VALUE_${index}`] = value;
  });
  return Object.assign(env, {
    GIT_CONFIG_COUNT: String(config.length),
    GIT_TERMINAL_PROMPT: "0",
    // Se algo ainda apontar para SSH, falha em vez de usar a chave da pessoa.
    GIT_SSH_COMMAND: "false",
    GH_TOKEN: token,
    GH_PROMPT_DISABLED: "1",
    GIT_AUTHOR_NAME: `${persona.slug}[bot]`,
    GIT_AUTHOR_EMAIL: persona.email,
    GIT_COMMITTER_NAME: `${persona.slug}[bot]`,
    GIT_COMMITTER_EMAIL: persona.email,
  });
}

export function manifest(name, returnUrl, page) {
  return {
    name,
    url: page,
    description: "Commits e PRs feitos por agentes de código, com revisão de uma pessoa.",
    public: false,
    redirect_url: returnUrl,
    default_permissions: PERMISSIONS,
    default_events: [],
  };
}

class Failure extends Error {}

async function request(method, path, token, body) {
  const response = await fetch(API + path, {
    method,
    headers: {
      Accept: "application/vnd.github+json",
      "User-Agent": "agentes",
      ...(token && { Authorization: `Bearer ${token}` }),
      ...(body && { "Content-Type": "application/json" }),
    },
    body: body && JSON.stringify(body),
    signal: AbortSignal.timeout(20_000),
  });
  if (response.status === 404) return null;
  if (!response.ok) {
    const { message } = await response.json().catch(() => ({}));
    throw new Failure(`O GitHub respondeu ${response.status}: ${message ?? "sem detalhes"}`);
  }
  return response.status === 204 ? {} : response.json();
}

function readPersona() {
  const file = join(home(), "persona.json");
  if (!existsSync(file))
    throw new Failure(`Nenhuma persona em ${home()}. Crie uma com: agentes criar "<nome>"`);
  return {
    ...JSON.parse(readFileSync(file, "utf8")),
    key: readFileSync(join(home(), "chave.pem"), "utf8"),
  };
}

function savePrivate(name, content) {
  mkdirSync(home(), { recursive: true, mode: 0o700 });
  const file = join(home(), name);
  writeFileSync(file, content, { mode: 0o600 });
  if (process.platform !== "win32") return chmodSync(file, 0o600);
  // No Windows, o modo do arquivo não limita quem lê.
  const user = `${process.env.USERDOMAIN}\\${process.env.USERNAME}`;
  const result = spawnSync("icacls", [file, "/inheritance:r", "/grant:r", `${user}:F`], { stdio: "ignore" });
  if (result.status !== 0) throw new Failure(`Não consegui restringir a leitura de ${file}.`);
}

function currentRepository(args) {
  // "git -C <pasta>" trabalha em outro lugar.
  const folder = args[0] === "git" && args[1] === "-C" ? args[2] : ".";
  const named = args[0] === "gh" ? repositoryFromArguments(args) : null;
  if (named) return named;
  const remote = spawnSync("git", ["-C", folder, "config", "--get", "remote.origin.url"], { encoding: "utf8" });
  const repository = parseRepository(remote.stdout);
  if (!repository)
    throw new Failure("Não achei um repositório do GitHub aqui. Entre na pasta dele ou use -R dono/nome.");
  return repository;
}

/** Credencial de 1 hora, válida só para um repositório. */
async function installationToken(persona, { owner, repo }) {
  const jwt = appToken(persona.id, persona.key);
  const installation = await request("GET", `/repos/${owner}/${repo}/installation`, jwt);
  if (!installation)
    throw new Failure(
      `A persona ${persona.slug} não está instalada em ${owner}/${repo}.\n` +
        `Quem administra o repositório instala em https://github.com/apps/${persona.slug}/installations/new`,
    );
  return request("POST", `/app/installations/${installation.id}/access_tokens`, jwt, { repositories: [repo] });
}

async function run(args) {
  const persona = readPersona();
  const { token } = await installationToken(persona, currentRepository(args));
  const child = spawn(args[0], args.slice(1), {
    stdio: "inherit",
    env: childEnvironment(process.env, persona, token),
  });
  for (const signal of ["SIGINT", "SIGTERM"]) process.on(signal, () => child.kill(signal));
  const code = await new Promise((resolve, reject) => {
    child.on("error", reject);
    child.on("exit", (status) => resolve(status ?? 1));
  });
  // A credencial deixa de valer já. Se isto falhar, ela vence sozinha em 1 hora.
  await request("DELETE", "/installation/token", token).catch(() => {});
  process.exitCode = code;
}

async function status() {
  const persona = readPersona();
  const repository = currentRepository(["git"]);
  const access = await installationToken(persona, repository);
  await request("DELETE", "/installation/token", access.token).catch(() => {});
  console.log(`Persona: ${persona.slug}[bot]`);
  console.log(`Acessa: ${access.repositories.map((r) => r.full_name).join(", ")}`);
  console.log(`Permissões: ${Object.entries(access.permissions).map(([k, v]) => `${k}=${v}`).join(", ")}`);
}

const escapeHtml = (text) =>
  text.replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);

/** Cria o App pelo fluxo de manifesto: a pessoa confirma no GitHub e a chave volta direto para cá. */
async function create(name, page) {
  if (!name || name.length > 34) throw new Failure("Informe um nome de até 34 caracteres.");
  if (existsSync(join(home(), "persona.json")))
    throw new Failure(`Já existe uma persona em ${home()}. Mova a pasta ou use outra em AGENTES_HOME.`);
  const state = randomBytes(24).toString("hex");
  await new Promise((resolve, reject) => {
    const server = createServer(async (incoming, response) => {
      const send = (code, text) => {
        response.writeHead(code, {
          "Content-Type": "text/html; charset=utf-8",
          "Cache-Control": "no-store",
          "Referrer-Policy": "no-referrer",
        });
        response.end(
          `<!doctype html><html lang="pt-BR"><meta name="viewport" content="width=device-width"><title>Persona dos agentes</title><body style="font:18px system-ui;max-width:36rem;margin:12vh auto;padding:0 1rem;line-height:1.5">${text}`,
        );
      };
      const origin = `http://127.0.0.1:${server.address().port}`;
      const url = new URL(incoming.url, origin);
      if (url.pathname === "/") {
        const data = escapeHtml(JSON.stringify(manifest(name, `${origin}/volta`, page)));
        return send(200, `<h1>Criar ${escapeHtml(name)}</h1><p>O GitHub vai abrir com tudo preenchido. Confira o nome e confirme.</p><form method="post" action="https://github.com/settings/apps/new?state=${state}"><input type="hidden" name="manifest" value="${data}"><button style="font:inherit;padding:.6rem 1.2rem">Continuar no GitHub</button></form>`);
      }
      if (url.pathname !== "/volta") return send(404, "<p>Página não encontrada.</p>");
      const code = url.searchParams.get("code");
      if (url.searchParams.get("state") !== state || !/^[\w-]+$/.test(code ?? ""))
        return send(400, "<p>Esta resposta não veio do pedido em andamento. Comece de novo.</p>");
      try {
        const app = await request("POST", `/app-manifests/${code}/conversions`);
        if (!app) throw new Failure("O código do GitHub venceu ou já foi usado.");
        savePrivate("chave.pem", app.pem);
        // A chave só é entregue uma vez: grava tudo antes de consultar o usuário do bot.
        const save = (prefix) =>
          savePrivate(
            "persona.json",
            `${JSON.stringify({ id: app.id, slug: app.slug, email: `${prefix}${app.slug}[bot]@users.noreply.github.com` }, null, 2)}\n`,
          );
        save("");
        const bot = await request("GET", `/users/${encodeURIComponent(`${app.slug}[bot]`)}`).catch(() => null);
        if (bot) save(`${bot.id}+`);
        else console.log("Não achei o número do bot. Os commits podem aparecer sem a foto dele.");
        response.writeHead(302, { Location: `https://github.com/apps/${app.slug}/installations/new` }).end();
        console.log(`Persona criada: ${app.slug}[bot]. Falta instalar o App nos repositórios escolhidos.`);
        server.close();
        server.closeAllConnections();
        resolve();
      } catch (error) {
        send(500, `<p>${escapeHtml(error.message)}</p>`);
        reject(error);
      }
    });
    server.listen(Number(process.env.AGENTES_PORT) || 0, "127.0.0.1", () =>
      console.log(`Abra neste computador: http://127.0.0.1:${server.address().port}/`),
    );
  });
}

function installCommand(folder) {
  if (!folder) throw new Failure("Informe uma pasta do PATH, como ~/.local/bin.");
  mkdirSync(folder, { recursive: true });
  mkdirSync(home(), { recursive: true, mode: 0o700 });
  const script = join(home(), "agentes.mjs");
  const source = fileURLToPath(import.meta.url);
  if (source !== script) copyFileSync(source, script);
  writeFileSync(join(folder, "agentes"), `#!/bin/sh\nexec node "${script.replaceAll("\\", "/")}" "$@"\n`, { mode: 0o755 });
  if (process.platform === "win32")
    writeFileSync(join(folder, "agentes.cmd"), `@echo off\r\nnode "${script}" %*\r\n`);
  console.log(`Comando instalado em ${folder}.`);
}

async function main(args) {
  const [command, value, page] = args;
  if (command === "git" || command === "gh") return run(args);
  if (command === "status") return status();
  if (command === "criar") return create(value, page ?? "https://github.com");
  if (command === "comando") return installCommand(value);
  console.log(HELP);
  if (command && command !== "ajuda" && command !== "--help") process.exitCode = 1;
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href)
  main(process.argv.slice(2)).catch((error) => {
    console.error(error instanceof Failure ? error.message : `Falha inesperada: ${error.message}`);
    process.exitCode = 1;
  });
