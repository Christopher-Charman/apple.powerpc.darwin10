"""Regression guard for non-active AppleOnboardAudio Onyx/Toonie reconstructions."""

import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACTIVE = ROOT / "src/powerpc/AppleOnboardAudio-258.3.1"
RECON = ROOT / "historical/reconstructions/AppleOnboardAudio-258.3.1"
ONYX = RECON / "OpenOnyx"
TOONIE = RECON / "AppleToonieAudio"
MANIFEST = RECON / "reconstruction-manifest.json"
PROJECT = ACTIVE / "AppleOnboardAudio.xcodeproj/project.pbxproj"
GATE = ROOT / "tools/native-aoa-missing-codecs-ppc-build.sh"


def git_blob_sha(path):
    data = path.read_bytes()
    header = ("blob %d" % len(data)).encode("ascii") + bytes([0])
    return hashlib.sha1(header + data).hexdigest()


class MissingCodecReconstructionTests(unittest.TestCase):
    def test_active_apple_stubs_remain_unpromoted(self):
        onyx_cpp = ACTIVE / "AppleOnboardAudio/AppleOnyxAudio/AppleOnyxAudio.cpp"
        onyx_h = ACTIVE / "AppleOnboardAudio/AppleOnyxAudio/AppleOnyxAudio.h"
        toonie_cpp = ACTIVE / "AppleOnboardAudio/AppleToonieAudio/AppleToonieAudio.cpp"
        toonie_h = ACTIVE / "AppleOnboardAudio/AppleToonieAudio/AppleToonieAudio.h"
        for path in (onyx_cpp, onyx_h, toonie_cpp, toonie_h):
            text = path.read_text(encoding="latin-1")
            self.assertLess(len(text), 1000, path)
        self.assertNotIn("OSDefineMetaClassAndStructors", onyx_cpp.read_text(encoding="latin-1"))
        self.assertNotIn("OSDefineMetaClassAndStructors", toonie_cpp.read_text(encoding="latin-1"))

    def test_openonyx_is_pinned_and_matches_apple_personality_contract(self):
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        donor = manifest["openonyx"]
        self.assertEqual(donor["source_commit"], "3b611607d1e5c73b8edfa289408c987d635691af")
        self.assertEqual(donor["deviation"], "D94")
        self.assertEqual(donor["required_source_gap_evidence"], ["D90", "D93"])
        self.assertEqual(donor["blobs"]["OpenOnyx.cpp"], "5906b77cf47a6bb5d3a567f2151058291ab89b80")
        for name in ("OpenOnyx.cpp", "OpenOnyx.h", "OpenOnyx_info.c", "Info.plist", "Makefile", "LICENSE"):
            path = ONYX / name
            self.assertTrue(path.is_file(), name)
            self.assertEqual(git_blob_sha(path), donor["blobs"][name], name)
        cpp = (ONYX / "OpenOnyx.cpp").read_text(encoding="utf-8")
        info = (ONYX / "Info.plist").read_text(encoding="utf-8")
        project = PROJECT.read_text(encoding="latin-1")
        self.assertIn("writeCodecRegister(kCodec_PCM3052", cpp)
        self.assertIn("<string>io.github.nyg.driver.OpenOnyx</string>", info)
        self.assertIn("<string>OpenOnyx</string>", info)
        self.assertIn("<string>OpenOnyxAudio</string>", info)
        self.assertNotIn("com.apple.driver.AppleOnyxAudio", info)
        for token in (
            "<string>Onyx</string>",
            "<key>LoadOnyx</key>",
            "<string>AppleOnboardAudio</string>",
            "<integer>18</integer>",
            "<integer>20</integer>",
        ):
            self.assertIn(token, info)
            self.assertIn(token, project)

    def test_openonyx_closes_against_accepted_platform_api(self):
        cpp = (ONYX / "OpenOnyx.cpp").read_text(encoding="utf-8")
        header = (ONYX / "OpenOnyx.h").read_text(encoding="utf-8")
        platform = (ACTIVE / "AppleOnboardAudio/PlatformInterface.h").read_text(encoding="latin-1")
        support = (ACTIVE / "AppleOnboardAudio/PlatformInterfaceSupportCommon.h").read_text(encoding="latin-1")
        userclient = (ACTIVE / "AppleOnboardAudio/AppleOnboardAudioUserClient.h").read_text(encoding="latin-1")

        self.assertIn("public AudioHardwareObjectInterface", header)
        self.assertIn("mPlatformInterface->writeCodecRegister", cpp)
        self.assertIn("mPlatformInterface->setCodecReset", cpp)
        self.assertIn("writeCodecRegister", platform)
        self.assertIn("setCodecReset", platform)
        self.assertIn("kCodec_PCM3052", userclient)
        for token in ("kCODEC_RESET_Analog", "kGPIO_Reset", "kGPIO_Run"):
            self.assertIn(token, support)

    def test_toonie_candidate_uses_only_demonstrated_hardware_surface(self):
        cpp = (TOONIE / "AppleToonieAudio.cpp").read_text(encoding="utf-8")
        header = (TOONIE / "AppleToonieAudio.h").read_text(encoding="utf-8")
        self.assertIn("OSDefineMetaClassAndStructors(AppleToonieAudio", cpp)
        self.assertIn("public AudioHardwareObjectInterface", header)
        self.assertIn("mAudioDeviceProvider = provider;", cpp)
        self.assertIn("provider->open(this, kFamilyOption_OpenMultiple)", cpp)
        self.assertIn("provider->close(this);", cpp)
        self.assertIn("bool AppleToonieAudio::hasHardwareVolume()", cpp)
        self.assertIn("return false;", cpp)
        for rate in ("32000", "44100", "48000", "88200", "96000"):
            self.assertIn("case " + rate + ":", cpp)
        self.assertIn("16 == sampleDepth || 24 == sampleDepth", cpp)
        self.assertIn("outState->registerCacheSize = 0;", cpp)
        self.assertIn("return kCodec_Unknown;", cpp)
        for forbidden in (
            "readCodecRegister(",
            "writeCodecRegister(",
            "setCodecReset(",
            "kCodec_PCM3052",
            "aoa_codec",
            "#include <linux/",
        ):
            self.assertNotIn(forbidden, cpp)

    def test_toonie_evidence_and_canonical_personality_are_locked(self):
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        evidence = manifest["toonie"]["behavioral_evidence"]
        self.assertEqual(evidence["repository"], "torvalds/linux")
        self.assertEqual(evidence["ref"], "v2.6.32")
        self.assertEqual(evidence["blob"], "f13827e17562959d178d92edd76db44e545b84bc")
        self.assertIn("not copied", evidence["use"])
        project = PROJECT.read_text(encoding="latin-1")
        for token in (
            "<string>Toonie</string>",
            "<key>LoadToonie</key>",
            "<integer>50</integer>",
            "<key>SoftwareInputGain</key>",
            "<false/>",
        ):
            self.assertIn(token, project)

    def test_native_gate_is_build_only(self):
        gate = GATE.read_text(encoding="utf-8")
        self.assertIn("NATIVE_AOA_MISSING_CODECS_PPC_BUILD", gate)
        self.assertIn("-target AppleToonieAudio", gate)
        self.assertIn("OpenOnyx", gate)
        self.assertIn("ARCHS=ppc", gate)
        for forbidden in ("kextload", "kextutil", "kmutil", "loadKext"):
            self.assertNotIn(forbidden, gate)


    def test_native_gate_qualifies_both_candidates_without_loading(self):
        gate = GATE.read_text(encoding="utf-8")
        for token in (
            '[ "$(uname -s)" = Darwin ]',
            "Darwin 10 required",
            "PowerPC host required",
            "xcodebuild",
            "make",
            "gcc-4.0",
            "g++-4.0",
            "-target AppleToonieAudio",
            "ARCHS=ppc",
            "VALID_ARCHS=ppc",
            "MACOSX_DEPLOYMENT_TARGET=10.6",
            "OBJROOT=",
            "SYMROOT=",
            'make -C "$onyx"',
            'AOA_HEADERS="$active/AppleOnboardAudio"',
            "file",
            "lipo",
            "otool",
            "nm",
            "shasum",
            "load_test=not_performed",
            "hardware_runtime=not_performed",
        ):
            self.assertIn(token, gate)
        for forbidden in ("kextload", "kextutil", "kmutil", "loadKext"):
            self.assertNotIn(forbidden, gate)


if __name__ == "__main__":
    unittest.main()
