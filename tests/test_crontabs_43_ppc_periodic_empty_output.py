"""Source-only regression for the crontabs-43 periodic empty-output option."""

import difflib
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
RELATIVE = Path("crontabs-43/periodic/periodic.sh")
UPSTREAM = ROOT / "src/releases/10.6.8" / RELATIVE
WORKING = ROOT / "src/powerpc" / RELATIVE
PATCH = ROOT / "patches/crontabs-43-ppc-periodic-empty-output.patch"
MANIFEST = ROOT / "patches/crontabs-43-ppc-periodic-empty-output.json"
OLD = "          if [ $empty_output = TRUE ]"
NEW = '          if [ "$empty_output" = YES ]'


class PeriodicEmptyOutputTests(unittest.TestCase):
    def test_exact_release_delta_and_provenance(self):
        upstream = UPSTREAM.read_text()
        working = WORKING.read_text()
        self.assertEqual(upstream.count(OLD), 1)
        self.assertEqual(working, upstream.replace(OLD, NEW, 1))
        expected_patch = "".join(difflib.unified_diff(
            upstream.splitlines(keepends=True),
            working.splitlines(keepends=True),
            fromfile="a/src/powerpc/" + str(RELATIVE),
            tofile="b/src/powerpc/" + str(RELATIVE),
        ))
        self.assertEqual(PATCH.read_text(), expected_patch)
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["source_tree_sha"], "a1a0f7dba71eb908343e729d74b9734efa26e74d")
        self.assertEqual(manifest["upstream_commit"], "c75a21b541f047e6b82bb7c4d4afe06c4cd573e2")

    def test_empty_output_option_controls_summary(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            script = root / "periodic.sh"
            source = WORKING.read_text()
            config = "/etc/defaults/periodic.conf"
            self.assertIn(config, source)
            script.write_text(source.replace(config, str(root / "missing-periodic.conf")))
            daily = root / "daily"
            daily.mkdir()
            empty = daily / "100.empty"
            empty.write_text("#!/bin/sh\nexit 0\n")
            empty.chmod(0o755)

            for setting in ("YES", "NO"):
                with self.subTest(setting=setting):
                    output = root / ("daily-" + setting + ".out")
                    environment = os.environ.copy()
                    environment.update({
                        "TMPDIR": str(root),
                        "daily_output": str(output),
                        "daily_show_empty_output": setting,
                    })
                    result = subprocess.run(
                        ["/bin/sh", str(script), str(daily)],
                        env=environment,
                        capture_output=True,
                        text=True,
                        check=False,
                    )
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(
                        "No output from the 1 file processed" in output.read_text(),
                        setting == "YES",
                    )


if __name__ == "__main__":
    unittest.main()
