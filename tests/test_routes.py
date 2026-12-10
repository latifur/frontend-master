import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from core import route


class RoutingTests(unittest.TestCase):
    def test_small_css(self):
        self.assertEqual(route(["layout", "browser"], indexed=False), ["playwright"])

    def test_new_component(self):
        self.assertEqual(set(route(["symbols", "accessibility", "browser"])),
                         {"serena", "vercel", "playwright"})

    def test_dashboard(self):
        needs = ["structure", "symbols", "foundations", "patterns", "direction",
                 "polish", "accessibility", "browser"]
        self.assertEqual(len(route(needs, indexed=True, design=False)), 8)

    def test_accessibility_audit(self):
        self.assertEqual(set(route(["accessibility", "browser"])), {"vercel", "playwright"})

    def test_unavailable_mcp(self):
        self.assertEqual(route(["structure", "symbols"], indexed=True, missing=["codegraph"]), ["serena"])

    def test_existing_design(self):
        self.assertEqual(route(["foundations"], design=True), [])

    def test_no_design(self):
        self.assertEqual(route(["foundations"], design=False), ["awesome-design-md"])

    def test_unindexed_structure(self):
        self.assertEqual(route(["structure"], indexed=False), [])
