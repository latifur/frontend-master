import asyncio
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from core import recipes
from health import server_health
from probe import discover


class HealthTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.project = Path(tmp.name)
        self.recipe = recipes("codex", ["playwright"])["playwright"]

    def health(self, config, probe=False):
        return server_health("playwright", config, self.recipe, "browser_navigate", self.project, probe)[0]

    def test_configuration_is_not_readiness(self):
        with patch("health.shutil.which", return_value="/bin/playwright-mcp"):
            self.assertEqual(self.health(self.recipe), "OPTIONAL")
            self.assertEqual(self.health(dict(self.recipe, env={"SECRET": "unknown"}), True), "UNSUPPORTED")
            self.assertEqual(self.health(dict(self.recipe, disabled=True), True), "OPTIONAL")
            self.assertEqual(self.health({"url": "https://example.invalid"}, True), "UNSUPPORTED")

    def test_missing_executable(self):
        with patch("health.shutil.which", return_value=None):
            self.assertEqual(self.health(self.recipe, True), "MISSING")

    def test_wrong_or_missing_capability(self):
        with patch("health.shutil.which", return_value="/bin/playwright-mcp"):
            for listed, state in [({"unrelated"}, "MISCONFIGURED"), ({"browser_navigate"}, "READY")]:
                with patch("health.discover", new=AsyncMock(return_value=listed)):
                    self.assertEqual(self.health(self.recipe, True), state)

    def test_real_stdio_exchange_with_fixture_server(self):
        server = self.project / "fixture.py"
        server.write_text("""import json, sys
for line in sys.stdin:
    req = json.loads(line)
    if req['method'] == 'initialize':
        result = {'protocolVersion': req['params']['protocolVersion'], 'capabilities': {'tools': {}}}
    elif req['method'] == 'notifications/initialized':
        continue
    elif not req['params'].get('cursor'):
        result = {'tools': [{'name': 'first'}], 'nextCursor': 'last'}
    else:
        result = {'tools': [{'name': 'browser_navigate'}]}
    print(json.dumps({'jsonrpc':'2.0', 'id':req['id'], 'result':result}), flush=True)
""")
        names = asyncio.run(discover([sys.executable, "-I", str(server)], self.project))
        self.assertEqual(names, {"first", "browser_navigate"})

    def test_unresponsive_server_is_bounded(self):
        with self.assertRaises(TimeoutError):
            asyncio.run(discover([sys.executable, "-I", "-c", "import time; time.sleep(5)"], self.project, .15))

    def test_disconnected_server(self):
        with self.assertRaises((ValueError, OSError)):
            asyncio.run(discover([sys.executable, "-I", "-c", "pass"], self.project))
