"""Guard restoration of Snow XNU's retained System6.0 PPC compatibility set."""

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTIVE = ROOT / "src/powerpc/xnu-1504.15.3"
SNOW = ROOT / "src/releases/10.6.8/xnu-1504.15.3"
LEOPARD = ROOT / "src/releases/10.5/xnu-1228.15.4"


class XnuSystem60PpcRestoreTests(unittest.TestCase):
    def test_snow_architecture_drop_gate_is_restored_only_in_active_tree(self):
        active = (ACTIVE / "config/Makefile").read_text(encoding="latin-1")
        snow = (SNOW / "config/Makefile").read_text(encoding="latin-1")
        leopard = (LEOPARD / "config/Makefile").read_text(encoding="latin-1")

        self.assertIn(
            "else ifeq ($(ARCH_CONFIG),PPC)\nSUPPORT_SYSTEM60_KEXT\t= 1",
            active,
        )
        self.assertNotIn(
            "else ifeq ($(ARCH_CONFIG),PPC)\nSUPPORT_SYSTEM60_KEXT\t= 1",
            snow,
        )

        # Leopard built the compatibility symbol set without an architecture
        # exclusion; Snow introduced the i386/ARM-only gate after PPC was
        # dropped while retaining PPC-specific export material.
        self.assertIn("SYMBOL_COMPONENT_LIST =\t\\\n        System6.0", leopard)
        self.assertNotIn("SUPPORT_SYSTEM60_KEXT", leopard)
        self.assertIn("SUPPORT_SYSTEM60_KEXT\t= 0", snow)

    def test_retained_snow_ppc_exports_cover_canonical_legacy_consumers(self):
        common = (ACTIVE / "config/System6.0.exports").read_text(
            encoding="latin-1"
        )
        ppc = (ACTIVE / "config/System6.0.ppc.exports").read_text(
            encoding="latin-1"
        )

        for symbol in (
            "_PE_read_write_time_of_day",
            "_PE_write_IIC",
        ):
            self.assertIn(symbol, ppc)
        self.assertIn("_pmap_find_phys", common)

        info = (
            ACTIVE
            / "config/System.kext/PlugIns/System6.0.kext/Info.plist"
        ).read_text(encoding="latin-1")
        self.assertIn("<string>com.apple.kernel.6.0</string>", info)

    def test_existing_powerpc_sources_require_the_retained_compatibility_set(self):
        cuda = (
            ROOT
            / "src/powerpc/AppleCuda-110.0.2/AppleCuda.pbproj/project.pbxproj"
        ).read_text(encoding="latin-1")
        macrisc = (
            ROOT / "src/powerpc/AppleMacRiscPCI-3.4/AppleDART.cpp"
        ).read_text(encoding="latin-1")
        pmu = (
            ROOT
            / "historical/reconstructions/ApplePMU-snow-adapter/pmu.cpp"
        ).read_text(encoding="latin-1")

        self.assertIn("<key>com.apple.kernel.6.0</key>", cuda)
        self.assertIn("pmap_find_phys", macrisc)
        self.assertIn("PE_read_write_time_of_day =", pmu)

    def test_patch_is_bounded_to_active_powerpc_xnu(self):
        patch = (
            ROOT / "patches/xnu-1504.15.3-system60-ppc-restore.patch"
        ).read_text(encoding="utf-8")

        self.assertIn(
            "a/src/powerpc/xnu-1504.15.3/config/Makefile",
            patch,
        )
        self.assertIn(
            "b/src/powerpc/xnu-1504.15.3/config/Makefile",
            patch,
        )
        self.assertNotIn("src/releases/10.6.8", patch)


if __name__ == "__main__":
    unittest.main()
