"""Plan selected integrations, preserving host-managed capabilities."""
import hashlib
import json
import re
import shutil
import tempfile
from pathlib import Path
from urllib.request import urlopen

from core import fragment, install_tree, locations, new_file, recipes, registry, reviewed_files, settings, skill_name

PREFERENCES = ".frontend-master.json"
PLAYWRIGHT_VERSION = "0.0.86"
VERCEL_REVISION = "5a37a6329fbad3666c3207392a6a7c0110e92efb"
VERCEL_FILES = {
    "SKILL.md": "360b1240acfffa95e76373db9f837a1f28aba8f6d4c361e3d588be0eaefaa070",
    "references/command.md": "d246b026f4f29b5823a9cc857f9edf3d2507002e055e32040cadeaf3b38e0234",
}


def disabled_integrations(project):
    path = project / PREFERENCES
    if not path.exists():
        return []
    config = json.loads(path.read_text(encoding="utf-8-sig"))
    disabled = config.get("disabled_integrations") if isinstance(config, dict) else None
    supported = {item["id"] for item in registry()}
    if not isinstance(disabled, list) or any(not isinstance(x, str) or x not in supported for x in disabled):
        raise ValueError(f"Expected a disabled_integrations list containing registry IDs in {path}")
    return disabled


def known_server(key, name, entry):
    if key == name or (key == "playwright" and name == "playwright-mcp"):
        return True
    if not isinstance(entry, dict):
        return False
    args = entry.get("args")
    argv = [entry.get("command", ""), *(args if isinstance(args, list) else [])]
    pattern = {
        "playwright": r"(?:@playwright/mcp(?:@[^/]+)?|playwright-mcp)",
        "serena": r"(?:serena(?:-agent)?|(?:git\+)?https://github\.com/oraios/serena(?:\.git)?(?:@.+)?)",
        "codegraph": r"(?:@colbymchenry/codegraph(?:@[^/]+)?|codegraph)",
    }[key]
    for arg in argv:
        if isinstance(arg, str) and re.fullmatch(pattern, arg, flags=re.I):
            return True
    command = argv[0]
    if isinstance(command, str):
        binary = re.split(r"[/\\]", command)[-1]
        return bool(re.fullmatch(pattern, re.sub(r"\.(?:exe|cmd|bat)$", "", binary, flags=re.I), flags=re.I))
    return False


def install_vercel(target):
    prefix = f"https://raw.githubusercontent.com/vercel-labs/agent-skills/{VERCEL_REVISION}/skills/web-design-guidelines/"
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        for relative, expected in VERCEL_FILES.items():
            with urlopen(prefix + relative, timeout=20) as response:
                content = response.read(1024 * 1024 + 1)
            if hashlib.sha256(content).hexdigest() != expected:
                raise ValueError(f"Vercel {relative} checksum mismatch")
            path = root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
        if skill_name(root) != "web-design-guidelines":
            raise ValueError("Unexpected Vercel skill metadata")
        print(install_tree(root, VERCEL_FILES, target, True))


def setup(args, status, install_core):
    selected = set(args.select)
    if args.mode == "recommended":
        selected.update(("playwright", "vercel"))
    skip = set(args.already_available)
    existing_disabled = set(disabled_integrations(args.project))
    disabled = existing_disabled | set(args.disable)
    target, path = locations(args.agent, args.project, args.scope)
    pending, copies = {}, []
    errors = False
    server_ids = {item["id"] for item in registry() if item["type"] == "mcp"}
    selected_servers = (server_ids & selected) - skip - disabled
    discovered = {}
    invalid = False
    if selected_servers:
        for scope in ("user", "project"):
            _, config = locations(args.agent, args.project, scope)
            try:
                entries = settings(config, args.agent)
            except (OSError, ValueError):
                invalid = True
                print(f"Needs verification: could not read {config}. Inspect MCP settings in the host.")
                continue
            discovered.update(entries)
    reviewed = {}
    for source in args.with_skill:
        source = source.resolve(strict=True)
        name = skill_name(source)
        if name in reviewed:
            raise ValueError(f"Supply one reviewed source for {name}")
        reviewed[name] = source
    for item in registry():
        key, kind, capability = item["id"], item["type"], item["capability"]
        if key in disabled:
            print(f"Disabled for this project: {key}")
        elif key not in selected:
            continue
        elif key in skip:
            print(f"Reuse host capability: {key}")
        elif kind == "reference":
            print(f"Available reference: {item['source']}")
        elif kind == "skill":
            state, detail = status[key]
            if state == "READY":
                print(f"Reuse installed skill: {key}. {detail}")
            elif state == "MISCONFIGURED":
                print(f"Needs verification: {key}. {detail}")
                errors = True
            elif capability in reviewed:
                source = reviewed[capability]
                files = reviewed_files(source)
                print(install_tree(source, files, target / capability, False))
                copies.append((source, files, target / capability))
            elif key == "vercel":
                print(f"Install web-design-guidelines from Vercel revision {VERCEL_REVISION}")
                copies.append((None, None, target / capability))
            else:
                print(f"Provide --with-skill PATH for {capability}. {item['install']}")
                errors = True
        elif invalid:
            errors = True
        else:
            aliases = [alias for alias, entry in discovered.items() if known_server(key, alias, entry)]
            if aliases:
                print(f"Needs verification: reuse existing {key} entry ({', '.join(aliases)}). Inspect active host tools.")
                continue
            recipe = recipes(args.agent, [key])[key]
            if not shutil.which(recipe["command"]):
                if key == "playwright" and shutil.which("npx") and shutil.which("node"):
                    recipe = {"command": "npx", "args": ["-y", f"@playwright/mcp@{PLAYWRIGHT_VERSION}", "--headless", "--isolated"]}
                else:
                    print(f"Missing launcher for {key}. {item['install']}")
                    errors = True
                    continue
            pending[key] = recipe
    prefs = args.project / PREFERENCES
    new_disabled = existing_disabled != disabled
    if new_disabled:
        print(f"Project preferences: {prefs}")
        if prefs.exists():
            print(f"Merge these IDs into disabled_integrations: {', '.join(sorted(disabled))}")
            errors = True
    publish_settings = False
    if pending:
        print(f"MCP settings: {path}")
        print(fragment(args.agent, pending), end="")
        publish_settings = not path.exists()
        if not publish_settings:
            print("Merge the missing entries into the existing server map using your host editor.")
            errors = True
    install_core()
    if args.apply:
        for source, files, dest in copies:
            if source is None:
                install_vercel(dest)
            else:
                print(install_tree(source, files, dest, True))
        if publish_settings:
            new_file(path, fragment(args.agent, pending).encode())
            print(f"Created {path}. Reload the host and verify tool connectivity.")
        if new_disabled and not prefs.exists():
            new_file(prefs, (json.dumps({"disabled_integrations": sorted(disabled)}, indent=2) + "\n").encode())
    return 2 if args.apply and errors else 0
