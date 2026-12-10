"""Install and inspect frontend-master. Run with --help for commands."""
import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

if sys.version_info < (3, 11):
    raise SystemExit("frontend-master utilities require Python 3.11 or later.")

from core import (HOSTS, NAME, ROOT, data, fragment, install_tree, locations, new_file,
                  package_files, recipes, registry, reviewed_files, route, settings, skill_name)
from health import inventory
from setup_profile import disabled_integrations, setup


def args_parser():
    p = argparse.ArgumentParser(description=__doc__)
    subs = p.add_subparsers(dest="operation", required=True)
    for name in ("setup", "install", "doctor", "config", "route", "context", "provision", "validate", "package"):
        cmd = subs.add_parser(name)
        if name in ("setup", "install", "doctor", "config", "context", "route"):
            cmd.add_argument("--project", type=Path, default=Path.cwd())
        if name in ("setup", "install", "doctor", "config"):
            cmd.add_argument("--agent", required=True, choices=HOSTS)
        if name in ("setup", "install", "config"):
            cmd.add_argument("--scope", choices=["project", "user"], default="project")
        if name in ("setup", "install", "config", "context", "provision"):
            cmd.add_argument("--apply", action="store_true", help="Apply the displayed operation (default: dry run)")
        if name in ("setup", "install"):
            cmd.add_argument("--with-skill", type=Path, action="append", default=[],
                             help="Also copy this reviewed, self-contained local companion skill")
        if name == "setup":
            integrations = [i["id"] for i in registry()]
            cmd.add_argument("--mode", choices=["recommended", "custom"], default="recommended")
            cmd.add_argument("--select", action="append", choices=integrations, default=[])
            cmd.add_argument("--already-available", action="append", choices=integrations, default=[],
                             help="Reuse this capability after checking it in the active host")
            cmd.add_argument("--disable", action="append", choices=integrations, default=[],
                             help="Record a project routing opt-out")
        if name == "doctor":
            cmd.add_argument("--probe", action="store_true", help="Launch matching local stdio recipes in the trusted project")
            cmd.add_argument("--require", action="append", choices=[NAME] + [i["id"] for i in registry()], default=[])
        if name == "config":
            cmd.add_argument("servers", nargs="+", choices=data("templates/mcp.json"))
        if name == "route":
            cmd.add_argument("needs", nargs="+", choices=["layout"] + [i["need"] for i in registry()])
            cmd.add_argument("--existing-design", action="store_true")
            cmd.add_argument("--missing", action="append", default=[], choices=[i["id"] for i in registry()])
        if name == "package":
            cmd.add_argument("output", type=Path)
        if name == "provision":
            cmd.add_argument("server", choices=data("templates/mcp.json"))
            cmd.add_argument("--version", required=True, help="An exact reviewed release (e.g. 1.2.3)")
    return p


def install(args):
    skills, config = locations(args.agent, args.project, args.scope)
    tasks = [(ROOT, package_files(), skills / NAME)]
    allowed = {i["capability"] for i in registry() if i["type"] == "skill"}
    for source in args.with_skill:
        source = source.resolve()
        name = skill_name(source)
        if name not in allowed:
            raise ValueError(f"{name} is outside the companion registry")
        tasks.append((source, reviewed_files(source), skills / name))
    if len({target for _, _, target in tasks}) != len(tasks):
        raise ValueError("Specify each companion once.")
    status = inventory(args.agent, args.project)
    for key, (state, detail) in status.items():
        print(f"{state:13} {key}: {detail}")
    print("Settings:", config)
    for source, files, target in tasks:
        print(install_tree(source, files, target, False))
    if args.apply:
        for source, files, target in tasks:
            print(install_tree(source, files, target, True))
            if skill_name(target) != target.name:
                raise ValueError(f"Post-install metadata mismatch: {target}")


def configure(args):
    _, path = locations(args.agent, args.project, args.scope)
    current = settings(path, args.agent)
    requested = recipes(args.agent, args.servers)
    pending = {key: value for key, value in requested.items() if key not in current}
    for key in requested.keys() & current.keys():
        print(f"Preserved existing {key} entry in {path}", file=sys.stderr)
    if not pending:
        return 0
    content = fragment(args.agent, pending)
    if args.apply and not path.exists():
        new_file(path, content.encode())
        print(f"Created {path}", file=sys.stderr)
        return 0
    print(content, end="")
    if path.exists():
        print(f"Merge these missing entries into the existing {path} using your host editor.", file=sys.stderr)
        return 2 if args.apply else 0
    print(f"Dry run for {path}; use --apply to create it.", file=sys.stderr)
    return 0


