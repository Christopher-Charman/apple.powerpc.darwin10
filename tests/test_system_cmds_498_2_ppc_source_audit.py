"""Static source audit for Apple's unchanged system_cmds-498.2 PowerPC paths."""
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AR = ROOT / "src/powerpc/system_cmds-498.2"
RR = ROOT / "src/releases/10.6.8/system_cmds-498.2"
TREE = "6a688063697971a76ec548a7d898d66bba6f5499"
MANIFEST = ROOT / "patches/system_cmds-498.2-ppc-source-audit.json"

SNOW_TAGS = {
    "10.6": "system_cmds-496",
    "10.6.1": "system_cmds-496",
    "10.6.2": "system_cmds-496",
    "10.6.3": "system_cmds-498.0.10",
    "10.6.4": "system_cmds-498.2",
    "10.6.5": "system_cmds-498.2",
    "10.6.6": "system_cmds-498.2",
    "10.6.7": "system_cmds-498.2",
    "10.6.8": "system_cmds-498.2",
}

def g(*args):
    return subprocess.check_output(
        ["git"] + list(args), cwd=str(ROOT), universal_newlines=True
    ).strip()

def release_tag(version):
    data = json.loads((ROOT / "source-releases" / (version + ".json")).read_text())
    matches = [p for p in data["projects"] if p["project"] == "system_cmds"]
    if len(matches) != 1:
        raise AssertionError("expected one system_cmds entry in " + version)
    return matches[0]["tag"]

class SystemCmds4982PPCSourceAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse", "HEAD:src/releases/10.6.8/system_cmds-498.2"), TREE)
        self.assertEqual(g("rev-parse", "HEAD:src/powerpc/system_cmds-498.2"), TREE)
        self.assertEqual(
            g("diff", "--name-only", "HEAD:src/releases/10.6.8/system_cmds-498.2",
              "HEAD:src/powerpc/system_cmds-498.2"),
            "",
        )

    def test_snow_lineage(self):
        for version, expected in SNOW_TAGS.items():
            self.assertEqual(release_tag(version), expected, version)

    def test_all_component_makefiles_inherit_bsdcommon_without_intel_override(self):
        makefiles = sorted(AR.rglob("Makefile"))
        self.assertEqual(len(makefiles), 43)
        for path in makefiles:
            text = path.read_text(encoding="latin-1")
            self.assertIn("CoreOS/ReleaseControl/BSDCommon.make", text, str(path))
            for token in ("VALID_ARCHS", "ARCHS = i386", "ARCHS = x86_64",
                          "-arch i386", "-arch x86_64"):
                self.assertNotIn(token, text, str(path))

        mig = [
            AR / "dp_notify_lib/Makefile",
            AR / "dynamic_pager.tproj/Makefile",
        ]
        for path in mig:
            text = path.read_text(encoding="latin-1")
            self.assertIn("Extra_MIG_Flags = -arch $(firstword $(RC_ARCHS))", text)

    def test_explicit_powerpc_source_paths_remain(self):
        arch = (AR / "arch.tproj/arch.m").read_text(encoding="latin-1")
        self.assertIn('{"ppc", CPU_TYPE_POWERPC}', arch)
        self.assertIn('{"ppc64", CPU_TYPE_POWERPC64}', arch)

        fs = (AR / "fs_usage.tproj/fs_usage.c").read_text(encoding="latin-1")
        self.assertIn("dyld_shared_cache_ppc.map", fs)
        self.assertIn("dyld_shared_cache_ppc64.map", fs)
        self.assertGreaterEqual(fs.count("#ifdef __ppc__"), 2)

        vm = (AR / "vm_stat.tproj/vm_stat.c").read_text(encoding="latin-1")
        self.assertIn("#if defined(__ppc__) /* vm_statistics are still 32-bit on ppc */", vm)

        compat = (AR / "getconf.tproj/_fbsd_compat.h").read_text(encoding="latin-1")
        prog = (AR / "getconf.tproj/progenv.gperf").read_text(encoding="latin-1")
        self.assertIn("#ifdef __ppc__", compat)
        self.assertIn("#define __powerpc__", compat)
        self.assertIn("defined(__powerpc__)", prog)

        latency = (AR / "latency.tproj/latency.c").read_text(encoding="latin-1")
        self.assertIn("#if !defined (__i386__)", latency)
        self.assertIn("set_rtcdec(decrementer_val)", latency)

    def test_login_retains_apple_ppc_exception_state_path(self):
        login = (AR / "login.tproj/login.c").read_text(encoding="latin-1")
        self.assertIn("#if defined(__ppc__)", login)
        self.assertIn("flavor = PPC_THREAD_STATE64;", login)
        self.assertIn("task_set_exception_ports", login)

    def test_leopard_manifest_provides_ppc32_precedent(self):
        plist = (ROOT / "tooling/darwinbuild/plists/9A581.plist").read_text(encoding="latin-1")
        self.assertIn('RC_ARCHS = "ppc i386";', "\n".join(plist.splitlines()[:25]))
        start = plist.index("\t\tsystem_cmds = {")
        end = plist.index("\n\t\t};", start)
        block = plist[start:end]
        self.assertIn("version = 431;", block)
        self.assertNotIn("RC_ARCHS", block)

    def test_manifest_records_unchanged_acceptance(self):
        m = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(m["mutation"], "none")
        self.assertEqual(m["source_tree_sha"], TREE)
        self.assertEqual(m["release_tree_sha"], TREE)
        self.assertTrue(m["architecture_review"]["login_ppc_exception_state_has_leopard_precedent"])
        self.assertTrue(m["architecture_review"]["historical_leopard_ppc32_scope"])

if __name__ == "__main__":
    unittest.main()
