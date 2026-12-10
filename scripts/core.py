"""Portable package, adapter, and routing operations (Python 3.11+)."""
import json
import os
import re
import shutil
import tempfile
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOSTS = ("claude-code", "cursor", "codex", "antigravity", "gemini")
NAME = "frontend-master"


def data(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8-sig"))


def registry():
    return data("references/integrations.json")


def route(needs, indexed=False, design=False, missing=()):
    result = []
    for item in registry():
        key = item["id"]
        if item["need"] not in needs or key in missing:
            continue
        if (key == "codegraph" and not indexed) or (key == "awesome-design-md" and design):
            continue
        result.append(key)
    return result


def host(name):
    if name not in HOSTS:
        raise ValueError("Choose a supported host: " + ", ".join(HOSTS))
    return data(f"adapters/{name}.json")


def locations(name, project, scope):
    adapter = host(name)
    base = Path.home() if scope == "user" else project
    skill_directory = adapter["skills"]
    if scope == "user":
        skill_directory = adapter.get("user_skills", skill_directory)
    skills = base / skill_directory
    config = base / adapter[f"{scope}_config"]
    if name == "codex" and scope == "user" and os.environ.get("CODEX_HOME"):
        config = Path(os.environ["CODEX_HOME"]) / "config.toml"
    if name == "claude-code" and scope == "user" and os.environ.get("CLAUDE_CONFIG_DIR"):
        directory = Path(os.environ["CLAUDE_CONFIG_DIR"])
        skills, config = directory / "skills", directory / ".claude.json"
    return skills, config


def recipes(name, selection):
    catalog = data("templates/mcp.json")
    result = {}
    for key in selection:
        recipe = catalog[key]
        result[key] = dict(command=recipe["command"],
                           args=[s.format(context=host(name)["context"]) for s in recipe["args"]])
    return result


def fragment(name, entries):
    table = host(name)["table"]
    if name == "codex":
        return "".join(f"[{table}.{key}]\ncommand = {json.dumps(v['command'])}\n"
                       f"args = {json.dumps(v['args'])}\n\n" for key, v in entries.items())
    return json.dumps({table: entries}, indent=2) + "\n"


def settings(path, name):
    if not path.exists():
        return {}
    raw = path.read_text(encoding="utf-8-sig")
    obj = tomllib.loads(raw) if name == "codex" else json.loads(raw)
    if not isinstance(obj, dict):
        raise ValueError(f"Expected a settings object in {path}")
    entries = obj.get(host(name)["table"], {})
    if not isinstance(entries, dict):
        raise ValueError(f"Expected a server table in {path}")
    return entries


def skill_name(path):
    content = (path / "SKILL.md").read_text(encoding="utf-8-sig")
    parts = re.split(r"^---[ \t]*$", content, maxsplit=2, flags=re.M)
    if len(parts) != 3 or parts[0].strip():
        raise ValueError(f"Missing skill frontmatter in {path}")
    match = re.search(r"^name:[ \t]*['\"]?([a-z0-9]+(?:-[a-z0-9]+)*)['\"]?[ \t]*$", parts[1], re.M)
    if not match or not re.search(r"^description:[ \t]*\S", parts[1], re.M):
        raise ValueError(f"Invalid skill name or missing description in {path}")
    return match[1]


def package_files():
    files = data("manifest.json")
    if not isinstance(files, list) or len(set(files)) != len(files):
        raise ValueError("Invalid release manifest")
    for name in files:
        path = ROOT / name
        if Path(name).is_absolute() or ".." in Path(name).parts or not path.is_file():
            raise ValueError(f"Invalid manifest entry: {name}")
        if not path.resolve().is_relative_to(ROOT):
            raise ValueError(f"File outside package: {name}")
    return files


def reviewed_files(source):
    files = []
    for item in source.rglob("*"):
        relative = item.relative_to(source)
        if set(relative.parts) & {".git", "__pycache__", "node_modules"}:
            continue
        if item.is_symlink() or not item.resolve().is_relative_to(source):
            raise ValueError(f"Use a reviewed self-contained skill directory: {relative}")
        if item.is_file():
            files.append(relative)
    return files


def install_tree(source, files, target, apply):
    """Publish a complete staged tree. Refuse any differing destination."""
    if target.is_symlink():
        raise ValueError(f"Review existing linked destination: {target}")
    if target.exists():
        if not target.is_dir():
            raise ValueError(f"Destination is not a directory: {target}")
        for name in files:
            dest = target / name
            if not dest.resolve().is_relative_to(target.resolve()) or not dest.is_file():
                break
            if dest.read_bytes() != (source / name).read_bytes():
                break
        else:
            return f"Already installed: {target}"
        raise ValueError(f"Existing skill differs at {target}. Back it up and move it aside before updating.")
    if not apply:
        return f"Would install: {target}"
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent, prefix=".frontend-master-") as temp:
        stage = Path(temp) / "payload"
        for name in files:
            dest = stage / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source / name, dest)
        if target.exists() or target.is_symlink():
            raise ValueError(f"Destination appeared during install. Rerun: {target}")
        stage.rename(target)
    return f"Installed: {target}"


def new_file(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    # Publish a complete file exclusively, preserving any competing writer.
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as handle:
        temp = Path(handle.name)
        try:
            handle.write(content)
        except BaseException:
            handle.close()
            temp.unlink(missing_ok=True)
            raise
    try:
        if os.name == "nt":
            temp.rename(path)  # Windows rename fails if the destination exists.
        else:
            os.link(temp, path)
    finally:
        temp.unlink(missing_ok=True)
