"""Source-only guard for libsecurity_filedb-36725 PPC32 targets."""
import difflib, json, subprocess, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/libsecurity_filedb-36725"; RR="src/releases/10.6.8/libsecurity_filedb-36725"; P="libsecurity_filedb.xcodeproj/project.pbxproj"
A=ROOT/AR/P; R=ROOT/RR/P
PATCH=ROOT/"patches/libsecurity_filedb-36725-ppc32-targets.patch"; M=ROOT/"patches/libsecurity_filedb-36725-ppc32-targets.json"
RT="d9b4cdc3057802e57ba542ccf45818e4dbc2a7d0"; RB="b4b6b198bc6a5bc9f5321e091cc2eb12ec1f7c7e"; AT="fc42dcba82a5fde96e9d818e1cc5c931119da08f"
N=(("C27AD3590987FCDE001272E0","Development"),("C27AD35A0987FCDE001272E0","Deployment"),("C27AD35B0987FCDE001272E0","Default"),
   ("C27AD35D0987FCDE001272E0","Development"),("C27AD35E0987FCDE001272E0","Deployment"),("C27AD35F0987FCDE001272E0","Default"))
PC=(("C27AD3610987FCDE001272E0","Development"),("C27AD3620987FCDE001272E0","Deployment"),("C27AD3630987FCDE001272E0","Default"))
def g(*a): return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()
def block(s,i,n):
    x=s.index("\t\t"+i+" /* "+n+" */ = {"); return s[x:s.index("\n\t\t};",x)]
def blobs(t):
    out={}
    for line in g("ls-tree","-r",t).splitlines():
        meta,path=line.split("\t",1); mode,kind,sha=meta.split()
        if kind=="blob": out[path]=(mode,sha)
    return out
class FileDBPPC32(unittest.TestCase):
    def test_identity_and_review_record(self):
        self.assertEqual(g("rev-parse","HEAD:"+RR),RT); self.assertEqual(g("rev-parse","HEAD:"+RR+"/"+P),RB); self.assertEqual(g("rev-parse","HEAD:"+AR),AT)
        m=json.loads(M.read_text(encoding="utf-8")); self.assertEqual(m["active_tree_sha"],AT)
        self.assertTrue(m["source_delta_review"]["material_architecture_sensitive_source_reviewed"]); self.assertEqual(m["source_delta_review"]["ppc32_assessment"],"compatible")
    def test_exact_delta(self):
        r=R.read_text(encoding="latin-1"); a=A.read_text(encoding="latin-1"); expected=r
        for i,n in N:
            old=block(expected,i,n); self.assertNotIn("\n\t\t\t\tARCHS =",old); self.assertNotIn("\n\t\t\t\tVALID_ARCHS =",old)
            new=old.replace("\t\t\tbuildSettings = {\n","\t\t\tbuildSettings = {\n\t\t\t\tARCHS = ppc;\n",1)
            new=new.replace("\t\t\t\tPRODUCT_NAME = security_filedb;","\t\t\t\tPRODUCT_NAME = security_filedb;\n\t\t\t\tVALID_ARCHS = ppc;",1)
            expected=expected.replace(old,new,1)
        self.assertEqual(a,expected)
        p="".join(difflib.unified_diff(r.splitlines(keepends=True),a.splitlines(keepends=True),fromfile="a/"+AR+"/"+P,tofile="b/"+AR+"/"+P))
        self.assertEqual(PATCH.read_text(encoding="utf-8"),p); self.assertEqual(len([x for x in p.splitlines() if x.startswith("+") and not x.startswith("+++ ")]),12)
    def test_target_boundaries(self):
        s=A.read_text(encoding="latin-1")
        for i,n in N:
            q=block(s,i,n); self.assertEqual(q.splitlines().count("\t\t\t\tARCHS = ppc;"),1); self.assertEqual(q.splitlines().count("\t\t\t\tVALID_ARCHS = ppc;"),1)
        for i,n in PC:
            q=block(s,i,n); self.assertNotIn("\n\t\t\t\tARCHS =",q); self.assertNotIn("\n\t\t\t\tVALID_ARCHS =",q)
    def test_only_project_blob_changes(self):
        a=blobs("HEAD:"+AR); r=blobs("HEAD:"+RR); self.assertEqual(set(a),set(r)); self.assertEqual({p for p in a if a[p]!=r[p]},{P})
        for p in a:
            if p.endswith((".c",".cc",".cpp",".h",".m",".mm",".s",".S")): self.assertEqual(a[p],r[p],p)
    def test_network_byte_order_semantics_preserved(self):
        s=(ROOT/AR/"lib/AtomicFile.cpp").read_text(encoding="latin-1")
        self.assertIn("uint32 aData = htonl(inData);",s); self.assertIn("#ifdef HOST_LONG_IS_NETWORK_LONG",s); self.assertIn("aBuffer.get()[i] = htonl(inData[i]);",s)
if __name__=="__main__": unittest.main()
