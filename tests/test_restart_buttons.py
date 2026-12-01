"""Any nonempty firmware key event restarts after death."""
import ast
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class RestartButtonsTests(unittest.TestCase):
    def test_all_buttons_restart(self):
        source = (ROOT / "crossy_runtime.py").read_text()
        tree = ast.parse(source)
        branches = [n for n in ast.walk(tree) if isinstance(n, ast.If)
                    and isinstance(n.test, ast.Name) and n.test.id == "dead"]
        restart = next(n for n in branches if n.body
                       and isinstance(n.body[0], ast.If)
                       and isinstance(n.body[0].test, ast.Name)
                       and n.body[0].test.id == "key")
        guard = ast.Expression(body=restart.body[0].test)
        code = compile(guard, "<restart guard>", "eval")
        for key in ("A", "B", "X", "Y", "up", "down", "left", "right"):
            self.assertTrue(eval(code, {}, {"key": key}))
        self.assertFalse(eval(code, {}, {"key": ""}))
        self.assertIn("seed = new_run_seed(time.ticks_ms())", ast.unparse(restart))
        self.assertEqual(source, (ROOT / "src" / "crossy_runtime.py").read_text())
