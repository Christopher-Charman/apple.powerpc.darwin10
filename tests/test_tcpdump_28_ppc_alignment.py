"""Source-only regression for tcpdump-28 PowerPC packet alignment."""

from difflib import unified_diff
from hashlib import sha1
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
ACTIVE = ROOT / "src/powerpc/tcpdump-28/tcpdump"
PRISTINE = ROOT / "src/releases/10.6.8/tcpdump-28/tcpdump/config.h"
PATCH = ROOT / "patches/tcpdump-28-ppc-alignment.patch"
REL = "src/powerpc/tcpdump-28/tcpdump/config.h"
ORIGINAL_SHA = "e8e9bd818569b5f8282402714f6600b024da1173"
INSERTION = (
    "/* PowerPC packet fields can be unaligned; use the safe extractors. */\n"
    "#if defined(__ppc__) || defined(__ppc64__) || defined(__POWERPC__)\n"
    "#define LBL_ALIGN 1\n"
    "#endif\n"
)
ANCHOR = "/* define if unaligned memory accesses fail */\n/* #undef LBL_ALIGN */\n"


def git_blob_sha(data):
    return sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


class TcpdumpPpcAlignmentSourceTest(unittest.TestCase):
    def test_pristine_snapshot_and_exact_patch(self):
        original = PRISTINE.read_bytes()
        active = (ACTIVE / "config.h").read_bytes()
        self.assertEqual(git_blob_sha(original), ORIGINAL_SHA)
        self.assertEqual(original.count(ANCHOR.encode()), 1)
        self.assertEqual(active, original.replace(ANCHOR.encode(), (ANCHOR + INSERTION).encode()))
        diff = "".join(unified_diff(
            original.decode().splitlines(keepends=True),
            active.decode().splitlines(keepends=True),
            fromfile="a/" + REL, tofile="b/" + REL,
        ))
        self.assertEqual(PATCH.read_text(), diff)

    def test_ppc_guard_selects_safe_packet_extractors(self):
        config = (ACTIVE / "config.h").read_text()
        guard = re.search(r"#if ([^\n]+)\n#define LBL_ALIGN 1\n#endif", config)
        self.assertIsNotNone(guard)
        self.assertEqual(set(re.findall(r"defined\(([^)]+)\)", guard.group(1))),
                         {"__ppc__", "__ppc64__", "__POWERPC__"})
        self.assertEqual(config.count("#define LBL_ALIGN 1"), 1)
        self.assertIn("#define HAVE___ATTRIBUTE__ 1", config)
        extract = (ACTIVE / "extract.h").read_text()
        self.assertIn("#ifdef LBL_ALIGN", extract)
        self.assertIn("__attribute__((packed)) unaligned_u_int16_t", extract)
        self.assertIn("__attribute__((packed)) unaligned_u_int32_t", extract)
        self.assertIn("((const unaligned_u_int16_t *)(p))->val", extract)
        self.assertIn("((const unaligned_u_int32_t *)(p))->val", extract)
        self.assertIn("#else /* LBL_ALIGN */", extract)
        self.assertIn("*(const u_int16_t *)(p)", extract)

    def test_corrected_config_reaches_real_packet_reader(self):
        project = (ROOT / "src/powerpc/tcpdump-28/tcpdump.xcodeproj/project.pbxproj").read_text()
        reader = (ACTIVE / "print-ip.c").read_text()
        self.assertIn("HAVE_CONFIG_H,", project)
        self.assertIn("print-ip.c in Sources", project)
        self.assertRegex(reader, r"#ifdef HAVE_CONFIG_H\s*#include \"config.h\"")
        self.assertLess(reader.index('#include "config.h"'), reader.index('#include "extract.h"'))
        self.assertIn("EXTRACT_16BITS(&cp[2])", reader)


if __name__ == "__main__":
    unittest.main()
