import contextlib
import datetime
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import docs_check  # noqa: E402

AS_OF = datetime.date(2030, 3, 1)


class DocsCheck(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.root = Path(self.folder.name)
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def keys(self):
        config = docs_check.load_config(self.root)
        return [key for key, _, _ in docs_check.check(self.root, config, AS_OF)]

    def test_links_and_anchors(self):
        self.write("docs/Guide.md", "# The `run` step: A_B\n## Twice\n## Twice\n")
        self.write("README.md", "\n".join([
            "[ok](docs/Guide.md#the-run-step-a_b) [ok](docs/Guide.md#twice-1) [ok](docs)",
            "[web](https://example.invalid/x) `[code](nope.md)`",
            "```", "[fenced](nope.md)", "```",
            "[case](docs/guide.md) [![badge](gone.png)](docs/Guide.md#absent)",
        ]))
        self.assertEqual(self.keys(), [
            "anchor|README.md|docs/Guide.md#absent",
            "link|README.md|docs/guide.md",
            "link|README.md|gone.png",
        ])

    def test_living_documents(self):
        self.write("PROJECT_STATUS.md", "# S\n**Owner:** someone\n| Status | current |\nLast checked: 1 January 2030\n")
        self.write("ROADMAP.md", "# R\n")
        self.assertEqual(self.keys(), [
            "metadata|ROADMAP.md|no last-checked date",
            "metadata|ROADMAP.md|no owner",
            "metadata|ROADMAP.md|no status",
            "stale|PROJECT_STATUS.md|2030-01-01",
        ])

    def test_authority_and_exclude(self):
        self.write(".docs-check.json", json.dumps(
            {"exclude": ["history/*"], "authorities": {"Hosts": "a.md", "ports": "gone.md"}}))
        self.write("a.md", "# A\n")
        self.write("b.md", "Authority for: hosts\n")
        self.write("history/c.md", "Authority for: hosts\n[x](nope.md)\n")
        self.assertEqual(self.keys(), ["authority|a.md, b.md|hosts", "authority|gone.md|missing: ports"])

    def test_baseline_fails_only_on_new_findings(self):
        def run(*extra):
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = docs_check.main(["--root", str(self.root), "--as-of", "2030-03-01", *extra])
            return code, out.getvalue()

        self.write("a.md", "[x](old.md)\n")
        self.assertEqual(run()[0], 1)
        self.assertEqual(run("--update-baseline")[0], 0)
        self.assertEqual(run()[0], 0)
        self.write("a.md", "moved down\n[x](old.md)\n[y](new.md)\n")
        code, out = run()
        self.assertEqual(code, 1)
        self.assertIn("a.md:3: link: broken link: new.md", out)
        self.assertNotIn("old.md", out)

    def test_bad_setting_stops_the_run(self):
        self.write(".docs-check.json", '{"excluded": []}')
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(docs_check.main(["--root", str(self.root)]), 2)


if __name__ == "__main__":
    unittest.main()