def provision(args):
    if not re.fullmatch(r"\d+\.\d+\.\d+(?:[-.][a-zA-Z0-9.-]+)?", args.version):
        raise ValueError("Supply an exact reviewed release number.")
    spec = {"playwright": ["npm", "install", "-g", "@playwright/mcp@" + args.version],
            "codegraph": ["npm", "install", "-g", "@colbymchenry/codegraph@" + args.version],
            "serena": ["uv", "tool", "install", "-p", "3.13", "serena-agent==" + args.version]}[args.server]
    print(" ".join(spec))
    binary = shutil.which(spec[0])
    if not binary:
        raise ValueError(f"Install {spec[0]} and make it available on PATH.")
    if args.apply:
        subprocess.run([binary, *spec[1:]], check=True)
        print("Check the installed CLI and run doctor --probe after configuring the server.")


def validate():
    files = set(package_files())
    if skill_name(ROOT) != NAME:
        raise ValueError("Incorrect master skill metadata")
    items = registry()
    required = {"id", "name", "type", "source", "need", "activation", "capability",
                "priority", "dependencies", "install", "fallback", "verify"}
    if len(items) != 8 or len({i["id"] for i in items}) != 8:
        raise ValueError("Expected eight distinct integration records")
    for item in items:
        if not required <= item.keys() or not all(item[k] for k in required):
            raise ValueError(f"Incomplete integration record: {item.get('id')}")
    servers = [item["id"] for item in items if item["type"] == "mcp"]
    if set(servers) != set(data("templates/mcp.json")):
        raise ValueError("MCP recipe and registry IDs differ")
    for agent in HOSTS:
        import tomllib
        rendered = fragment(agent, recipes(agent, servers))
        (tomllib.loads if agent == "codex" else json.loads)(rendered)
    for file in files:
        if file.endswith(".md"):
            document = ROOT / file
            for target in re.findall(r"\[[^\]]+\]\(([^ )#]+)(?:#[^ )]+)?\)", document.read_text(encoding="utf-8")):
                if "://" not in target and not (document.parent / target).is_file():
                    raise ValueError(f"Broken reference in {file}: {target}")
    print(f"Validated skill metadata, {len(files)} release files, eight integrations, {len(HOSTS)} adapters and Markdown links.")


def run(args):
    op = args.operation
    if hasattr(args, "project"):
        args.project = args.project.resolve(strict=True)
        if not args.project.is_dir():
            raise ValueError("--project must be an existing directory")
    if op == "setup":
        status = inventory(args.agent, args.project)

        def install_core():
            target = locations(args.agent, args.project, args.scope)[0] / NAME
            if not target.exists() and status[NAME][0] == "READY":
                print(f"Reuse installed {NAME}. {status[NAME][1]}")
                return
            print(install_tree(ROOT, package_files(), target, args.apply))

        return setup(args, status, install_core)
    if op == "install":
        install(args)
    elif op == "config":
        return configure(args)
    elif op == "doctor":
        results = inventory(args.agent, args.project, args.probe)
        for key, (status, detail) in results.items():
            print(f"{status:13} {key}: {detail}")
        return int(any(results[k][0] != "READY" for k in args.require))
    elif op == "route":
        indexed = (args.project / ".codegraph").is_dir()
        design = args.existing_design or (args.project / "DESIGN.md").is_file()
        disabled = disabled_integrations(args.project)
        selected = route(args.needs, indexed, design, set(args.missing) | set(disabled))
        fallbacks = {i["id"]: i["fallback"] for i in registry()
                     if i["id"] in args.missing and i["need"] in args.needs}
        project_actions = []
        if "structure" in args.needs and not indexed:
            fallbacks["codegraph"] = "Project has no index. Use available Serena tools or targeted project search."
        if "layout" in args.needs:
            project_actions.append("Inspect the layout owner, adjacent styles and project tokens.")
        if "foundations" in args.needs and design:
            project_actions.append("Reuse existing design rules and tokens.")
        print(json.dumps({"candidates": selected, "project_actions": project_actions,
                          "disabled": disabled, "fallbacks": fallbacks}, indent=2))
    elif op == "context":
        path = args.project / "PROJECT_CONTEXT.md"
        if path.exists():
            print("Existing context; update relevant sections in place:", path)
        elif args.apply:
            new_file(path, (ROOT / "templates/PROJECT_CONTEXT.md").read_bytes())
            print("Created", path)
        else:
            print("Would create", path)
    elif op == "provision":
        provision(args)
    elif op == "validate":
        validate()
    elif op == "package":
        validate()
        with tempfile.TemporaryFile() as stream:
            with zipfile.ZipFile(stream, "w", zipfile.ZIP_DEFLATED) as archive:
                for name in sorted(package_files()):
                    archive.write(ROOT / name, f"{NAME}/{name}")
            stream.seek(0)
            new_file(args.output.resolve(), stream.read())
        print("Created", args.output)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(run(args_parser().parse_args()))
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        sys.exit(f"frontend-master: {exc}")
