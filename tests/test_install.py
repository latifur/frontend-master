import contextlib
import io
import json
import os
import sys
import tempfile
import tomllib
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import frontend_master as fm
from core import HOSTS, ROOT, locations, package_files, settings


class LifecycleTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.project = Path(temp.name)
        self.enterContext(patch.object(Path, "home", return_value=self.project / "user"))
        self.enterContext(patch.dict(os.environ, {"CODEX_HOME": str(self.project / "custom-codex")}))
        self.parser = fm.args_parser()

    def call(self, *args):
        with contextlib.redirect_stdout(io.StringIO()) as output, contextlib.redirect_stderr(io.StringIO()):
            result = fm.run(self.parser.parse_args(args))
        return result, output.getvalue()

    def test_install_all_hosts_repeated_and_dry(self):
        for agent in HOSTS:
            with self.subTest(agent=agent):
                project = self.project / agent
                project.mkdir()
                flags = ("install", "--agent", agent, "--project", str(project))
                dest = locations(agent, project, "project")[0] / "frontend-master"
                self.call(*flags)
                self.assertFalse(dest.exists())
                self.call(*flags, "--apply")
                before = (dest / "SKILL.md").stat().st_mtime_ns
                self.call(*flags, "--apply")
                self.assertEqual((dest / "SKILL.md").stat().st_mtime_ns, before)
                for name in package_files():
                    self.assertEqual((dest / name).read_bytes(), (ROOT / name).read_bytes())

    def test_changed_skill_preserved(self):
        flags = ("install", "--agent", "codex", "--project", str(self.project), "--apply")
        self.call(*flags)
        file = self.project / ".agents/skills/frontend-master/SKILL.md"
        file.write_text("personal edit")
        with self.assertRaisesRegex(ValueError, "differs"):
            self.call(*flags)
        self.assertEqual(file.read_text(), "personal edit")

    def test_local_companion_install_and_discovery(self):
        source = self.project / "reviewed"
        source.mkdir()
        (source / "SKILL.md").write_text("---\nname: impeccable\ndescription: Review UI\n---\n")
        self.call("install", "--agent", "cursor", "--project", str(self.project), "--with-skill", str(source), "--apply")
        result = self.call("doctor", "--agent", "cursor", "--project", str(self.project), "--require", "impeccable")
        self.assertEqual(result[0], 0)

    def test_config_all_hosts_preserves_settings(self):
        for agent in HOSTS:
            with self.subTest(agent=agent):
                opts = ("config", "--agent", agent, "--project", str(self.project))
                dest = locations(agent, self.project, "project")[1]
                _, preview = self.call(*opts, "playwright", "serena", "codegraph")
                config = (tomllib.loads if agent == "codex" else json.loads)(preview)
                table = next(iter(config.values()))
                self.assertEqual(set(table), {"playwright", "serena", "codegraph"})
                self.assertIn("--headless", table["playwright"]["args"])
                self.assertFalse(dest.exists())
                self.call(*opts, "playwright", "--apply")
                original = dest.read_bytes()
                self.assertEqual(self.call(*opts, "playwright", "--apply")[0], 0)
                pending, fragment = self.call(*opts, "serena", "--apply")
                self.assertEqual(pending, 2)
                self.assertIn("serena", fragment)
                self.assertEqual(dest.read_bytes(), original)
                self.assertEqual(set(settings(dest, agent)), {"playwright"})

    def test_user_scope_and_custom_codex_home(self):
        flags = ("--agent", "codex", "--scope", "user", "--project", str(self.project), "--apply")
        self.call("install", *flags)
        self.call("config", *flags, "serena")
        self.assertTrue((self.project / "custom-codex/config.toml").is_file())
        self.assertTrue((Path.home() / ".agents/skills/frontend-master/SKILL.md").is_file())

    def test_antigravity_paths_and_serena_context(self):
        flags = ("--agent", "antigravity", "--scope", "user", "--project", str(self.project), "--apply")
        self.call("install", *flags)
        self.call("config", *flags, "serena")
        root = Path.home() / ".gemini/config"
        self.assertTrue((root / "skills/frontend-master/SKILL.md").is_file())
        config = json.loads((root / "mcp_config.json").read_text())
        self.assertEqual(config["mcpServers"]["serena"]["args"],
                         ["start-mcp-server", "--context", "antigravity", "--project-from-cwd"])
        self.assertEqual(locations("antigravity", self.project, "project"),
                         (self.project / ".agents/skills", self.project / ".agents/mcp_config.json"))
        self.assertEqual(self.call("doctor", "--agent", "antigravity", "--project", str(self.project),
                                   "--require", "frontend-master")[0], 0)

    def test_invalid_settings_are_preserved(self):
        dest = self.project / ".mcp.json"
        dest.write_text("{broken")
        with self.assertRaises(ValueError):
            self.call("config", "--project", str(self.project), "--agent", "claude-code", "playwright", "--apply")
        self.assertEqual(dest.read_text(), "{broken")
        self.assertEqual(self.call("doctor", "--project", str(self.project), "--agent", "claude-code", "--require", "playwright")[0], 1)

    def test_project_context_preserves_edits(self):
        flags = ("context", "--project", str(self.project), "--apply")
        self.call(*flags)
        context = self.project / "PROJECT_CONTEXT.md"
        self.assertIn("Architecture", context.read_text())
        context.write_text("verified facts")
        self.call(*flags)
        self.assertEqual(context.read_text(), "verified facts")

    def test_release(self):
        path = self.project / "skill.zip"
        self.call("package", str(path))
        with zipfile.ZipFile(path) as archive:
            self.assertIsNone(archive.testzip())
            self.assertEqual(set(archive.namelist()), {"frontend-master/" + name for name in package_files()})
        with self.assertRaises(FileExistsError):
            self.call("package", str(path))

    def test_version_validation(self):
        with self.assertRaisesRegex(ValueError, "exact reviewed"):
            self.call("provision", "playwright", "--version", "latest")

    def test_routing_explains_project_actions_and_fallbacks(self):
        _, result = self.call("route", "structure", "layout", "browser", "--missing", "playwright",
                              "--project", str(self.project))
        report = json.loads(result)
        self.assertEqual(set(report["fallbacks"]), {"codegraph", "playwright"})
        self.assertTrue(report["project_actions"])
        self.assertEqual(report["candidates"], [])
