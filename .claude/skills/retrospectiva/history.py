"""Mede o histórico de conversas de um projeto e gera o relatório HTML de `retrospectiva`.

Lê somente os registros locais do Claude Code e do Codex cujo diretório de trabalho pertence
ao projeto. Usa apenas a biblioteca padrão do Python 3.11+.

    python history.py collect --project . --days 30 --data dados.json
    python history.py render --data dados.json --notes leitura.json --out relatorio.html
"""

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from html import escape
import json
import math
from pathlib import Path
import re
import subprocess
import sys


SECRET = re.compile(r"(?i)\b(sk-[\w-]{8,}|gh[pousr]_\w{8,}|xox[abp]-[\w-]{8,}|AKIA\w{12,}"
                    r"|(?:token|secret|password|senha|api[_-]?key)\s*[=:]\s*\S+)")
SKILL_MENTION = re.compile(r"(?<![\w$/])[$/](?:[\w-]+:)?([a-z][a-z0-9]*(?:-[a-z0-9]+)*)(?![\w-])")
COMMAND_NAME = re.compile(r"<command-name>/?(?:[\w-]+:)?([\w-]+)</command-name>")
NESTED_TOOL = re.compile(r"\btools\.(\w+)\s*\(")
CODEX_COMMAND = re.compile(r"""\bcmd\s*:\s*(["'`])((?:\\.|(?!\1).)*)\1""", re.S)
TOKEN_KINDS = ("input", "cache_read", "cache_write", "output")
REPEAT_THRESHOLD = 3
IDLE_GAP = 1800  # Intervalos maiores que este, em segundos, não contam como trabalho do turno.
# Em que o agente gastou cada intervalo de um turno, na ordem em que o relatório lista.
ACTIVITIES = (("model", "Modelo pensando e escrevendo"), ("shell", "Comandos no terminal"),
              ("agents", "Subagentes e delegações"), ("web", "Pesquisa e páginas da web"),
              ("read", "Leitura e busca de arquivos"), ("edit", "Edição de arquivos"),
              ("tools", "Outras ferramentas"))


def clean(text, limit):
    text = SECRET.sub("[segredo omitido]", " ".join(str(text).split()))
    return text if len(text) <= limit else text[:limit - 1] + "…"


def moment(value):
    if not isinstance(value, str):
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)


def records(path):
    with open(path, encoding="utf-8", errors="replace") as handle:
        for line in handle:
            try:
                record = json.loads(line)
            except ValueError:
                continue
            if isinstance(record, dict):
                yield record


def normal(path):
    return str(path).replace("\\", "/").rstrip("/").lower()


def error_key(message):
    """Agrupa mensagens que só diferem por caminhos, números ou identificadores."""
    line = next((part for part in str(message).splitlines() if part.strip()), "")
    line = re.sub(r"<[^>]{1,40}>", " ", line)
    line = re.sub(r"(?:[A-Za-z]:)?[\\/][\w.\\/ ~-]+", "<caminho>", line)
    line = re.sub(r"\b[0-9a-f]{8,}\b", "<id>", line)
    line = re.sub(r"\d+", "N", line)
    return clean(line, 140)


def command_key(command):
    """Reduz um comando ao programa e ao subcomando, para contar repetições."""
    steps = [step.strip() for step in re.split(r"&&|\|\||[;|\n]", str(command)) if step.strip()]
    for step in steps:
        words = [word for word in step.split() if not re.match(r"^\w+=", word)]
        if words and words[0] not in ("cd", "pushd", "Set-Location", "export", "set"):
            break
    else:
        return clean(steps[0] if steps else "", 60)
    # Caminhos, variáveis e textos entre aspas mudam a cada chamada e não identificam o comando.
    extra = []
    for word in words[1:3]:
        if re.search(r"""[/\\"'$<>(){}]""", word):
            break
        extra.append(word)
    return clean(" ".join([words[0].strip("\"'").replace("\\", "/").rsplit("/", 1)[-1], *extra]), 60)


def tool_activity(name):
    """Classifica uma ferramenta na atividade a que seu tempo de espera pertence."""
    lowered = str(name).lower()
    if lowered in ("bash", "powershell", "exec_command", "shell", "local_shell"):
        return "shell"
    if lowered in ("agent", "task", "workflow") or "delegate" in lowered or "spawn_agent" in lowered:
        return "agents"
    if any(word in lowered for word in ("web", "browser", "preview")):
        return "web"
    if lowered in ("read", "grep", "glob", "toolsearch", "view_image"):
        return "read"
    if lowered in ("edit", "write", "multiedit", "notebookedit", "apply_patch"):
        return "edit"
    return "tools"


def local_day(when):
    return when.astimezone().date().isoformat()


