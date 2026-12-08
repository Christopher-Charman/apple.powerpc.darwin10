"""Static source audit for Apple's unchanged ppp-412.5 PowerPC path."""
import json,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/ppp-412.5"; RR="src/releases/10.6.8/ppp-412.5"
TREE="1309e94b191fe389aa87077074be1bacbbfab198"
PROJ="ppp.xcodeproj/project.pbxproj"
MANIFEST=ROOT/"patches/ppp-412.5-ppc-source-audit.json"
def g(*a): return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()

class PPP4125PPCAudit(unittest.TestCase):
 def test_exact_release_identity(self):
  self.assertEqual(g("rev-parse","HEAD:"+AR),TREE)
  self.assertEqual(g("rev-parse","HEAD:"+RR),TREE)
  self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")

 def test_desktop_ppc_and_embedded_boundaries_coexist(self):
  s=(ROOT/AR/PROJ).read_text(encoding="latin-1")
  self.assertEqual(s.count('ARCHS_STANDARD_32_64_BIT_PRE_XCODE_3_1 = "x86_64 i386 ppc";'),69)
  self.assertEqual(s.count('ARCHS = "$(ARCHS_STANDARD_32_BIT)";'),24)
  self.assertEqual(s.count("ARCHS = armv6;"),2)
  self.assertEqual(s.count("SDKROOT = iphoneos"),3)
  self.assertEqual(s.count('ARCHS = "$(NATIVE_ARCH)";'),1)

 def test_wrapper_and_powerpc_specific_source_path(self):
  m=(ROOT/AR/"Makefile").read_text(encoding="latin-1")
  u=(ROOT/AR/"Helpers/pppd/utils.c").read_text(encoding="latin-1")
  self.assertIn("GNUSource.make",m)
  self.assertIn('Environment = ARCHFLAGS="$(CFLAGS)"',m)
  self.assertIn("#ifndef __powerpc__",u)
  self.assertIn("On the powerpc, a va_list is an array of 1 structure",u)

 def test_controller_messages_are_network_ordered(self):
  s=(ROOT/AR/"Controller/ppp_socket_server.c").read_text(encoding="latin-1")
  for token in ("ntohs(client->msghdr.m_flags)","ntohl(client->msghdr.m_cookie)",
                "htons(msg->hdr.m_flags)","htonl(msg->hdr.m_cookie)",
                "htonl(stat->s.run.inBytes)","htonl(opt->o_type)"):
   self.assertIn(token,s)

 def test_final_delta_and_pinned_blobs(self):
  expected={
   "Makefile":"1e426f7eb1dba1c7813a87fad4664e48b8095229",
   PROJ:"b8ff6b65f8fc3031bafb2960a155a20bca24b91b",
   "Controller/ppp_manager.c":"0c1ddc60fefa4a69d699d103ebb832f7bb825ab3",
   "PPP_VERSION.h":"d414bcc9298cc639c896df9fc6f3b274de193a7c",
   "Helpers/pppd/utils.c":"cadec800c6fad735548369e6ff03122d432a3221",
   "Controller/ppp_socket_server.c":"d6f42a7a0e453828ea47296a2e768e32c8d9cf8b"
  }
  for p,sha in expected.items(): self.assertEqual(g("rev-parse","HEAD:"+AR+"/"+p),sha,p)
  m=json.loads(MANIFEST.read_text(encoding="utf-8"))
  self.assertEqual(m["upstream_changed_files"],["Controller/ppp_manager.c","PPP_VERSION.h"])
  self.assertTrue(m["architecture_review"]["final_delta_architecture_neutral"])

 def test_manifest_classifies_selective_unchanged_acceptance(self):
  m=json.loads(MANIFEST.read_text(encoding="utf-8"))
  self.assertEqual(m["mutation"],"none")
  self.assertTrue(m["architecture_review"]["preserve_mixed_platform_boundaries"])
  self.assertTrue(m["architecture_review"]["explicit_powerpc_varargs_path"])
  self.assertTrue(m["architecture_review"]["network_order_serialization"])

if __name__=="__main__": unittest.main()
