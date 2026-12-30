import json
import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLI = [sys.executable, "-m", "dropmanifest"]


def run(args, stdin=None):
    return subprocess.run(
        CLI + args, input=stdin, capture_output=True, text=True, cwd=ROOT, timeout=60
    )


class CliTests(unittest.TestCase):
    def test_exit_0_complete(self):
        result = run(
            ["pack", "--budget", "1000"],
            stdin=json.dumps([{"id": "a", "text": "hello"}]),
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        out = json.loads(result.stdout)
        self.assertEqual(out["payload"], "hello")
        self.assertTrue(out["manifest"]["complete"])

    def test_exit_4_when_elided_and_strict(self):
        result = run(
            ["pack", "--budget", "5"],
            stdin=json.dumps([{"id": "big", "text": "0123456789"}]),
        )
        self.assertEqual(result.returncode, 4)
        out = json.loads(result.stdout)
        self.assertFalse(out["manifest"]["complete"])
        self.assertEqual(out["manifest"]["elided"][0]["reason"], "budget_exhausted")

    def test_exit_3_with_allow_elide(self):
        result = run(
            ["pack", "--budget", "5", "--allow-elide"],
            stdin=json.dumps([{"id": "big", "text": "0123456789"}]),
        )
        self.assertEqual(result.returncode, 3)

    def test_marker_in_cli_output(self):
        result = run(
            ["pack", "--budget", "200", "--max-item", "5", "--marker"],
            stdin=json.dumps([{"id": "a", "text": "1234567890"}, {"id": "b", "text": "ok"}]),
        )
        self.assertEqual(result.returncode, 4)
        out = json.loads(result.stdout)
        self.assertIsNotNone(out["manifest"]["marker"])
        self.assertIn("dropmanifest", out["manifest"]["marker"])

    def test_invalid_json_exit_2(self):
        result = run(["pack", "--budget", "10"], stdin="{not json")
        self.assertEqual(result.returncode, 2)

    def test_non_array_exit_2(self):
        result = run(["pack", "--budget", "10"], stdin='{"a": 1}')
        self.assertEqual(result.returncode, 2)

    def test_duplicate_ids_exit_2(self):
        result = run(
            ["pack", "--budget", "100"],
            stdin=json.dumps([{"id": "a", "text": "x"}, {"id": "a", "text": "y"}]),
        )
        self.assertEqual(result.returncode, 2)

    def test_missing_budget_exit_2(self):
        result = run(["pack"], stdin=json.dumps([{"id": "a", "text": "x"}]))
        self.assertEqual(result.returncode, 2)

    def test_reads_items_file(self):
        path = os.path.join(ROOT, "evidence", "cli_items.json")
        with open(path, "w", encoding="utf-8") as handle:
            json.dump([{"id": "a", "text": "from file"}], handle)
        try:
            result = run(["pack", "--budget", "1000", "--json", path])
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)["payload"], "from file")
        finally:
            os.remove(path)


if __name__ == "__main__":
    unittest.main()