class Session:
    def __init__(self, provider, identifier, path):
        self.provider, self.id, self.path = provider, identifier, str(path)
        self.title, self.cwd, self.branch = "", "", ""
        self.start = self.end = None
        self.tokens = Counter()
        self.subagent_tokens = Counter()
        self.models = Counter()
        self.model_tokens, self.model_seconds = defaultdict(Counter), Counter()
        self.activity = Counter()
        self.daily = defaultdict(lambda: {"seconds": 0.0, "models": Counter()})
        self.tools, self.errors = Counter(), Counter()
        self.error_samples = defaultdict(lambda: {"count": 0, "sample": ""})
        self.reads, self.commands = Counter(), Counter()
        self.skills = Counter()
        self.prompts = self.interruptions = self.compactions = self.subagents = 0
        self.active = self.longest_turn = 0.0
        self.peak_context = 0
        self.cost_usd = None
        self._turn = self._last = None

    def mark(self, when):
        if when is not None:
            self.start = min(self.start or when, when)
            self.end = max(self.end or when, when)

    def seen(self, when, activity, model=None):
        """Registra um momento; o intervalo desde o anterior vai para `activity`, salvo `None`."""
        if when is None:
            return
        self.mark(when)
        if self._turn is not None and self._last and activity:
            gap = (when - self._last).total_seconds()
            if 0 < gap <= IDLE_GAP:
                self._turn += gap
                self.activity[activity] += gap
                self.daily[local_day(when)]["seconds"] += gap
                if model:
                    self.model_seconds[model] += gap
        self._last = when

    def spend(self, model, amounts, when):
        self.models[model] += sum(amounts.values())
        self.model_tokens[model].update(amounts)
        day = when or self.end or self.start
        if day:
            self.daily[local_day(day)]["models"][model] += sum(amounts.values())

    def open_turn(self, when):
        self.close_turn()
        self._turn, self._last = 0.0, when

    def close_turn(self):
        if self._turn:
            self.active += self._turn
            self.longest_turn = max(self.longest_turn, self._turn)
        self._turn = None

    def prompt(self, text, when, known):
        self.prompts += 1
        self.open_turn(when)
        if not self.title:
            self.title = clean(text, 90)
        for name in set(SKILL_MENTION.findall(text)):
            if name in known:
                self.skills[name] += 1

    def tool(self, name, arguments, root):
        self.tools[name] += 1
        if name == "Read" and arguments.get("file_path"):
            path = str(arguments["file_path"]).replace("\\", "/")
            self.reads[path[len(root) + 1:] if normal(path).startswith(root + "/") else path] += 1
        elif name in ("Bash", "PowerShell", "exec_command") and arguments.get("command"):
            self.commands[command_key(arguments["command"])] += 1
        elif name == "Skill" and arguments.get("skill"):
            self.skills[str(arguments["skill"]).split(":")[-1]] += 1

    def error(self, tool, message, command=None):
        self.errors[tool] += 1
        pattern = error_key(message)
        if command:
            pattern = f"{command_key(command)}: {pattern}"
        entry = self.error_samples[f"{tool}\t{pattern}"]
        entry["count"] += 1
        entry["sample"] = entry["sample"] or clean(message, 260)

    def export(self):
        self.close_turn()
        return {
            "provider": self.provider, "id": self.id, "path": self.path, "title": self.title,
            "branch": self.branch, "start": self.start.isoformat() if self.start else None,
            "end": self.end.isoformat() if self.end else None,
            "wall_seconds": (self.end - self.start).total_seconds() if self.start else 0,
            "active_seconds": self.active, "longest_turn_seconds": self.longest_turn,
            "prompts": self.prompts, "interruptions": self.interruptions,
            "compactions": self.compactions, "subagents": self.subagents,
            "tokens": {kind: self.tokens[kind] for kind in TOKEN_KINDS},
            "subagent_tokens": {kind: self.subagent_tokens[kind] for kind in TOKEN_KINDS},
            "peak_context": self.peak_context, "cost_usd": self.cost_usd,
            "models": {k: v for k, v in self.models.items() if v},
            "model_tokens": {k: {kind: v[kind] for kind in TOKEN_KINDS}
                             for k, v in self.model_tokens.items() if sum(v.values())},
            "model_seconds": dict(self.model_seconds), "activity": dict(self.activity),
            "daily": {day: {"seconds": entry["seconds"], "models": dict(entry["models"])}
                      for day, entry in sorted(self.daily.items())},
            "tools": dict(self.tools), "errors": dict(self.errors),
            "error_samples": dict(self.error_samples), "skills": dict(self.skills),
            "reads": {k: v for k, v in self.reads.items() if v >= REPEAT_THRESHOLD},
            "commands": {k: v for k, v in self.commands.items() if v >= REPEAT_THRESHOLD},
        }


