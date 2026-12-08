"""Static source audit for Apple's unchanged network_cmds-329.2.2 PowerPC path."""
import json
import subprocess
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/network_cmds-329.2.2"
RR="src/releases/10.6.8/network_cmds-329.2.2"
TREE="36623dbdff6963ece6defcc0e2b4e3b537f48a7e"
PROJ="network_cmds.xcodeproj/project.pbxproj"
MANIFEST=ROOT/"patches/network_cmds-329.2.2-ppc-source-audit.json"

def g(*args):
    return subprocess.check_output(["git"]+list(args),cwd=str(ROOT),universal_newlines=True).strip()

class NetworkCmds32922PPCAudit(unittest.TestCase):
    def test_exact_release_identity(self):
        self.assertEqual(g("rev-parse","HEAD:"+RR),TREE)
        self.assertEqual(g("rev-parse","HEAD:"+AR),TREE)
        self.assertEqual(g("diff","--name-only","HEAD:"+RR,"HEAD:"+AR),"")

    def test_pinned_final_snow_blobs(self):
        expected={
          PROJ:"ccf6127126a1f1d22cb71052b48fdc280ba0a67d",
          "netstat.tproj/if.c":"881e8aedb4d8b5fb1c80e41c1bcd12330141519a",
          "netstat.tproj/main.c":"c30de8223c03927172abcaf8d169b055515fa160",
          "ping.tproj/ping.c":"b0a8f0d877b9dddc6cdc53c933f207876dcec67b",
        }
        for p,sha in expected.items():
            self.assertEqual(g("rev-parse","HEAD:"+AR+"/"+p),sha,p)

    def test_project_has_no_architecture_exclusion(self):
        p=(ROOT/AR/PROJ).read_text(encoding="latin-1")
        self.assertNotIn("ARCHS = (",p)
        self.assertNotIn("VALID_ARCHS",p)
        for name in (
            "alias","arp","ifconfig","ip6conf","ip6fw","ipfw","kdumpd","natd",
            "ndp","netstat","ping","ping6","rarpd","route","rtadvd","rtsol",
            "spray","traceroute","traceroute6"):
            self.assertIn('/* '+name+' */',p)

    def test_source_has_no_cpu_family_selector(self):
        for needle in ("__i386__","__x86_64__","__ppc__","powerpc"):
            p=subprocess.Popen(
                ["git","grep","-n","-F",needle,"HEAD","--",AR],
                cwd=str(ROOT),stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                universal_newlines=True)
            out,_=p.communicate()
            self.assertEqual(p.returncode,1,out)

    def test_network_representation_is_explicit(self):
        ping=(ROOT/AR/"ping.tproj/ping.c").read_text(encoding="latin-1")
        ping6=(ROOT/AR/"ping6.tproj/ping6.c").read_text(encoding="latin-1")
        rarpd=(ROOT/AR/"rarpd.tproj/rarpd.c").read_text(encoding="latin-1")
        rtadvd=(ROOT/AR/"rtadvd.tproj/config.c").read_text(encoding="latin-1")
        self.assertIn("tv32.tv32_sec = htonl(now.tv_sec);",ping)
        self.assertIn("tv32->tv32_sec = htonl(tv.tv_sec);",ping6)
        self.assertIn("ep->ether_type = htons(ETHERTYPE_REVARP);",rarpd)
        self.assertIn("ra->nd_ra_router_lifetime = htons(rainfo->lifetime);",rtadvd)
        self.assertIn("ra->nd_ra_reachable = htonl(rainfo->reachabletime);",rtadvd)

    def test_manifest_records_final_delta_as_architecture_neutral(self):
        m=json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(m["mutation"],"none")
        self.assertEqual(m["upstream_commit_count"],1)
        self.assertEqual(len(m["upstream_changed_files"]),4)
        self.assertEqual(m["architecture_review"]["native_target_count"],19)
        self.assertFalse(m["architecture_review"]["component_arch_override"])
        self.assertFalse(m["architecture_review"]["final_delta_changes_architecture_policy"])

if __name__=="__main__":
    unittest.main()
