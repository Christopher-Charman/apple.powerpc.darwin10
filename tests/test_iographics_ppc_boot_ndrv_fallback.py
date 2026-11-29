"""Source-only guard for the IOGraphics PowerPC boot-NDRV OF fallback."""

import difflib
import hashlib
import json
import os
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
RELATIVE = Path("IOGraphics-392.1/IONDRVSupport/IONDRVFramebuffer.cpp")
UPSTREAM = ROOT / "src/releases/10.6.8" / RELATIVE
WORKING = ROOT / "src/powerpc" / RELATIVE
BOOT_FB = ROOT / "src/powerpc/IOGraphics-392.1/IOGraphicsFamily/IOBootFramebuffer.cpp"
PATCH = ROOT / "patches/IOGraphics-392.1-ppc-boot-ndrv-of-fallback.patch"
MANIFEST = ROOT / "patches/IOGraphics-392.1-ppc-boot-ndrv-of-fallback.json"

INSERTION_POINT = """    }
    while (false);

    if (inst && !result)
        inst->release();

    return (result);
}

void IOBootNDRV::free( void )
"""

FALLBACK = """    }
    while (false);

#if __ppc__
    // Preserve the Open Firmware boot-display path used by Leopard and
    // the initial Snow Leopard IOGraphics source when no device-memory
    // range describes the console framebuffer.
    if (inst && !result)
    do
    {
        UInt32 address;
        UInt32 rowBytes;
        UInt32 width;
        UInt32 height;
        UInt32 depth;
        OSData * data;

        if (!getUInt32Property(regEntry, "address", &address))
            break;
        if (!getUInt32Property(regEntry, "linebytes", &rowBytes))
            break;
        if (!getUInt32Property(regEntry, "width", &width))
            break;
        if (!getUInt32Property(regEntry, "height", &height))
            break;
        if (!getUInt32Property(regEntry, "depth", &depth))
            break;

        if ((data = OSDynamicCast(OSData, regEntry->getProperty("display-type")))
          && data->isEqualTo("NONE", 4 /* strlen("NONE") */))
            break;

        IODeviceMemory * mem = IODeviceMemory::withRange(
                                    (IOPhysicalAddress) address,
                                    (IOPhysicalLength) rowBytes * height);
        if (!mem)
            break;

        inst->fVRAMDesc      = mem;
        inst->fRowBytes      = rowBytes;
        inst->fWidth         = width;
        inst->fHeight        = height;
        inst->fBitsPerPixel  = depth;
        result = inst;
    }
    while (false);
#endif

    if (inst && !result)
        inst->release();

    return (result);
}

void IOBootNDRV::free( void )
"""


class IOGraphicsBootNDRVPowerPCTests(unittest.TestCase):
    def test_pristine_identity_and_exact_delta(self):
        pristine = UPSTREAM.read_bytes()
        working = WORKING.read_bytes()
        blob = b"blob " + str(len(pristine)).encode() + b"\0" + pristine
        self.assertEqual(
            hashlib.sha1(blob).hexdigest(),
            "eee2940f9aeca8ab36dfafee483a18a58e7a6566",
        )

        upstream = pristine.decode()
        expected = upstream.replace(INSERTION_POINT, FALLBACK, 1)
        self.assertEqual(upstream.count(INSERTION_POINT), 1)
        self.assertEqual(working.decode(), expected)

        expected_patch = "".join(
            difflib.unified_diff(
                upstream.splitlines(keepends=True),
                expected.splitlines(keepends=True),
                fromfile="a/src/powerpc/" + str(RELATIVE),
                tofile="b/src/powerpc/" + str(RELATIVE),
            )
        )
        self.assertEqual(PATCH.read_text(), expected_patch)

        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(
            manifest["source_tree_sha"],
            "ed07eb1e310d0f0a2ac01946619e0590e37ce60d",
        )
        self.assertEqual(
            manifest["upstream_commit"],
            "2e341c2cee640a8a684c3593035193b17ddbbbb1",
        )
        self.assertEqual(manifest["predecessor_tag"], "IOGraphics-330")
        self.assertEqual(
            manifest["predecessor_commit"],
            "3eb595d943a208df85ba39aea3589c3e2692e085",
        )

    def test_ppc_of_fallback_preserves_new_descriptor_path(self):
        source = WORKING.read_text()
        function = source.split(
            "IONDRV * IOBootNDRV::fromRegistryEntry( IORegistryEntry * regEntry )", 1
        )[1].split("void IOBootNDRV::free( void )", 1)[0]

        modern = "IOSubMemoryDescriptor::withSubRange(mem,"
        fallback = "IODeviceMemory * mem = IODeviceMemory::withRange("
        self.assertIn(modern, function)
        self.assertIn(fallback, function)
        self.assertLess(function.index(modern), function.index("#if __ppc__"))
        self.assertLess(function.index("#if __ppc__"), function.index(fallback))

        for prop in ("address", "linebytes", "width", "height", "depth"):
            self.assertIn(
                'getUInt32Property(regEntry, "' + prop + '"',
                function,
            )
        self.assertIn('regEntry->getProperty("display-type")', function)
        self.assertIn('data->isEqualTo("NONE", 4', function)
        self.assertIn("inst->fVRAMDesc      = mem;", function)

        boot_fb = BOOT_FB.read_text()
        self.assertIn(
            "IODeviceMemory::withRange(bootDisplay.v_baseAddr, bytes)",
            boot_fb,
        )


if __name__ == "__main__":
    unittest.main()