def text_of(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(str(block.get("text", "")) for block in content
                         if isinstance(block, dict) and block.get("type") in ("text", "input_text"))
    return ""


def read_claude(path, root, known, session=None):
    """Lê uma conversa do Claude Code; com `session`, soma um subagente à conversa principal."""
    main = session is None
    session = session or Session("claude", path.stem, path)
    requests, calls, attributed = {}, {}, set()
    for record in records(path):
        kind = record.get("type")
        when = moment(record.get("timestamp"))
        if main:
            # O intervalo que termina numa resposta foi do modelo; num resultado, da ferramenta.
            # Uma mensagem do usuário encerra uma espera, que não é trabalho do agente. Os demais
            # registros, como a fila de mensagens, não marcam o início nem o fim de uma ação.
            if kind == "assistant":
                session.seen(when, "model", (record.get("message") or {}).get("model"))
            elif kind == "user":
                blocks = (record.get("message") or {}).get("content")
                done = next((b for b in blocks if isinstance(b, dict) and b.get("type") == "tool_result"),
                            None) if isinstance(blocks, list) else None
                session.seen(when, tool_activity(calls.get(done.get("tool_use_id"), ("?",))[0])
                             if done else None)
            else:
                session.mark(when)
            session.cwd = session.cwd or record.get("cwd") or ""
            session.branch = record.get("gitBranch") or session.branch
        if kind == "custom-title" and main:
            session.title = clean(record.get("customTitle", ""), 90) or session.title
        elif kind == "cost-state" and main:
            cost = record.get("totalCostUSD")
            if isinstance(cost, (int, float)):
                session.cost_usd = max(session.cost_usd or 0, cost)
        elif kind == "system" and record.get("subtype") == "compact_boundary":
            session.compactions += 1
        elif kind == "assistant":
            message = record.get("message") or {}
            if isinstance(message.get("usage"), dict) and message.get("id"):
                # Cada bloco da mesma resposta repete o uso; vale um registro por resposta.
                requests[message["id"]] = (message.get("model") or "desconhecido", message["usage"], when)
            if main and record.get("attributionSkill"):
                attributed.add(str(record["attributionSkill"]).split(":")[-1])
            for block in message.get("content") or []:
                if isinstance(block, dict) and block.get("type") == "tool_use":
                    arguments = block.get("input") if isinstance(block.get("input"), dict) else {}
                    calls[block.get("id")] = (block.get("name", "?"), arguments.get("command"))
                    session.tool(block.get("name", "?"), arguments, root)
        elif kind == "user":
            content = (record.get("message") or {}).get("content")
            results = [b for b in content if isinstance(b, dict) and b.get("type") == "tool_result"] \
                if isinstance(content, list) else []
            for block in results:
                if block.get("is_error"):
                    name, command = calls.get(block.get("tool_use_id"), ("?", None))
                    session.error(name, text_of(block.get("content")) or block.get("content") or "",
                                  command)
            text = text_of(content).strip()
            if results or not text or not main or record.get("isMeta") \
                    or record.get("isCompactSummary") or record.get("isSidechain"):
                continue
            if text.startswith("[Request interrupted"):
                session.interruptions += 1
                continue
            command = COMMAND_NAME.search(text)
            if command:
                if command[1] in known:
                    session.skills[command[1]] += 1
                session.prompts += 1
                session.open_turn(when)
            elif not text.startswith("<"):
                session.prompt(text, when, known)
    for name in attributed - set(session.skills):
        session.skills[name] = 1
    target = session.tokens if main else session.subagent_tokens
    for model, usage, when in requests.values():
        amounts = {"input": usage.get("input_tokens") or 0,
                   "cache_read": usage.get("cache_read_input_tokens") or 0,
                   "cache_write": usage.get("cache_creation_input_tokens") or 0,
                   "output": usage.get("output_tokens") or 0}
        target.update(amounts)
        session.spend(model, amounts, when)
        if main:
            # Uma resposta com várias iterações soma o uso de todas; o contexto é o da maior.
            steps = [step for step in usage.get("iterations") or [usage] if isinstance(step, dict)]
            session.peak_context = max([session.peak_context] + [
                sum(step.get(key) or 0 for key in
                    ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
                for step in steps])
    if main:
        for child in sorted((path.with_suffix("") / "subagents").glob("*.jsonl")):
            session.subagents += 1
            read_claude(child, root, known, session)
    return session


def read_codex(path, root, known):
    session = Session("codex", path.stem[-36:], path)
    calls, usage = {}, None
    for record in records(path):
        kind, payload = record.get("type"), record.get("payload")
        if not isinstance(payload, dict):
            continue
        when = moment(record.get("timestamp"))
        inner = payload.get("type")
        finished = kind == "response_item" and inner in ("custom_tool_call_output", "function_call_output")
        session.seen(when, tool_activity(calls.get(payload.get("call_id"), "?")) if finished else "model",
                     None if finished else next(reversed(session.models), None))
        if kind == "session_meta":
            session.cwd = payload.get("cwd") or session.cwd
            session.id = payload.get("id") or session.id
        elif kind == "turn_context":
            session.branch = (payload.get("git") or {}).get("branch") or session.branch \
                if isinstance(payload.get("git"), dict) else session.branch
            session.models[payload.get("model") or "desconhecido"] += 0
        elif kind == "event_msg":
            if inner == "token_count" and isinstance((payload.get("info") or {}).get("total_token_usage"), dict):
                usage = payload["info"]["total_token_usage"]
            elif inner == "task_complete":
                session.close_turn()
            elif inner == "turn_aborted":
                session.interruptions += 1
                session.close_turn()
            elif inner and "compact" in inner:
                session.compactions += 1
            elif inner == "item_completed" and (payload.get("item") or {}).get("type") == "UserMessage":
                session.prompt(text_of(payload["item"].get("content")), when, known)
            elif inner == "user_message" and payload.get("message"):
                session.prompt(str(payload["message"]), when, known)
        elif kind == "response_item" and inner in ("custom_tool_call", "function_call"):
            name, source = payload.get("name", "?"), payload.get("input") or payload.get("arguments") or ""
            names = NESTED_TOOL.findall(str(source)) if name == "exec" else []
            calls[payload.get("call_id")] = names[0] if names else name
            for nested in names or [name]:
                session.tool(nested, {}, root)
            for match in CODEX_COMMAND.finditer(str(source)):
                session.commands[command_key(match[2])] += 1
        elif kind == "response_item" and inner in ("custom_tool_call_output", "function_call_output"):
            output = payload.get("output")
            text = output if isinstance(output, str) else text_of(output)
            if text.startswith("Script failed") or "Script error:" in text[:400]:
                detail = text.split("Script error:", 1)[-1] if "Script error:" in text else text
                session.error(calls.get(payload.get("call_id"), "?"), detail)
    if usage:
        cached = usage.get("cached_input_tokens") or 0
        session.tokens.update({"input": max((usage.get("input_tokens") or 0) - cached, 0),
                               "cache_read": cached,
                               "cache_write": usage.get("cache_write_input_tokens") or 0,
                               "output": usage.get("output_tokens") or 0})
        session.spend(next(reversed(session.models), "desconhecido"), dict(session.tokens), session.end)
    return session


def first_cwd(path, limit=60):
    for index, record in enumerate(records(path)):
        payload = record.get("payload")
        cwd = record.get("cwd") or (payload.get("cwd") if isinstance(payload, dict) else None)
        if cwd or index >= limit:
            return cwd or ""
    return ""


def project_roots(project, extra):
    """Raiz do projeto, worktrees do Git e raízes informadas, em forma comparável."""
    roots = {normal(project.resolve())} | {normal(Path(p).resolve()) for p in extra}
    try:
        listing = subprocess.run(["git", "-C", str(project), "worktree", "list", "--porcelain"],
                                 capture_output=True, text=True, encoding="utf-8", timeout=20).stdout
    except (OSError, subprocess.SubprocessError):
        listing = ""
    roots |= {normal(line[9:]) for line in listing.splitlines() if line.startswith("worktree ")}
    return roots


def belongs(cwd, roots, name):
    cwd = normal(cwd)
    return bool(cwd) and (any(cwd == root or cwd.startswith(root + "/") for root in roots)
                          or f"/worktrees/{name}/" in cwd + "/")


def known_skills(project):
    names = set()
    for pattern in (".claude/skills/*/SKILL.md", ".agents/skills/*/SKILL.md", "skills/*/*/SKILL.md"):
        names |= {path.parent.name for path in project.glob(pattern)}
    return names


def collect(project, days, claude_home, codex_home, extra=()):
    project = project.resolve()
    root, name = normal(project), project.name.lower()
    roots, known = project_roots(project, extra), known_skills(project)
    since = datetime.now(timezone.utc) - timedelta(days=days)
    sources = {"claude": {"home": str(claude_home), "examined": 0, "included": 0},
               "codex": {"home": str(codex_home), "examined": 0, "included": 0}}
    sessions = []

    def consider(provider, path, reader):
        if datetime.fromtimestamp(path.stat().st_mtime, timezone.utc) < since:
            return
        sources[provider]["examined"] += 1
        if not belongs(first_cwd(path), roots, name):
            return
        session = reader(path, root, known)
        if session.end and session.end >= since and (session.prompts or sum(session.tokens.values())):
            sources[provider]["included"] += 1
            sessions.append(session.export())

    slugs = {re.sub(r"[^a-z0-9]", "-", item) for item in roots}
    directory = claude_home / "projects"
    for folder in sorted(directory.iterdir()) if directory.is_dir() else []:
        lowered = folder.name.lower()
        if folder.is_dir() and (lowered in slugs or f"worktrees-{name}-" in lowered):
            for path in sorted(folder.glob("*.jsonl")):
                consider("claude", path, read_claude)
    for folder in ("sessions", "archived_sessions"):
        for path in sorted((codex_home / folder).rglob("*.jsonl")) if (codex_home / folder).is_dir() else []:
            consider("codex", path, read_codex)
    sessions.sort(key=lambda item: item["start"] or "")
    return {"project": str(project), "generated": datetime.now(timezone.utc).isoformat(),
            "days": days, "since": since.isoformat(), "sources": sources,
            "known_skills": sorted(known), "sessions": sessions, "totals": summarize(sessions)}


def total_tokens(session):
    return sum(session["tokens"].values()) + sum(session["subagent_tokens"].values())


def summarize(sessions):
    tokens, models, tools, errors, days = Counter(), Counter(), Counter(), Counter(), defaultdict(Counter)
    skills, clusters = defaultdict(Counter), {}
    reads, commands = defaultdict(Counter), defaultdict(Counter)
    activities, day_models, model_stats = Counter(), defaultdict(Counter), {}
    for session in sessions:
        activities.update(session["activity"])
        for model, kinds in session["model_tokens"].items():
            stat = model_stats.setdefault(model, {"name": model, "tokens": Counter(), "seconds": 0.0,
                                                  "sessions": 0})
            stat["tokens"].update(kinds)
            stat["sessions"] += 1
            stat["seconds"] += session["model_seconds"].get(model, 0)
        for day, entry in session["daily"].items():
            days[day].update(active_seconds=entry["seconds"], tokens=sum(entry["models"].values()))
            day_models[day].update(entry["models"])
        for kind in TOKEN_KINDS:
            tokens[kind] += session["tokens"][kind] + session["subagent_tokens"][kind]
        models.update(session["models"])
        tools.update(session["tools"])
        errors.update(session["errors"])
        day = (moment(session["start"]) or datetime.now(timezone.utc)).astimezone().date().isoformat()
        days[day].update(sessions=1, errors=sum(session["errors"].values()))
        for name, mentions in session["skills"].items():
            skills[name].update(sessions=1, mentions=mentions, tokens=total_tokens(session),
                                active_seconds=session["active_seconds"],
                                errors=sum(session["errors"].values()))
        for key, entry in session["error_samples"].items():
            cluster = clusters.setdefault(key, {"tool": key.split("\t")[0], "pattern": key.split("\t", 1)[1],
                                                "count": 0, "sessions": 0, "sample": entry["sample"]})
            cluster["count"] += entry["count"]
            cluster["sessions"] += 1
        for source, target in ((session["reads"], reads), (session["commands"], commands)):
            for key, count in source.items():
                target[key].update(count=count, sessions=1)
                target[key]["max"] = max(target[key]["max"], count)
    costs = [s["cost_usd"] for s in sessions if s["cost_usd"] is not None]
    calls = sum(tools.values())
    return {
        "sessions": len(sessions), "prompts": sum(s["prompts"] for s in sessions),
        "active_seconds": sum(s["active_seconds"] for s in sessions),
        "tokens": dict(tokens), "cost_usd": sum(costs) if costs else None, "cost_sessions": len(costs),
        "tool_calls": calls, "tool_errors": sum(errors.values()),
        "compactions": sum(s["compactions"] for s in sessions),
        "interruptions": sum(s["interruptions"] for s in sessions),
        "subagents": sum(s["subagents"] for s in sessions),
        "models": dict(models.most_common()),
        "tools": [{"name": n, "calls": c, "errors": errors[n]} for n, c in tools.most_common()],
        "activities": {key: activities[key] for key, _ in ACTIVITIES if activities[key]},
        "model_stats": sorted(({**stat, "tokens": {kind: stat["tokens"][kind] for kind in TOKEN_KINDS}}
                               for stat in model_stats.values()),
                              key=lambda stat: -sum(stat["tokens"].values())),
        "days": [{"day": d, "sessions": days[d]["sessions"], "tokens": days[d]["tokens"],
                  "active_seconds": days[d]["active_seconds"], "errors": days[d]["errors"],
                  "models": dict(day_models[d])} for d in sorted(days)],
        "skills": sorted(({"name": n, **v} for n, v in skills.items()), key=lambda i: -i["tokens"]),
        "errors": sorted(clusters.values(), key=lambda i: -i["count"]),
        "rereads": sorted(({"file": k, **v} for k, v in reads.items()), key=lambda i: -i["count"]),
        "commands": sorted(({"command": k, **v} for k, v in commands.items()), key=lambda i: -i["count"]),
    }


def load_notes(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("highlights", []), list):
        raise ValueError("leitura: esperado um objeto com a lista `highlights`")
    for index, item in enumerate(data.get("highlights", []), 1):
        missing = [key for key in ("title", "text", "source") if not str(item.get(key, "")).strip()]
        if missing:
            raise ValueError(f"destaque {index}: faltam {', '.join(missing)}")
    return data


# --- Relatório ---------------------------------------------------------------

def number(value):
    value = float(value or 0)
    for limit, suffix in ((1e9, " bi"), (1e6, " mi"), (1e3, " mil")):
        if abs(value) >= limit:
            return f"{value / limit:.1f}".replace(".", ",") + suffix
    return f"{value:.0f}"


def duration(seconds):
    minutes = int(round((seconds or 0) / 60))
    if minutes < 1:
        return f"{int(seconds or 0)} s"
    return f"{minutes} min" if minutes < 60 else f"{minutes // 60} h {minutes % 60:02d} min"


def percent(part, whole):
    return f"{100 * part / whole:.1f}".replace(".", ",") + "%" if whole else "–"


def money(value):
    return f"US$ {value:.2f}".replace(".", ",") if value is not None else "–"


def short_day(day):
    return f"{day[8:10]}/{day[5:7]}"


def ceiling(value):
    """Arredonda para cima até 1, 2 ou 5 vezes uma potência de dez, para o topo de um eixo."""
    if value <= 0:
        return 1
    scale = 10 ** math.floor(math.log10(value))
    return next(step * scale for step in (1, 2, 5, 10) if value <= step * scale)


def prose(text):
    """Escapa o texto da leitura e mostra trechos entre crases como código."""
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", escape(str(text)))


def table(headers, rows, bar=None, empty="Nada registrado no período."):
    """Monta uma tabela; `bar` é o índice da coluna numérica que recebe a barra de magnitude."""
    if not rows:
        return f'<p class="muted">{escape(empty)}</p>'
    peak = max((row[bar][0] for row in rows), default=0) if bar is not None else 0
    # Colunas de texto ficam à esquerda e quebram linha; só valores se alinham à direita.
    numeric = [index == bar or (index > 0 and all(
        not isinstance(row[index], str) or re.match(r"(\d|US\$|–)", row[index]) for row in rows))
        for index in range(len(headers))]
    # Fora da f-string: o Python 3.11 não aceita barra invertida dentro da expressão.
    align = [' class="num"' if is_numeric else "" for is_numeric in numeric]
    body = []
    for row in rows:
        cells = []
        for index, cell in enumerate(row):
            if index == bar:
                width = 100 * cell[0] / peak if peak else 0
                cells.append(f'<td class="num"><span class="bar" style="width:{width:.1f}%"></span>'
                             f'<span class="value">{escape(cell[1])}</span></td>')
            else:
                cells.append(f'<td{align[index]}>{escape(str(cell))}</td>')
        body.append("<tr>" + "".join(cells) + "</tr>")
    head = "".join(f'<th{align[i]}>{escape(h)}</th>' for i, h in enumerate(headers))
    return f'<div class="scroll"><table><thead><tr>{head}</tr></thead><tbody>{"".join(body)}</tbody></table></div>'


def bars(rows, empty="Nada registrado no período."):
    """Barras horizontais; cada linha é (nome, explicação, valor, texto do valor)."""
    peak = max((row[2] for row in rows), default=0)
    if not peak:
        return f'<p class="muted">{escape(empty)}</p>'
    lines = []
    for name, hint, value, text in rows:
        small = f"<small>{escape(hint)}</small>" if hint else ""
        lines.append(f'<div class="line" data-tip="{escape(name)}: {escape(text)}">'
                     f'<div class="name">{escape(name)}{small}</div>'
                     f'<div class="track"><i style="width:{max(100 * value / peak, 0.4):.1f}%"></i></div>'
                     f'<div class="amount">{escape(text)}</div></div>')
    return '<div class="card bars">' + "".join(lines) + "</div>"


def columns(days, key, show, series=None):
    """Colunas por dia. `series` lista (nome, classe) e empilha `day["models"]` nessa ordem."""
    top = max((day[key] for day in days), default=0)
    if not top:
        return '<p class="muted">Nada registrado no período.</p>'
    unit = 3600 if key == "active_seconds" and top >= 3600 else 60 if key == "active_seconds" else 1
    top = ceiling(top / unit) * unit
    every = math.ceil(len(days) / 10)
    marks = []
    for index, day in enumerate(days):
        label = short_day(day["day"])
        if series:
            known = {name: day["models"].get(name, 0) for name, _ in series if name != "Outros"}
            parts = [(name, style, known.get(name, day[key] - sum(known.values()))) for name, style in series]
            parts = [part for part in parts if part[2] > 0]
            tip = f"{label}: {show(day[key])}" + "".join(f" · {name} {show(value)}" for name, _, value in parts)
            inner = "".join(f'<i class="{style}" style="flex:{value} 0 0"></i>' for _, style, value in parts)
        else:
            tip, inner = f"{label}: {show(day[key])}", '<i class="s1" style="flex:1"></i>' if day[key] else ""
        tick = label if index % every == 0 else ""
        marks.append(f'<div class="col" data-tip="{escape(tip)}"><div class="area"><div class="stack" '
                     f'style="height:{100 * day[key] / top:.1f}%">{inner}</div></div>'
                     f'<span class="tick">{tick}</span></div>')
    axis = "".join(f"<span>{escape(show(value))}</span>" for value in (top, top / 2, 0))
    return (f'<div class="card chart"><div class="axis">{axis}</div>'
            f'<div class="cols">{"".join(marks)}</div></div>')


def every_day(days):
    """Preenche os dias sem conversa entre o primeiro e o último, para o eixo do tempo ser contínuo."""
    if not days:
        return []
    known = {day["day"]: day for day in days}
    first, last = (datetime.fromisoformat(days[i]["day"]).date() for i in (0, -1))
    return [known.get(day.isoformat(), {"day": day.isoformat(), "sessions": 0, "tokens": 0,
                                        "active_seconds": 0, "errors": 0, "models": {}})
            for day in (first + timedelta(days=offset) for offset in range((last - first).days + 1))]


STYLE = """
:root{color-scheme:light;--bg:#f9f9f9;--card:#fff;--ink:#191919;--muted:#666;--line:#e7e7e7;--base:#c2c2c2;
--bar:#cce3fd;--s1:#257de0;--s2:#f47230;--s3:#00b894;--s4:#f2a600;--s5:#ee7fac;--s6:#008a17;--s0:#9c9c9c}
@media (prefers-color-scheme:dark){:root{color-scheme:dark;--bg:#0b0b0b;--card:#191919;--ink:#efefef;
--muted:#9c9c9c;--line:#303030;--base:#474747;--bar:#0e3d7e;--s1:#338ced;--s2:#e76624;--s3:#00a888;--s4:#d28e05;
--s5:#e24d8b;--s6:#0aac23;--s0:#666}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);
font:15px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:1080px;margin:0 auto;padding:32px 16px 64px}
h1{font-size:26px;margin:0 0 4px}h2{font-size:19px;margin:44px 0 8px}h3{font-size:15px;margin:22px 0 8px}
p{margin:0 0 12px;max-width:74ch}.lead{font-size:17px;margin-top:18px}.muted{color:var(--muted)}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin-top:20px}
.tile,.card,.note{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 16px}
.tile b{display:block;font-size:22px}.tile span{color:var(--muted);font-size:13px}
.note{margin-bottom:12px}.note h3{margin:0 0 4px}.note p{margin:0 0 4px}.note small{color:var(--muted)}
.line{display:grid;grid-template-columns:minmax(150px,260px) 1fr minmax(120px,auto);gap:12px;align-items:center;padding:7px 0}
.name small{display:block;color:var(--muted);font-size:12.5px;line-height:1.35}
.track{height:18px}.track i{display:block;height:100%;background:var(--s1);border-radius:0 4px 4px 0}
.amount{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.chart{display:flex;gap:8px;padding-bottom:8px}.axis{display:flex;flex-direction:column;justify-content:space-between;
height:168px;font-size:12px;color:var(--muted);text-align:right;min-width:64px;font-variant-numeric:tabular-nums;transform:translateY(-8px)}
.cols{flex:1;display:flex;gap:2px;min-width:0}.col{flex:1;min-width:0;display:flex;flex-direction:column}
.area{height:160px;display:flex;align-items:flex-end;justify-content:center;border-bottom:1px solid var(--base);
background:linear-gradient(var(--line),var(--line)) top/100% 1px no-repeat,linear-gradient(var(--line),var(--line)) center/100% 1px no-repeat}
.stack{width:min(26px,72%);display:flex;flex-direction:column-reverse;gap:2px;border-radius:4px 4px 0 0;overflow:hidden;min-height:2px}
.col:hover .stack{filter:brightness(1.12)}.tick{height:18px;font-size:11.5px;color:var(--muted);text-align:center;white-space:nowrap}
.s1{background:var(--s1)}.s2{background:var(--s2)}.s3{background:var(--s3)}.s4{background:var(--s4)}
.s5{background:var(--s5)}.s6{background:var(--s6)}.s0{background:var(--s0)}
.legend{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:13px;color:var(--muted);margin:8px 0}
.legend i{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:6px}
details{margin-top:8px}summary{cursor:pointer;color:var(--muted);font-size:13px;margin-bottom:8px}
.scroll{overflow-x:auto;background:var(--card);border:1px solid var(--line);border-radius:10px}
table{border-collapse:collapse;width:100%;font-size:14px}th,td{text-align:left;padding:7px 12px;border-bottom:1px solid var(--line);vertical-align:top}
tr:last-child td{border-bottom:0}th{color:var(--muted);font-weight:600;white-space:nowrap}
.num{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap;position:relative}
.bar{position:absolute;right:8px;top:7px;height:20px;background:var(--bar);border-radius:4px;max-width:calc(100% - 16px)}
.value{position:relative}code{font-size:13px;overflow-wrap:break-word}td{overflow-wrap:break-word}td:first-child{min-width:220px}
#tip{position:fixed;z-index:9;pointer-events:none;background:var(--ink);color:var(--bg);font-size:12.5px;
padding:5px 9px;border-radius:6px;max-width:320px}
@media (max-width:560px){.line{grid-template-columns:1fr auto}.track{grid-column:1/-1;grid-row:2}}
"""

SCRIPT = """
const tip=document.getElementById('tip');
document.addEventListener('pointermove',event=>{
  const mark=event.target.closest('[data-tip]');
  tip.hidden=!mark;if(!mark)return;
  tip.textContent=mark.dataset.tip;
  tip.style.left=Math.min(event.clientX+14,innerWidth-tip.offsetWidth-8)+'px';
  tip.style.top=Math.max(event.clientY-tip.offsetHeight-10,8)+'px';
});
"""

TOKEN_NOTES = (
    ("cache_read", "Lidos do cache", "contexto que o modelo já tinha recebido e releu a preço reduzido"),
    ("cache_write", "Escritos no cache", "contexto novo, guardado para as próximas respostas"),
    ("output", "Saída", "o que o modelo escreveu, incluindo raciocínio e chamadas de ferramenta"),
    ("input", "Entrada sem cache", "contexto lido uma vez, sem reaproveitamento"),
)
MODEL_SLOTS = 6


def render(data, notes=None):
    totals, sessions = data["totals"], data["sessions"]
    tokens = totals["tokens"]
    processed, worked = sum(tokens.values()), totals["active_seconds"]
    activities = [(label, totals["activities"].get(key, 0)) for key, label in ACTIVITIES]
    top_activity = max(activities, key=lambda item: item[1])
    names = list(totals["models"])
    series = [(name, f"s{index}") for index, name in enumerate(names[:MODEL_SLOTS], 1)]
    if len(names) > MODEL_SLOTS:
        series.append(("Outros", "s0"))
    days = every_day(totals["days"])
    name = Path(data["project"]).name

    lead = [f"Em {data['days']} dias, o projeto teve {totals['sessions']} conversas com agentes e "
            f"{totals['prompts']} pedidos seus."]
    if worked:
        lead.append(f"Os agentes trabalharam por {duration(worked)}; {percent(top_activity[1], worked)} desse "
                    f"tempo foi em “{top_activity[0].lower()}”.")
    if names:
        lead.append(f"O modelo que mais processou tokens foi {names[0]}, com "
                    f"{percent(totals['models'][names[0]], processed)} do total.")
    if totals["cost_usd"] is not None:
        lead.append(f"O custo registrado foi de {money(totals['cost_usd'])}.")

    tiles = [
        (str(totals["sessions"]), "conversas"), (str(totals["prompts"]), "pedidos do usuário"),
        (duration(worked), "tempo de trabalho dos agentes"),
        (money(totals["cost_usd"]) if totals["cost_usd"] is not None else "desconhecido",
         f"custo registrado em {totals['cost_sessions']} conversas"),
        (number(processed), "tokens processados"), (number(tokens.get("output", 0)), "tokens de saída"),
        (f"{totals['tool_errors']} ({percent(totals['tool_errors'], totals['tool_calls'])})",
         f"erros em {number(totals['tool_calls'])} chamadas de ferramenta"),
        (str(totals["subagents"]), "subagentes iniciados"),
        (str(totals["compactions"]), "compactações de contexto"),
        (str(totals["interruptions"]), "interrupções pelo usuário"),
    ]
    parts = [f"<!doctype html><html lang=\"pt-BR\"><meta charset=\"utf-8\">"
             f"<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
             f"<title>Retrospectiva: {escape(name)}</title><style>{STYLE}</style><main>",
             f"<h1>Retrospectiva: {escape(name)}</h1>",
             f"<p class=\"muted\">De {short_day(data['since'][:10])} a {short_day(data['generated'][:10])}"
             f"/{escape(data['generated'][:4])}. Fontes: "
             + "; ".join(f"{escape(source)}: {info['included']} conversas do projeto entre "
                         f"{info['examined']} arquivos examinados" for source, info in data["sources"].items())
             + ".</p>",
             f"<p class=\"lead\">{escape(' '.join(lead))}</p>",
             '<div class="tiles">' + "".join(f"<div class=\"tile\"><b>{escape(v)}</b><span>{escape(l)}</span></div>"
                                             for v, l in tiles) + "</div>"]

    if notes:
        parts.append("<h2>O que chama atenção</h2>")
        if notes.get("summary"):
            parts.append(f"<p>{prose(notes['summary'])}</p>")
        for item in notes.get("highlights", []):
            parts.append(f"<div class=\"note\"><h3>{prose(item['title'])}</h3><p>{prose(item['text'])}</p>"
                         f"<small>Fonte: {prose(item['source'])}</small></div>")
        if notes.get("unknowns"):
            parts.append("<h3>O que os dados não mostram</h3><ul>"
                         + "".join(f"<li>{prose(item)}</li>" for item in notes["unknowns"]) + "</ul>")

    parts.append(
        "<h2>Onde o tempo foi</h2><p>Tempo de trabalho é o tempo em que um agente estava agindo num pedido. "
        "Cada intervalo entre duas ações foi atribuído à ação que terminou nele: uma resposta do modelo ou o "
        "resultado de uma ferramenta. O tempo em que o agente esperava por você não entra.</p>"
        + bars([(label, "", value, f"{duration(value)} · {percent(value, worked)}")
                for label, value in sorted(activities, key=lambda item: -item[1]) if value])
        + "<h3>Tempo de trabalho por dia</h3>" + columns(days, "active_seconds", duration))

    parts.append(
        f"<h2>Tokens</h2><p>Token é a unidade de texto que o modelo lê e escreve; uma palavra costuma ocupar "
        f"de um a três. No período, os modelos processaram {number(processed)} tokens, somando os quatro tipos "
        f"abaixo. Cada tipo tem um preço, por isso o total de tokens não equivale ao custo.</p>"
        + bars([(label, hint, tokens.get(key, 0), f"{number(tokens.get(key, 0))} · "
                 f"{percent(tokens.get(key, 0), processed)}") for key, label, hint in TOKEN_NOTES])
        + "<h3>Tokens processados por dia, por modelo</h3>"
        + ('<div class="legend">' + "".join(f'<span><i class="{style}"></i>{escape(model)}</span>'
                                            for model, style in series) + "</div>" if len(series) > 1 else "")
        + columns(days, "tokens", number, series)
        + "<details><summary>Ver os dias em tabela</summary>" + table(
            ["Dia", "Conversas iniciadas", "Tempo de trabalho", "Erros", "Tokens processados"],
            [[short_day(d["day"]), d["sessions"], duration(d["active_seconds"]), d["errors"],
              (d["tokens"], number(d["tokens"]))] for d in totals["days"]], bar=4) + "</details>")

    parts.append(
        "<h2>Modelos</h2><p>Tempo respondendo é o tempo de trabalho gasto em respostas do modelo na conversa "
        "principal. O tempo de um modelo usado só em subagentes aparece em “subagentes e delegações”.</p>"
        + table(["Modelo", "Conversas", "Tempo respondendo", "Tokens de saída", "Parcela", "Tokens processados"],
                [[m["name"], m["sessions"], duration(m["seconds"]) if m["seconds"] else "–",
                  number(m["tokens"]["output"]), percent(sum(m["tokens"].values()), processed),
                  (sum(m["tokens"].values()), number(sum(m["tokens"].values())))]
                 for m in totals["model_stats"]], bar=5))

    ranked = sorted(sessions, key=total_tokens, reverse=True)[:15]
    parts.append("<h2>Conversas</h2><p>As conversas que mais processaram tokens. Maior turno é o pedido que "
                 "manteve o agente trabalhando por mais tempo; maior contexto é o máximo de tokens que o modelo "
                 "leu de uma vez.</p>" + table(
        ["Conversa", "Agente", "Início", "Pedidos", "Subagentes", "Tempo de trabalho", "Maior turno", "Erros",
         "Custo", "Maior contexto", "Tokens processados"],
        [[s["title"] or s["id"][:8], s["provider"], short_day((s["start"] or "")[:10]), s["prompts"],
          s["subagents"], duration(s["active_seconds"]), duration(s["longest_turn_seconds"]),
          sum(s["errors"].values()), money(s["cost_usd"]),
          number(s["peak_context"]) if s["peak_context"] else "–",
          (total_tokens(s), number(total_tokens(s)))] for s in ranked], bar=10))
    parts.append("<h2>Ferramentas e erros</h2>" + table(
        ["Ferramenta", "Erros", "Taxa de erro", "Chamadas"],
        [[t["name"], t["errors"], percent(t["errors"], t["calls"]), (t["calls"], str(t["calls"]))]
         for t in totals["tools"][:20]], bar=3))
    parts.append("<h3>Erros que se repetem</h3><p class=\"muted\">Mensagens agrupadas quando só mudam caminhos, "
                 "números ou identificadores.</p>" + table(
        ["Padrão do erro", "Ferramenta", "Exemplo", "Conversas", "Ocorrências"],
        [[e["pattern"], e["tool"], clean(e["sample"], 160), e["sessions"], (e["count"], str(e["count"]))]
         for e in totals["errors"][:20]], bar=4))
    parts.append("<h2>Skills</h2><p class=\"muted\">Tokens, tempo e erros são da conversa inteira em que a "
                 "skill apareceu, não só do trecho em que ela atuou.</p>" + table(
        ["Skill", "Conversas", "Usos", "Tempo de trabalho", "Erros", "Tokens das conversas"],
        [[s["name"], s["sessions"], s["mentions"], duration(s["active_seconds"]), s["errors"],
          (s["tokens"], number(s["tokens"]))] for s in totals["skills"]], bar=5))
    parts.append(f"<h2>Repetições</h2><p class=\"muted\">Arquivos lidos e comandos executados {REPEAT_THRESHOLD} "
                 "vezes ou mais na mesma conversa. Os comandos estão reduzidos ao programa e ao subcomando.</p>"
                 + "<h3>Arquivos relidos</h3>" + table(
        ["Arquivo", "Conversas", "Máximo numa conversa", "Leituras"],
        [[r["file"], r["sessions"], r["max"], (r["count"], str(r["count"]))] for r in totals["rereads"][:15]], bar=3)
                 + "<h3>Comandos repetidos</h3>" + table(
        ["Comando", "Conversas", "Máximo numa conversa", "Execuções"],
        [[c["command"], c["sessions"], c["max"], (c["count"], str(c["count"]))]
         for c in totals["commands"][:15]], bar=3))
    parts.append(f"""<h2>Limites dos dados</h2><ul>
<li>Os números vêm dos registros locais dos agentes nesta máquina. Conversas em outra máquina, apagadas ou
de agentes sem leitor não aparecem.</li>
<li>O tempo de trabalho soma os intervalos que terminam numa resposta do modelo ou no resultado de uma
ferramenta. O tempo de uma ferramenta inclui a espera por uma permissão sua. Intervalos acima de 30 minutos
ficam de fora, o que pode omitir uma ferramenta ou um subagente muito longo. No Codex, só o resultado de uma
ferramenta é separado; o restante do turno conta como tempo do modelo.</li>
<li>Tokens processados incluem os subagentes. Não equivalem a custo: a leitura de cache costuma ser a maior
parcela e a mais barata.</li>
<li>O custo é a estimativa que o Claude Code grava na conversa. O Codex não registra custo, então o total
cobre só parte das conversas e não representa a fatura nem a cota da assinatura. Não há custo por modelo.</li>
<li>Uma conversa conta no dia em que começou; tempo e tokens contam no dia em que aconteceram.</li>
<li>No Codex, só falhas de execução marcadas pelo cliente contam como erro; comandos que terminam com
código diferente de zero podem ficar de fora.</li>
<li>Uma skill presente numa conversa cara não demonstra que ela causou o gasto.</li>
</ul></main><div id="tip" hidden></div><script>{SCRIPT}</script></html>""")
    return "".join(parts)


def main(arguments=None):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    gather = commands.add_parser("collect", help="mede as conversas do projeto e grava os dados em JSON")
    gather.add_argument("--project", type=Path, default=Path.cwd())
    gather.add_argument("--days", type=int, default=30)
    gather.add_argument("--data", type=Path, required=True)
    gather.add_argument("--claude-home", type=Path, default=Path.home() / ".claude")
    gather.add_argument("--codex-home", type=Path, default=Path.home() / ".codex")
    gather.add_argument("--worktree", action="append", default=[],
                        help="outra raiz do mesmo projeto, como um worktree já removido do Git")
    page = commands.add_parser("render", help="gera o relatório HTML a partir dos dados e da leitura")
    page.add_argument("--data", type=Path, required=True)
    page.add_argument("--notes", type=Path, help="leitura dos dados escrita pelo agente")
    page.add_argument("--out", type=Path, required=True)
    options = parser.parse_args(arguments)
    try:
        if options.command == "collect":
            data = collect(options.project, options.days, options.claude_home, options.codex_home,
                           options.worktree)
            options.data.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
            totals = data["totals"]
            print(f"OK: {totals['sessions']} conversas, {totals['prompts']} pedidos, "
                  f"{number(sum(totals['tokens'].values()))} tokens processados, "
                  f"{totals['tool_errors']} erros de ferramenta; dados em {options.data}")
        else:
            data = json.loads(options.data.read_text(encoding="utf-8"))
            notes = load_notes(options.notes) if options.notes else None
            options.out.write_text(render(data, notes), encoding="utf-8")
            print(f"OK: relatório em {options.out}")
    except (OSError, ValueError, KeyError) as error:
        print(f"FALHA: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
