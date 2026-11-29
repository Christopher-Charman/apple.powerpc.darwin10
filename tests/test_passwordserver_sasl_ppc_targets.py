"""Source-only guard for passwordserver_sasl-159 PPC native-target restoration."""

import difflib
import json
import os
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("PPC_SOURCE_ROOT", Path(__file__).resolve().parents[1]))
RELATIVE = Path("passwordserver_sasl-159/sasl.xcodeproj/project.pbxproj")
PRISTINE = ROOT / "src/releases/10.6.8" / RELATIVE
WORKING = ROOT / "src/powerpc" / RELATIVE
PATCH = ROOT / "patches/passwordserver_sasl-159-ppc-native-targets.patch"
MANIFEST = ROOT / "patches/passwordserver_sasl-159-ppc-native-targets.json"

NATIVE_ACTUAL = '\t\t\t\tARCHS = "$(NATIVE_ARCH_ACTUAL)";'
NATIVE = '\t\t\t\tARCHS = "$(NATIVE_ARCH)";'
PPC = "\t\t\t\tARCHS = ppc;"

EXPLICIT_CONFIGS = (
    "B062B4B40D9C55E200C883E4",
    "B062B4B50D9C55E200C883E4",
    "B062B4B60D9C55E200C883E4",
    "B062B52B0D9C55E200C883E4",
    "B062B52C0D9C55E200C883E4",
    "B062B52D0D9C55E200C883E4",
    "B062B5390D9C55E200C883E4",
    "B062B53A0D9C55E200C883E4",
    "B062B53B0D9C55E200C883E4",
    "B062B5590D9C55E200C883E4",
    "B062B55A0D9C55E200C883E4",
    "B062B55B0D9C55E200C883E4",
    "B062B5660D9C55E200C883E4",
    "B062B5670D9C55E200C883E4",
    "B062B5680D9C55E200C883E4",
    "B062B5760D9C55E200C883E4",
    "B062B5770D9C55E200C883E4",
    "B062B5780D9C55E200C883E4",
)

INHERITED_CONFIGS = (
    # libsasl2
    "B062B4400D9C55E100C883E4",
    "B062B4410D9C55E100C883E4",
    "B062B4420D9C55E100C883E4",
    # plugin_anonymous
    "B062B4810D9C55E200C883E4",
    "B062B4820D9C55E200C883E4",
    "B062B4830D9C55E200C883E4",
    # plugin_cram
    "B062B4920D9C55E200C883E4",
    "B062B4930D9C55E200C883E4",
    "B062B4940D9C55E200C883E4",
    # plugin_digest
    "B062B4A30D9C55E200C883E4",
    "B062B4A40D9C55E200C883E4",
    "B062B4A50D9C55E200C883E4",
    # plugin_login
    "B062B4D50D9C55E200C883E4",
    "B062B4D60D9C55E200C883E4",
    "B062B4D70D9C55E200C883E4",
    # plugin_mysql
    "B062B4E60D9C55E200C883E4",
    "B062B4E70D9C55E200C883E4",
    "B062B4E80D9C55E200C883E4",
    # plugin_ntlm
    "B062B4F60D9C55E200C883E4",
    "B062B4F70D9C55E200C883E4",
    "B062B4F80D9C55E200C883E4",
    # plugin_otp
    "B062B5080D9C55E200C883E4",
    "B062B5090D9C55E200C883E4",
    "B062B50A0D9C55E200C883E4",
    # plugin_plain
    "B062B5190D9C55E200C883E4",
    "B062B51A0D9C55E200C883E4",
    "B062B51B0D9C55E200C883E4",
)


def config_block(text, config_id):
    return text.split(config_id, 1)[1].split("\t\t};", 1)[0]


class PasswordServerSASLPPCTargetTests(unittest.TestCase):
    def test_exact_pristine_project_delta(self):
        pristine = PRISTINE.read_text()
        working = WORKING.read_text()

        self.assertEqual(pristine.count(NATIVE_ACTUAL), 3)
        self.assertEqual(pristine.count(NATIVE), 15)
        expected_working = pristine.replace(NATIVE_ACTUAL, PPC).replace(NATIVE, PPC)
        self.assertEqual(working, expected_working)

        expected_patch = "".join(
            difflib.unified_diff(
                pristine.splitlines(keepends=True),
                working.splitlines(keepends=True),
                fromfile="a/src/powerpc/" + str(RELATIVE),
                tofile="b/src/powerpc/" + str(RELATIVE),
            )
        )
        self.assertEqual(PATCH.read_text(), expected_patch)

    def test_only_explicit_native_targets_are_bound_to_ppc(self):
        project = WORKING.read_text()

        self.assertNotIn("NATIVE_ARCH_ACTUAL", project)
        self.assertNotIn('ARCHS = "$(NATIVE_ARCH)";', project)
        for config_id in EXPLICIT_CONFIGS:
            self.assertIn(PPC, config_block(project, config_id))

        for config_id in INHERITED_CONFIGS:
            block = config_block(project, config_id)
            self.assertNotIn("ARCHS =", block)

    def test_all_aggregate_reaches_the_affected_runtime_targets(self):
        project = WORKING.read_text()

        self.assertIn(
            "target = B062B3DB0D9C55E100C883E4 /* KerberosTargets */;",
            project,
        )
        self.assertIn(
            "target = B062B3E60D9C55E100C883E4 /* SecondaryTargets */;",
            project,
        )
        self.assertIn(
            "target = B062B3FF0D9C55E100C883E4 /* TertiaryTargets */;",
            project,
        )
        self.assertIn(
            "target = B062B4A70D9C55E200C883E4 /* plugin_gssapi */;",
            project,
        )
        for name in ("plugin_sasldb", "sasldb", "saslauthd", "saslpasswd2", "sasldblistusers2"):
            self.assertIn("/* " + name + " */", project)

    def test_provenance_is_pinned(self):
        manifest = json.loads(MANIFEST.read_text())
        self.assertEqual(
            manifest["source_tree_sha"],
            "43af0f38c3a822d1b3ae32ca4c121e0d7a58d25c",
        )
        self.assertEqual(
            manifest["upstream_commit"],
            "762e1db212bb51465fab77d39de17c329bc8083b",
        )
        self.assertEqual(
            manifest["donor_commit"],
            "52552d1806aea2eb1e555184cd6ed21dc3a15271",
        )
        self.assertEqual(
            manifest["powerpc_base_commit"],
            "049b7b4737767055b75abc84695770d7315a60bf",
        )


if __name__ == "__main__":
    unittest.main()
