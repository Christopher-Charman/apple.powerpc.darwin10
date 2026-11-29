"""Source-only guard for launchd-329.3.3 PPC64 liblaunch restoration."""

import difflib
import json
import os
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
RELATIVE = Path("launchd-329.3.3/launchd.xcodeproj/project.pbxproj")
PRISTINE = ROOT / "src/releases/10.6.8" / RELATIVE
WORKING = ROOT / "src/powerpc" / RELATIVE
LIBSYSTEM = ROOT / "src/powerpc/Libsystem-125.2.11/Makefile"
LIBLAUNCH = ROOT / "src/powerpc/launchd-329.3.3/launchd/src/liblaunch.c"
LIBVPROC = ROOT / "src/powerpc/launchd-329.3.3/launchd/src/libvproc.c"
VM_TYPES = ROOT / "src/powerpc/xnu-1504.15.3/osfmk/mach/ppc/vm_types.h"
PATCH = ROOT / "patches/launchd-329.3.3-liblaunch-ppc64.patch"
MANIFEST = ROOT / "patches/launchd-329.3.3-liblaunch-ppc64.json"

CONFIG_ID = "FC59A0620E8C885100D41150"
OLD = '\t\t\t\tARCHS = "$(NATIVE_ARCH_ACTUAL)";'
NEW = '''\t\t\t\tARCHS = (
\t\t\t\t\tppc,
\t\t\t\t\tppc64,
\t\t\t\t);'''


def config_block(text):
    return text.split(CONFIG_ID, 1)[1].split("\t\t};", 1)[0]


class LiblaunchPPC64Tests(unittest.TestCase):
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

    def test_liblaunch_target_is_ppc32_ppc64_and_declares_ppc64_valid(self):
        block = config_block(WORKING.read_text())
        self.assertIn("ARCHS = (", block)
        self.assertIn("\t\t\t\t\tppc,", block)
        self.assertIn("\t\t\t\t\tppc64,", block)
        self.assertNotIn("NATIVE_ARCH_ACTUAL", block)
        self.assertIn("PRODUCT_NAME = launch;", block)
        self.assertIn("ppc64", block)
        self.assertIn("/usr/local/lib/system", block)

    def test_libsystem_requires_launch_per_architecture(self):
        makefile = LIBSYSTEM.read_text()
        self.assertIn("-llaunch", makefile)
        self.assertIn(".for A in $(RC_ARCHS)", makefile)
        self.assertIn("-arch $(A)", makefile)
        self.assertIn("LINKDYLIB-$(F)-$(A)", makefile)

    def test_snow_sources_have_lp64_and_pointer_width_contracts(self):
        liblaunch = LIBLAUNCH.read_text()
        libvproc = LIBVPROC.read_text()
        vm_types = VM_TYPES.read_text()

        self.assertIn("#ifdef __LP64__", liblaunch)
        self.assertIn("__DARWIN_ALIGN32", liblaunch)
        self.assertIn("ROUND_TO_64BIT_WORD_SIZE", liblaunch)
        self.assertIn("vm_address_t vm_addr = 0;", libvproc)
        self.assertIn("vm_addr = (vm_address_t)_vm_addr;", libvproc)
        ppc64 = vm_types.split("#else /* __ppc64__ */", 1)[1].split("#endif", 1)[0]
        self.assertIn("typedef\tuintptr_t\t\tvm_offset_t;", ppc64)
        self.assertIn("typedef uintptr_t\t\tvm_size_t;", ppc64)

    def test_provenance_is_pinned(self):
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(
            manifest["source_tree_sha"],
            "de2e1307a0fea7673db994b2b417caad86d2fe33",
        )
        self.assertEqual(
            manifest["upstream_commit"],
            "c7e42775ac53457c214e0d44e0978ac95f8f5a79",
        )
        self.assertEqual(
            manifest["donor_commit"],
            "613b191503acf5c7feb576ac25d3952091a60d40",
        )
        self.assertEqual(
            manifest["powerpc_base_commit"],
            "0cda24ee0ed5876ccf26ed3faf75b4b0fa0dc247",
        )


if __name__ == "__main__":
    unittest.main()
