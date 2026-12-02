"""Source-only regression for the PowerPC MIG wrapper's failure status."""

import difflib
import json
import os
import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
RELATIVE = Path("bootstrap_cmds-72/migcom.tproj/mig.sh")
UPSTREAM = ROOT / "src/releases/10.6.8" / RELATIVE
WORKING = ROOT / "src/powerpc" / RELATIVE
PATCH = ROOT / "patches/bootstrap_cmds-72-ppc-mig-failure-status.patch"
MANIFEST = ROOT / "patches/bootstrap_cmds-72-ppc-mig-failure-status.json"
OLD = '|| rm -df "${temp}.c" "${temp}.d" "${WORKTMP}" | exit'
NEW = '|| { mig_status=$?; rm -df "${temp}.c" "${temp}.d" "${WORKTMP}"; exit "$mig_status"; }'
PIPELINE = re.compile(r'^.*\| "\$M" "\$\{migflags\[@\]\}" \|\| (.*)$', re.M)
CLEANUP = 'rm -df "${temp}.c" "${temp}.d" "${WORKTMP}"'


class MIGFailureStatusTests(unittest.TestCase):
    def test_exact_upstream_delta_and_provenance(self):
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
        self.assertEqual(manifest["source_tree_sha"], "dc3e678ebd2950cbced29edbb5a0d544a6c42908")
        self.assertEqual(manifest["upstream_commit"], "46504af5bfee6086d69d889c07bd5ca865b29fd1")
        self.assertEqual(manifest["leopard_reference_commit"], "70e4c527732ee04799e0fa3cbc5c075b535269a2")

    def test_migcom_failure_stops_wrapper_in_current_shell(self):
        # Replay only the failure-control shell fragment with builtins. No
        # preprocessor, migcom, generated source, or build tool is run.
        for path, expected_status, expected_output in (
            (UPSTREAM, 0, "continued"),
            (WORKING, 1, ""),
        ):
            match = PIPELINE.search(path.read_text())
            self.assertIsNotNone(match)
            failure_branch = match.group(1)
            self.assertEqual(failure_branch.count(CLEANUP), 1)
            failure_branch = failure_branch.replace(CLEANUP, ":")
            result = subprocess.run(
                ["/bin/sh", "-c", "false | false || " + failure_branch + "\nprintf continued"],
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(result.returncode, expected_status)
            self.assertEqual(result.stdout, expected_output)


if __name__ == "__main__":
    unittest.main()
