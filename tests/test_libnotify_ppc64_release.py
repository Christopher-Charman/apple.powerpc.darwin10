"""Source-only guard for Libnotify-54.3 PPC64 static-library restoration."""

import difflib
import json
import os
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
RELATIVE = Path("Libnotify-54.3/Libnotify.xcodeproj/project.pbxproj")
PRISTINE = ROOT / "src/releases/10.6.8" / RELATIVE
WORKING = ROOT / "src/powerpc" / RELATIVE
LIBSYSTEM = ROOT / "src/powerpc/Libsystem-125.2.11/Makefile"
LIBNOTIFY = ROOT / "src/powerpc/Libnotify-54.3/libnotify.c"
CLIENT = ROOT / "src/powerpc/Libnotify-54.3/notify_client.c"
MIG = ROOT / "src/powerpc/Libnotify-54.3/notify_ipc.defs"
HEADER = ROOT / "src/powerpc/Libnotify-54.3/notify.h"
PATCH = ROOT / "patches/Libnotify-54.3-ppc-ppc64-release.patch"
MANIFEST = ROOT / "patches/Libnotify-54.3-ppc64-release.json"

OLD = '\t\t\t\tARCHS = "$(ARCHS_STANDARD_32_64_BIT)";'
NEW = '''\t\t\t\tARCHS = (
\t\t\t\t\tppc,
\t\t\t\t\tppc64,
\t\t\t\t);'''


class LibnotifyPPC64Tests(unittest.TestCase):
    def test_exact_pristine_project_delta(self):
        pristine = PRISTINE.read_text()
        working = WORKING.read_text()

        self.assertEqual(pristine.count(OLD), 1)
        self.assertEqual(working, pristine.replace(OLD, NEW, 1))

        expected = "".join(difflib.unified_diff(
            pristine.splitlines(keepends=True),
            working.splitlines(keepends=True),
            fromfile="a/src/powerpc/" + str(RELATIVE),
            tofile="b/src/powerpc/" + str(RELATIVE),
        ))
        self.assertEqual(PATCH.read_text(), expected)

    def test_libsystem_requires_notify_per_architecture(self):
        source = LIBSYSTEM.read_text()
        self.assertIn("-lnotify", source)
        self.assertIn(".for A in $(RC_ARCHS)", source)
        self.assertIn("-arch $(A)", source)
        self.assertIn("LINKDYLIB-$(F)-$(A)", source)

    def test_notify_abi_is_fixed_width_and_big_endian_safe(self):
        libnotify = LIBNOTIFY.read_text()
        client = CLIENT.read_text()
        mig = MIG.read_text()
        header = HEADER.read_text()

        self.assertIn("uint64_t state", header)
        self.assertIn("uint64_t *state", libnotify)
        self.assertIn("uint64_t state", libnotify)
        self.assertIn("out state : uint64_t;", mig)
        self.assertIn("state : uint64_t;", mig)
        self.assertIn("htonl(c->info->token)", libnotify)
        self.assertIn("ntohl(shm_base[t->slot])", client)
        self.assertIn("dispatch_source_create(", client)
        self.assertIn("sizeof(mach_port_t)", client)

    def test_ppc64_project_setting_and_provenance(self):
        working = WORKING.read_text()
        self.assertIn("\t\t\t\t\tppc,", working)
        self.assertIn("\t\t\t\t\tppc64,", working)
        self.assertNotIn("ARCHS = ppc;", working)

        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(
            manifest["source_tree_sha"],
            "7e626c25a337eeebdddd3a2f6640354f304b5cb6",
        )
        self.assertEqual(
            manifest["upstream_commit"],
            "3fc56736039177aa14343aba66c936355816f0d5",
        )
        self.assertEqual(
            manifest["donor_commit"],
            "48bfaba53ac6c9953e9bf26a49b6c8a29745b9b2",
        )
        self.assertEqual(
            manifest["powerpc_base_commit"],
            "a260f7e6633f45ab45c22cac6ed3377ce47085b0",
        )


if __name__ == "__main__":
    unittest.main()
