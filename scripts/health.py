"""Host inventory. Settings, MCP discovery and browser execution are separate evidence."""
import asyncio
import os
import platform
import shutil
import sys
from pathlib import Path

from core import HOSTS, NAME, host, locations, recipes, registry, settings, skill_name
from probe import discover


def skill_health(name, roots):
    for root in dict.fromkeys(roots):
        folder = root / name
        if folder.exists():
            try:
                if skill_name(folder) == name:
                    return "READY", f"Skill metadata readable at {folder}"
            except (OSError, ValueError):
                pass
            return "MISCONFIGURED", f"Check SKILL.md metadata at {folder}"
    return "MISSING", "Install into a host-discovered skill directory or inspect its plugin catalog."


def server_health(key, config, recipe, required_tool, project, probe):
    if not isinstance(config, dict):
        return "MISCONFIGURED", "Expected an MCP server object."
    if config.get("enabled") is False or config.get("disabled") is True:
        return "OPTIONAL", "Disabled in settings."
    if key == "codegraph" and not (project / ".codegraph").is_dir():
        return "OPTIONAL", "No project index; skip CodeGraph for this project."
    command = config.get("command")
    if not isinstance(command, str) or not command:
        if any(field in config for field in ("url", "serverUrl", "httpUrl")):
            return "UNSUPPORTED", "Use the host to check this remote transport."
        return "MISCONFIGURED", "A stdio command or remote URL is required."
    executable = shutil.which(command)
    if not executable:
        return "MISSING", "Configured launcher unavailable on PATH; inspect host environment."
    args = config.get("args", [])
    if not isinstance(args, list) or not all(isinstance(arg, str) for arg in args):
        return "MISCONFIGURED", "The args field must be a list of strings."
    if not probe:
        return "OPTIONAL", "Configured; run doctor --probe or inspect active tools in the host."
    if (command != recipe["command"] or args != recipe["args"]
            or set(config) - {"command", "args", "type", "enabled", "disabled"}
            or config.get("type", "stdio") != "stdio"):
        return "UNSUPPORTED", "Custom launcher, options or transport; verify inside the configured host."
    try:
        names = asyncio.run(discover([executable, *args], project))
    except TimeoutError:
        return "MISCONFIGURED", "Timed out during stdio discovery; inspect server startup and host logs."
    except (OSError, ValueError, RuntimeError) as error:
        return "MISCONFIGURED", f"stdio discovery failed ({type(error).__name__}); inspect host logs."
    if required_tool not in names:
        return "MISCONFIGURED", f"Connected, but {required_tool} is absent; inspect server version/context."
    return "READY", f"Local stdio probe listed {required_tool} ({len(names)} tools)."


def inventory(name, project, probe=False):
    project_skills, project_config = locations(name, project, "project")
    user_skills, user_config = locations(name, project, "user")
    roots = [project_skills, user_skills]
    if name in ("cursor", "gemini"):
        roots = [project_skills, project / ".agents/skills", user_skills, Path.home() / ".agents/skills"]
    if name == "codex":
        roots.extend([Path(os.getenv("CODEX_HOME", Path.home() / ".codex")) / "skills"])
    lines = {}
    lines["runtime"] = ("READY", f"{platform.system()} {platform.machine()}, Python {platform.python_version()}")
    for binary in ("node", "npm", "npx", "pnpm", "yarn", "bun", "uv", "uvx", "git"):
        path = shutil.which(binary)
        lines[binary] = ("READY", path) if path else ("OPTIONAL", "Absent from PATH")
    for other in HOSTS:
        binary = shutil.which(host(other)["cli"])
        lines[f"host/{other}"] = ("READY", binary) if binary else ("OPTIONAL", "CLI absent from PATH; desktop discovery may differ")
    lines[NAME] = skill_health(NAME, roots)
    effective = {}
    config_errors = []
    for path in dict.fromkeys([user_config, project_config]):
        try:
            effective.update(settings(path, name))
        except (OSError, ValueError):
            config_errors.append(str(path))
    for item in registry():
        key = item["id"]
        if item["type"] == "skill":
            lines[key] = skill_health(item["capability"], roots)
        elif item["type"] == "reference":
            lines[key] = ("OPTIONAL", "Reference collection; check project DESIGN.md and use the official source as needed.")
        elif config_errors:
            lines[key] = ("MISCONFIGURED", "Cannot read settings; check syntax and permissions: " + ", ".join(config_errors))
        elif key not in effective:
            lines[key] = ("MISSING", f"No {key} entry in inspected settings; check host plugins, aliases or generate a fragment.")
        else:
            lines[key] = server_health(key, effective[key], recipes(name, [key])[key], item["capability"], project, probe)
    return lines
