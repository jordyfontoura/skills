"""Valida a política local e consulta opções por responsabilidade, sem executar modelos."""

from pathlib import Path
import re
import tomllib
from markdown_policy import parse_markdown


TARGET_FIELDS = {"provider", "model", "effort"}
COMPLEXITIES = {"simple", "default", "hard"}
FIXED_ROLES = {"representative", "evaluator", "council"}


def identifier(value, location):
    if not isinstance(value, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", value):
        raise ValueError(f"{location}: nome inválido")


def candidates(options, location):
    if not isinstance(options, list) or not options:
        raise ValueError(f"{location}: deve conter uma lista não vazia")
    seen = set()
    for index, option in enumerate(options):
        item = target(option, f"{location}[{index}]", concrete=index > 0)
        identity = tuple(item[k] for k in sorted(TARGET_FIELDS))
        if identity in seen:
            raise ValueError(f"{location}: alternativa repetida")
        seen.add(identity)


def fields(value, allowed, required, location):
    if not isinstance(value, dict):
        raise ValueError(f"{location}: deve ser uma tabela")
    if set(value) - allowed:
        raise ValueError(f"{location}: campos desconhecidos: {', '.join(sorted(set(value) - allowed))}")
    if required - set(value):
        raise ValueError(f"{location}: campos ausentes: {', '.join(sorted(required - set(value)))}")


def target(value, location, concrete=False):
    fields(value, TARGET_FIELDS, TARGET_FIELDS, location)
    for key in TARGET_FIELDS:
        item = value[key]
        if not isinstance(item, str) or not item.strip() or item != item.strip():
            raise ValueError(f"{location}.{key}: deve ser texto não vazio, sem espaços nas extremidades")
    provider_inherited = value["provider"] == "inherit"
    model_inherited = value["model"] == "inherit"
    if provider_inherited != model_inherited:
        raise ValueError(f"{location}: provider e model devem ser herdados ou definidos juntos")
    if concrete and model_inherited:
        raise ValueError(f"{location}: uma alternativa deve identificar provider e model concretos")
    return dict(value)


def validate_policy(policy, required_roles=()):
    if not isinstance(policy, dict) or type(policy.get("version")) is not int or policy["version"] not in (1, 2):
        raise ValueError("política.version: versão não suportada")
    if policy["version"] == 2:
        return validate_profiles(policy, required_roles)
    fields(policy, {"version", "defaults", "roles"}, {"version", "defaults", "roles"}, "política")
    if type(policy["version"]) is not int or policy["version"] != 1:
        raise ValueError("política.version: versão não suportada")
    defaults = target(policy["defaults"], "defaults")
    roles = policy["roles"]
    if not isinstance(roles, dict) or not roles:
        raise ValueError("roles: deve conter ao menos uma responsabilidade")
    missing = set(required_roles) - set(roles)
    if missing:
        raise ValueError(f"Responsabilidades sem configuração: {', '.join(sorted(missing))}")
    for name, role in roles.items():
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
            raise ValueError(f"roles.{name}: nome inválido")
        location = f"roles.{name}"
        fields(role, TARGET_FIELDS | {"when", "fallbacks"}, {"when", "fallbacks"}, location)
        if not isinstance(role["when"], str) or not role["when"].strip():
            raise ValueError(f"{location}.when: explique quando usar esta responsabilidade")
        primary = target({**defaults, **{k: v for k, v in role.items() if k in TARGET_FIELDS}}, location)
        if not isinstance(role["fallbacks"], list):
            raise ValueError(f"{location}.fallbacks: deve ser uma lista ordenada")
        seen = {tuple(primary[k] for k in sorted(TARGET_FIELDS))}
        for index, fallback in enumerate(role["fallbacks"]):
            option = target(fallback, f"{location}.fallbacks[{index}]", concrete=True)
            identity = tuple(option[k] for k in sorted(TARGET_FIELDS))
            if identity in seen:
                raise ValueError(f"{location}.fallbacks: alternativa repetida")
            seen.add(identity)
    return policy


def ladders(value):
    if not isinstance(value, dict) or not value:
        raise ValueError("ladders: deve conter ao menos uma escada")
    for name, ladder in value.items():
        location = f"ladders.{name}"
        identifier(name, location)
        fields(ladder, {"when", "max_cycles", "stages"}, {"when", "stages"}, location)
        if not isinstance(ladder["when"], str) or not ladder["when"].strip():
            raise ValueError(f"{location}.when: explique quando usar esta escada")
        if "max_cycles" in ladder:
            cycles = ladder["max_cycles"]
            if type(cycles) is not int or cycles < 1:
                raise ValueError(f"{location}.max_cycles: deve ser um inteiro positivo")
        stages = ladder["stages"]
        if not isinstance(stages, list) or not stages:
            raise ValueError(f"{location}.stages: deve conter uma lista não vazia")
        seen = set()
        numbered = [isinstance(stage, dict) and "stage" in stage for stage in stages]
        if any(numbered) and not all(numbered):
            raise ValueError(f"{location}.stages: informe stage em todos os avaliadores ou em nenhum")
        last = 0
        for index, stage in enumerate(stages):
            at = f"{location}.stages[{index}]"
            fields(stage, TARGET_FIELDS | {"stage", "family"}, TARGET_FIELDS, at)
            item = target({k: stage[k] for k in TARGET_FIELDS}, at, concrete=True)
            if "family" in stage:
                identifier(stage["family"], f"{at}.family")
            if "stage" in stage:
                # Avaliadores seguidos com o mesmo número formam a banca de um degrau.
                number = stage["stage"]
                if type(number) is not int or number not in (last, last + 1) or number < 1:
                    raise ValueError(f"{at}.stage: os degraus começam em 1 e são consecutivos")
                last = number
            identity = tuple(item[k] for k in sorted(TARGET_FIELDS))
            if identity in seen:
                raise ValueError(f"{location}.stages: etapa repetida")
            seen.add(identity)


def validate_profiles(policy, required_roles):
    fields(policy, {"version", "profiles", "roles", "ladders"}, {"version", "profiles", "roles"}, "política")
    if "ladders" in policy:
        ladders(policy["ladders"])
    profiles = policy["profiles"]
    if not isinstance(profiles, dict) or not profiles:
        raise ValueError("profiles: deve conter ao menos um perfil")
    for name, profile in profiles.items():
        location = f"profiles.{name}"
        identifier(name, location)
        fields(profile, {"candidates"}, {"candidates"}, location)
        candidates(profile["candidates"], f"{location}.candidates")

    def reference(value, location):
        identifier(value, location)
        if value not in profiles:
            raise ValueError(f"{location}: perfil sem configuração: {value}")

    roles = policy["roles"]
    if not isinstance(roles, dict) or not roles:
        raise ValueError("roles: deve conter ao menos uma responsabilidade")
    missing = set(required_roles) - set(roles)
    if missing:
        raise ValueError(f"Responsabilidades sem configuração: {', '.join(sorted(missing))}")
    for name, role in roles.items():
        location = f"roles.{name}"
        identifier(name, location)
        fields(role, {"when", "profile", "complexity"}, {"when", "profile"}, location)
        if not isinstance(role["when"], str) or not role["when"].strip():
            raise ValueError(f"{location}.when: explique quando usar esta responsabilidade")
        reference(role["profile"], f"{location}.profile")
        if "complexity" in role:
            if name in FIXED_ROLES:
                raise ValueError(f"{location}: papel não aceita mapa de complexidade")
            fields(role["complexity"], {"simple", "hard"}, set(), f"{location}.complexity")
            for level, profile in role["complexity"].items():
                reference(profile, f"{location}.complexity.{level}")
    return policy


def load_policy(path, required_roles=()):
    path = Path(path)
    text = path.read_text(encoding="utf-8")
    policy = parse_markdown(text) if path.suffix == ".md" else tomllib.loads(text)
    return validate_policy(policy, required_roles)


def resolve_policy(policy, role, complexity="default"):
    validate_policy(policy)
    if not isinstance(complexity, str) or complexity not in COMPLEXITIES:
        raise ValueError("complexity: nível desconhecido; use simple, default ou hard")
    if role not in policy["roles"]:
        raise ValueError(f"Responsabilidade sem configuração: {role}")
    settings = policy["roles"][role]
    if policy["version"] == 2:
        overrides = settings.get("complexity", {})
        profile = overrides.get(complexity, settings["profile"])
        return {
            "role": role,
            "when": settings["when"],
            "profile": profile,
            "complexity": complexity,
            "complexity_applied": complexity in overrides and profile != settings["profile"],
            "candidates": [dict(item) for item in policy["profiles"][profile]["candidates"]],
        }
    primary = {**policy["defaults"], **{k: v for k, v in settings.items() if k in TARGET_FIELDS}}
    return {
        "role": role,
        "when": settings["when"],
        "candidates": [primary, *(dict(item) for item in settings["fallbacks"])],
    }


def resolve_ladder(policy, name):
    """Retorna os degraus em ordem, cada um com sua banca; o limite ausente fica None."""
    validate_policy(policy)
    ladder = policy.get("ladders", {}).get(name)
    if ladder is None:
        raise ValueError(f"Escada sem configuração: {name}")
    stages = []
    for index, stage in enumerate(ladder["stages"], 1):
        # Uma escada antiga, sem `stage`, tem um avaliador por degrau.
        if stage.get("stage", index) > len(stages):
            stages.append([])
        stages[-1].append({k: v for k, v in stage.items() if k != "stage"})
    return {
        "ladder": name,
        "when": ladder["when"],
        "max_cycles": ladder.get("max_cycles"),
        "stages": stages,
    }


def families(panel):
    """Famílias declaradas na banca de um degrau; avaliador sem família não conta."""
    return {evaluator["family"] for evaluator in panel if "family" in evaluator}
