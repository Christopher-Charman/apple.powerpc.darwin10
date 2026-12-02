"""Source-only regression for PPC kernel MIG C-string request validation."""

import difflib
import json
import os
import unittest
from pathlib import Path

# The source-graph workflow already runs this bootstrap_cmds test module.
# Import the companion regression so it is included without editing that
# workflow while another open PR changes the workflow file.
from test_bootstrap_cmds_ppc_mig_failure_status import MIGFailureStatusTests

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
RELATIVE = Path("bootstrap_cmds-72/migcom.tproj/server.c")
UPSTREAM = ROOT / "src/releases/10.6.8" / RELATIVE
WORKING = ROOT / "src/powerpc" / RELATIVE
PATCH = ROOT / "patches/bootstrap_cmds-72-ppc-kernel-string-check.patch"
MANIFEST = ROOT / "patches/bootstrap_cmds-72-ppc-kernel-string-check.json"
OLD = "strnlen(In%dP->%s, strnlen_limit) >= %d + 1"
NEW = "strnlen(In%dP->%s, strnlen_limit) >= strnlen_limit"


class KernelMIGStringCheckTests(unittest.TestCase):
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
        self.assertEqual(manifest["immediate_predecessor_commit"], "271c5d3ed3639b35e2e4bd03fa942e6562f972de")

    def test_kernel_branch_rejects_missing_terminator_at_scan_bound(self):
        source = WORKING.read_text()
        kernel_branch = source.split('fputs("#if __MigKernelSpecificCode\n", file);')[-1].split('fputs("#else\n", file);')[0]
        self.assertIn('strnlen_limit = min((msg_limit - ', kernel_branch)
        self.assertIn(NEW, kernel_branch)
        self.assertNotIn(OLD, kernel_branch)
        self.assertIn('return MIG_BAD_ARGUMENTS;', kernel_branch)
        self.assertIn("memchr_limit) == NULL", source)

        # Model the documented strnlen result at the emitted bound. No C is run.
        cases = (
            (b"ab\0c", 4, 4, False),  # terminator inside message and capacity
            (b"abcd", 4, 4, True),   # no terminator at capacity
            (b"abc", 4, 8, True),    # message ends before declared capacity
            (b"\0", 1, 8, False),   # empty string is valid
        )
        for data, available, capacity, rejected in cases:
            limit = min(available, capacity)
            nul = data.find(b"\0", 0, limit)
            observed = limit if nul == -1 else nul
            self.assertEqual(observed >= limit, rejected)


if __name__ == "__main__":
    unittest.main()
