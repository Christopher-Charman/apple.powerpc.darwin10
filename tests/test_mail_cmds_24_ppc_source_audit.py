"""Static source audit for Apple's unchanged mail_cmds-24 PowerPC path."""
import json
import subprocess
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/mail_cmds-24"
RR="src/releases/10.6.8/mail_cmds-24"
TREE="bda0c8c42da67ca67d4003bff8d1202adec784d2"
MANIFEST=ROOT/"patches/mail_cmds-24-ppc-source-audit.json"

def g(*args):
    return subprocess.check_output(["git"]+list(args),cwd=str(ROOT),universal_newlines=True).strip()

class MailCmds24PPCAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse","HEAD:"+RR),TREE)
        self.assertEqual(g("rev-parse","HEAD:"+AR),TREE)
        self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")

    def test_pinned_blobs(self):
        expected={
          "Makefile":"127d0a79dd9b5d66a0db5242191807fd80978df5",
          "mail/Makefile":"bd82ec4651a95bc47bd8b5fcb017e97d0697c90d",
          "mail/aux.c":"f1a621fc4f2bf859d2b90c89154be20818eb905e",
          "mail/cmd1.c":"a1f9d61673189cc1118548120b0ba7737cc6c49c",
          "mail/strlcpy.c":"9de9d32a8950f105a82041856e5df8a9604dd02b",
        }
        for path,sha in expected.items():
            self.assertEqual(g("rev-parse","HEAD:"+AR+"/"+path),sha,path)

    def test_all_subprojects_use_bsdcommon(self):
        top=(ROOT/AR/"Makefile").read_text(encoding="latin-1")
        for name in ("biff","comsat","from","mail","msgs"):
            self.assertIn(name,top)
            s=(ROOT/AR/name/"Makefile").read_text(encoding="latin-1")
            self.assertIn("CoreOS/ReleaseControl/BSDCommon.make",s)
            self.assertNotIn("ARCHS =",s)
            self.assertNotIn("VALID_ARCHS =",s)

    def test_source_has_no_intel_only_selector(self):
        for needle in ("__i386__","__x86_64__","__ppc__"):
            p=subprocess.Popen(
                ["git","grep","-n","-F",needle,"HEAD","--",AR],
                cwd=str(ROOT),stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                universal_newlines=True)
            out,_=p.communicate()
            self.assertEqual(p.returncode,1,out)

    def test_width_sensitive_delta_uses_native_types(self):
        s=(ROOT/AR/"mail/strlcpy.c").read_text(encoding="latin-1")
        c=(ROOT/AR/"mail/cmd1.c").read_text(encoding="latin-1")
        self.assertIn("size_t siz",s)
        self.assertIn("(uintptr_t)dot",c)
        self.assertIn("(uintptr_t)&message[0]",c)

    def test_manifest_classifies_no_mutation(self):
        m=json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(m["mutation"],"none")
        self.assertEqual(m["architecture_review"]["build_system"],"BSDCommon.make")
        self.assertFalse(m["architecture_review"]["component_arch_override"])
        self.assertFalse(m["architecture_review"]["intel_only_source_selector"])

if __name__=="__main__":
    unittest.main()
