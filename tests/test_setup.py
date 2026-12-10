import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import frontend_master as fm


class SetupTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.project = Path(tmp.name)
        self.enterContext(patch.object(Path, "home", return_value=self.project / "home"))
        self.enterContext(patch.dict("os.environ", {"CODEX_HOME": str(self.project / "profile")}))
        self.enterContext(patch("setup_profile.shutil.which",
                                side_effect=lambda key: key if key in {"node", "npx"} else None))
        self.config = self.project / ".cursor/mcp.json"
        self.destination = self.project / ".cursor/skills/frontend-master/SKILL.md"

    def run_setup(self, *args):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = fm.run(fm.args_parser().parse_args(
                ["setup", "--agent", "cursor", "--project", str(self.project), *args]))
        return code, out.getvalue()

    def test_recommended_dry_run(self):
        code, output = self.run_setup("--mode", "recommended")
        self.assertEqual(code, 0)
        self.assertIn("@playwright/mcp@", output)
        self.assertIn("web-design-guidelines", output)
        self.assertFalse(self.config.exists())
        self.assertFalse(self.destination.exists())

    def test_custom_core_only(self):
        args = ("--mode", "custom", "--apply")
        self.assertEqual(self.run_setup(*args)[0], 0)
        stamp = self.destination.stat().st_mtime_ns
        self.assertEqual(self.run_setup(*args)[0], 0)
        self.assertEqual(self.destination.stat().st_mtime_ns, stamp)
        self.assertFalse(self.config.exists())

    def test_custom_existing_alias_and_unknown_health(self):
        self.config.parent.mkdir()
        original = json.dumps({"mcpServers": {"browser": {
            "command": "npx", "args": ["-y", "@playwright/mcp@latest"],
        }}})
        self.config.write_text(original)
        code, output = self.run_setup("--mode", "custom", "--select", "playwright", "--apply")
        self.assertEqual(code, 0)
        self.assertIn("Needs verification", output)
        self.assertIn("browser", output)
        self.assertEqual(self.config.read_text(), original)

    def test_host_managed_integrations_skip_mutations(self):
        code, output = self.run_setup("--mode", "recommended", "--already-available", "playwright",
                                      "--already-available", "vercel", "--apply")
        self.assertEqual(code, 0)
        self.assertEqual(output.count("Reuse host"), 2)
        self.assertFalse(self.config.exists())

    def test_recommended_creates_config_and_skips_existing_on_repeat(self):
        dest = self.project / ".cursor/skills/web-design-guidelines"

        def fixture_install(target):
            self.assertEqual(target, dest)
            target.mkdir()
            (target / "SKILL.md").write_text("---\nname: web-design-guidelines\ndescription: Review UI\n---\n")

        args = ("--mode", "recommended", "--apply")
        with patch("setup_profile.install_vercel", side_effect=fixture_install) as download:
            self.assertEqual(self.run_setup(*args)[0], 0)
            original = self.config.read_bytes()
            self.assertIn(b"@playwright/mcp@", original)
            self.assertEqual(self.run_setup(*args)[0], 0)
            self.assertEqual(self.config.read_bytes(), original)
            download.assert_called_once()

    def test_custom_local_skill_and_runtime_opt_out(self):
        companion = self.project / "reviewed"
        companion.mkdir()
        (companion / "SKILL.md").write_text("---\nname: impeccable\ndescription: Review UI\n---\n")
        code, _ = self.run_setup("--mode", "custom", "--select", "impeccable", "--with-skill",
                                 str(companion), "--disable", "playwright", "--apply")
        self.assertEqual(code, 0)
        self.assertTrue((self.project / ".cursor/skills/impeccable/SKILL.md").is_file())
        with contextlib.redirect_stdout(io.StringIO()) as out:
            fm.run(fm.args_parser().parse_args(["route", "browser", "--project", str(self.project)]))
        self.assertEqual(json.loads(out.getvalue())["disabled"], ["playwright"])
        self.assertEqual(json.loads(out.getvalue())["candidates"], [])

    def test_missing_entry_in_existing_settings_prints_merge(self):
        self.config.parent.mkdir()
        self.config.write_text('{"theme": "dark", "mcpServers": {}}')
        original = self.config.read_bytes()
        code, output = self.run_setup("--mode", "custom", "--select", "playwright", "--apply")
        self.assertEqual(code, 2)
        self.assertIn("@playwright/mcp@", output)
        self.assertEqual(self.config.read_bytes(), original)
