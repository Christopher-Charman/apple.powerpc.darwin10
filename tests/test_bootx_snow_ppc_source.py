"""Source/API guards for the Snow Leopard PowerPC BootX integration."""

import json
import plistlib
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOOTX = ROOT / "src/powerpc/BootX-81"
BOOTX_DONOR = ROOT / "src/releases/10.5.8/BootX-81"
KEXT = ROOT / "src/powerpc/kext_tools-180.2.1"
KEXT_RELEASE = ROOT / "src/releases/10.6.8/kext_tools-180.2.1"
XNU = ROOT / "src/powerpc/xnu-1504.15.3"
BLESS = ROOT / "src/powerpc/bless-71.3"
IOKITUSER = ROOT / "src/powerpc/IOKitUser-514.16.50"

BOOTX_MANIFEST = ROOT / "patches/BootX-81-snow-ppc-boot.json"
KEXT_MANIFEST = ROOT / "patches/kext_tools-180.2.1-ppc-ofboot-mkext2.json"

BOOTX_DONOR_TREE = "bbdabe9d297a565705316039581861f438791389"
BOOTX_ACTIVE_TREE = "02d999f120006e11e4174b8d07aa166d5249f95d"
KEXT_RELEASE_TREE = "191e8d87a847864dde821469ffd23b10315e31c2"
KEXT_PREVIOUS_TREE = "a1a85b5819c634628372b847653d71384d573fe5"
KEXT_OFBOOT_TREE = "45439a6bc35af1b23f44101b39fd1e21f2008c86"
KEXT_ACTIVE_TREE = "2474b66f7a0592b0eb0f46ae62d370f3712d4b26"


def index_tree():
    return subprocess.check_output(
        ["git", "write-tree"],
        cwd=str(ROOT),
        universal_newlines=True,
    ).strip()


def git_object(path):
    return subprocess.check_output(
        ["git", "rev-parse", index_tree() + ":" + path],
        cwd=str(ROOT),
        universal_newlines=True,
    ).strip()


def tree_blobs(treeish):
    out = subprocess.check_output(
        ["git", "ls-tree", "-r", treeish],
        cwd=str(ROOT),
        universal_newlines=True,
    )
    result = {}
    for line in out.splitlines():
        meta, name = line.split("\t", 1)
        mode, kind, sha = meta.split()
        if kind == "blob":
            result[name] = (mode, sha)
    return result


