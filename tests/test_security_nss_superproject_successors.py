"""Regression guard for SecurityNss superproject successor closure."""

import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "patches/security-nss-superproject-successors.json"

EXPECTED = {
    "SecurityNssAsn1": {
        "gitlink": "a76a5c9b12ceb7f89b14e0c402619f3f6a337a67",
        "project": "libsecurity_asn1",
        "tag": "libsecurity_asn1-36064",
        "active": "src/powerpc/libsecurity_asn1-36064",
    },
    "SecurityNssPkcs12": {
        "gitlink": "3725d4db874f94eaf38d49013e3791f3c6fe265f",
        "project": "libsecurity_pkcs12",
        "tag": "libsecurity_pkcs12-40627",
        "active": "src/powerpc/libsecurity_pkcs12-40627",
    },
    "SecurityNssSmime": {
        "gitlink": "6db8f04ac249d6fd042a5d6c59c98f98bc1f667d",
        "project": "libsecurity_smime",
        "tag": "libsecurity_smime-36873",
        "active": "src/powerpc/libsecurity_smime-36873",
    },
}


def git(*args):
    return subprocess.check_output(["git", *args], cwd=str(ROOT), text=True).strip()


class SecurityNssSuccessorTests(unittest.TestCase):
    def test_superproject_pins_and_release_successors(self):
        release = json.loads((ROOT / "source-releases/10.6.8.json").read_text())
        tags = {p["project"]: p["tag"] for p in release["projects"]}
        for name, item in EXPECTED.items():
            self.assertEqual(
                git("rev-parse", "HEAD:src/apple-darwin-10.6.8/" + name),
                item["gitlink"],
            )
            self.assertEqual(tags[item["project"]], item["tag"])
            self.assertTrue((ROOT / item["active"]).is_dir())

    def test_asn1_retains_ppc32_cpu_contract(self):
        text = (ROOT / "src/powerpc/libsecurity_asn1-36064/lib/prcpucfg.h").read_text()
        self.assertIn("#define IS_BIG_ENDIAN 1", text)
        self.assertIn("#define PR_BYTES_PER_LONG   4L", text)
        self.assertIn("#define PR_ALIGN_OF_POINTER 4L", text)

    def test_pkcs12_retains_historical_target_identity(self):
        text = (ROOT / "src/powerpc/libsecurity_pkcs12-40627/libsecurity_pkcs12.xcodeproj/project.pbxproj").read_text()
        self.assertIn('remoteInfo = "SecurityNssPkcs12 Headers";', text)

    def test_smime_retains_historical_product_identity(self):
        text = (ROOT / "src/powerpc/libsecurity_smime-36873/libsecurity_smime.xcodeproj/project.pbxproj").read_text()
        self.assertIn("productName = libSecurityNssSmime.a;", text)

    def test_no_duplicate_old_generation_is_promoted(self):
        for name, item in EXPECTED.items():
            old_tag = json.loads(MANIFEST.read_text())["mappings"][name]["old_tag"]
            self.assertFalse((ROOT / "src/powerpc" / old_tag).exists())

    def test_manifest_records_successor_resolution(self):
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(manifest["resolution"], "covered_by_10.6.8_release_successor")
        self.assertEqual(manifest["acceptance"]["new_active_components"], 0)
        self.assertFalse(manifest["acceptance"]["old_generations_promoted"])


if __name__ == "__main__":
    unittest.main()