class BootXSnowPromotionTests(unittest.TestCase):
    def test_bootx_tree_identity_and_exact_delta(self):
        manifest = json.loads(BOOTX_MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(git_object("src/powerpc/BootX-81"), BOOTX_ACTIVE_TREE)
        self.assertEqual(
            git_object("src/releases/10.5.8/BootX-81"),
            BOOTX_DONOR_TREE,
        )
        self.assertEqual(manifest["source_tree_sha"], BOOTX_ACTIVE_TREE)
        self.assertEqual(
            manifest["recovered_source_tree_sha"],
            BOOTX_DONOR_TREE,
        )

        active = tree_blobs(BOOTX_ACTIVE_TREE)
        donor = tree_blobs(BOOTX_DONOR_TREE)
        self.assertEqual(set(active), set(donor))
        changed = {path for path in active if active[path] != donor[path]}
        self.assertEqual(
            changed,
            {
                "bootx.tproj/include.subproj/boot_args.h",
                "bootx.tproj/sl.subproj/drivers.c",
                "bootx.tproj/sl.subproj/main.c",
            },
        )

    def test_boot_args_match_snow_revision_and_added_fields(self):
        bootx = (
            BOOTX / "bootx.tproj/include.subproj/boot_args.h"
        ).read_text(encoding="latin-1")
        snow = (
            XNU / "pexpert/pexpert/ppc/boot.h"
        ).read_text(encoding="latin-1")
        donor = (
            BOOTX_DONOR / "bootx.tproj/include.subproj/boot_args.h"
        ).read_text(encoding="latin-1")
        main = (
            BOOTX / "bootx.tproj/sl.subproj/main.c"
        ).read_text(encoding="latin-1")

        self.assertIn("#define kBootArgsRevision (2)", bootx)
        self.assertRegex(snow, r"#define kBootArgsRevision\s+2")
        self.assertIn("#define kBootArgsRevision (1)", donor)
        for field in ("*exdata;", "exdatalen;"):
            self.assertIn(field, bootx)
            self.assertIn(field, snow)
            self.assertNotIn(field, donor)
        self.assertIn("args->exdata = 0;", main)
        self.assertIn("args->exdatalen = 0;", main)

    def test_bootx_prefers_snow_mkext2_path_with_legacy_fallback(self):
        drivers = (
            BOOTX / "bootx.tproj/sl.subproj/drivers.c"
        ).read_text(encoding="latin-1")
        snow_path = (
            "Caches\\\\com.apple.kext.caches\\\\Startup"
            "\\\\Extensions.mkext"
        )
        snow_pos = drivers.index(snow_path)
        legacy_pos = drivers.index('GetFileInfo(dirSpec, "Extensions.mkext"')
        loose_pos = drivers.index('strcat(dirSpec, "Extensions")')
        self.assertLess(snow_pos, legacy_pos)
        self.assertLess(legacy_pos, loose_pos)
        prelude = drivers[max(0, snow_pos - 500):snow_pos]
        self.assertIn("(gBootMode & kBootModeSafe) == 0", prelude)
        self.assertIn("GetFileInfo(NULL, gDriverSpec", drivers)
        self.assertIn("LoadDriverMKext(gDriverSpec)", drivers)

    def test_bootx_transport_matches_snow_mkext2_kernel_contract(self):
        drivers = (
            BOOTX / "bootx.tproj/sl.subproj/drivers.c"
        ).read_text(encoding="latin-1")
        mkext = (
            XNU / "libkern/libkern/mkext.h"
        ).read_text(encoding="latin-1")

        self.assertIn("#define kDriverPackageSignature1 'MKXT'", drivers)
        self.assertIn("#define kDriverPackageSignature2 'MOSX'", drivers)
        for field in (
            "unsigned long signature1;",
            "unsigned long signature2;",
            "unsigned long length;",
            "unsigned long adler32;",
            "unsigned long version;",
            "unsigned long numDrivers;",
            "unsigned long reserved1;",
            "unsigned long reserved2;",
        ):
            self.assertIn(field, drivers)
        self.assertIn("package->length - 0x10", drivers)
        self.assertIn('"DriversPackage-%x"', drivers)
        self.assertIn("MKEXT_HEADER_CORE", mkext)
        self.assertIn("MKEXT_VERS_2", mkext)
        self.assertIn("mkext2_header", mkext)

    def test_kext_tools_layered_deltas_preserve_boot_cache_policy(self):
        manifest = json.loads(KEXT_MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(
            git_object("src/powerpc/kext_tools-180.2.1"),
            KEXT_ACTIVE_TREE,
        )
        self.assertEqual(
            git_object("src/releases/10.6.8/kext_tools-180.2.1"),
            KEXT_RELEASE_TREE,
        )
        self.assertEqual(manifest["source_tree_sha"], KEXT_OFBOOT_TREE)
        self.assertEqual(
            manifest["previous_active_tree_sha"],
            KEXT_PREVIOUS_TREE,
        )

        patch = ROOT / "patches/kext_tools-180.2.1-ppc-ofboot-mkext2.patch"
        patch_text = patch.read_text(encoding="utf-8")
        self.assertIn(
            "--- a/src/powerpc/kext_tools-180.2.1/bootcaches.plist",
            patch_text,
        )
        self.assertIn(
            "+++ b/src/powerpc/kext_tools-180.2.1/bootcaches.plist",
            patch_text,
        )
        self.assertEqual(patch_text.count("--- a/"), 1)
        self.assertEqual(patch_text.count("+++ b/"), 1)
        subprocess.check_call(
            ["git", "apply", "--reverse", "--check", str(patch)],
            cwd=str(ROOT),
        )

        current = tree_blobs(KEXT_ACTIVE_TREE)
        ofboot = tree_blobs(KEXT_OFBOOT_TREE)
        release = tree_blobs(KEXT_RELEASE_TREE)
        self.assertEqual(set(current), set(release))
        self.assertEqual(set(current), set(ofboot))
        self.assertEqual(
            {path for path in current if current[path] != ofboot[path]},
            {"kextload_main.h"},
        )
        self.assertEqual(
            {path for path in current if current[path] != release[path]},
            {
                "bootcaches.plist",
                "kext_tools.xcodeproj/project.pbxproj",
                "kextcache_main.c",
                "kextload_main.h",
            },
        )

    def test_snow_boot_cache_policy_has_ofbooter_and_ppc_mkext2(self):
        with (KEXT / "bootcaches.plist").open("rb") as stream:
            plist = plistlib.load(stream)

        booters = plist["BooterPaths"]
        self.assertEqual(
            booters["OFBooter"],
            "/System/Library/CoreServices/BootX",
        )
        self.assertEqual(
            booters["EFIBooter"],
            "/System/Library/CoreServices/boot.efi",
        )

        mkext2 = plist["PostBootPaths"]["MKext2"]
        self.assertEqual(mkext2["Archs"], ["ppc", "i386", "x86_64"])
        self.assertEqual(
            mkext2["Path"],
            "/System/Library/Caches/com.apple.kext.caches/Startup/Extensions.mkext",
        )

    def test_prior_kext_tools_ppc_restoration_is_preserved(self):
        main = (KEXT / "kextcache_main.c").read_text(encoding="latin-1")
        project = (
            KEXT / "kext_tools.xcodeproj/project.pbxproj"
        ).read_text(encoding="latin-1")
        self.assertIn("CPU_TYPE_POWERPC", main)
        self.assertIn('addArchForName(toolArgs, "ppc");', main)
        self.assertIn("CPU_TYPE_POWERPC64", main)
        self.assertIn('addArchForName(toolArgs, "ppc64");', main)
        self.assertEqual(
            project.count(
                'VALID_ARCHS = "ppc ppc64 armv6 i386 x86_64";'
            ),
            3,
        )

    def test_snow_bless_and_iokituser_retain_bootx_contract(self):
        postamble = (
            BOOTX / "bootx.tproj/Makefile.postamble"
        ).read_text(encoding="latin-1")
        preamble = (
            BOOTX / "bootx.tproj/Makefile.preamble"
        ).read_text(encoding="latin-1")
        macho = (
            BOOTX / "bootx.tproj/sl.subproj/macho.c"
        ).read_text(encoding="latin-1")
        bless = (BLESS / "README.BOOTING").read_text(encoding="latin-1")
        iokit = (
            IOKITUSER / "pwr_mgt.subproj/IOPMEnergyPrefs.c"
        ).read_text(encoding="latin-1")

        self.assertIn("INCLUDED_ARCHS=ppc", preamble)
        self.assertIn("/usr/standalone/ppc/bootx.bootinfo", postamble)
        self.assertIn("/usr/standalone/ppc/bootx.xcoff", postamble)
        self.assertIn("CPU_TYPE_POWERPC", macho)
        self.assertNotIn("CPU_TYPE_POWERPC64", macho)
        self.assertIn("/usr/standalone/ppc/bootx.bootinfo", bless)
        self.assertIn("/System/Library/CoreServices/BootX", iokit)


if __name__ == "__main__":
    unittest.main()
