"""Source-only guard for libsecurity_agent-36399 PPC32 target selection."""
import difflib,json,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
AR="src/powerpc/libsecurity_agent-36399"; RR="src/releases/10.6.8/libsecurity_agent-36399"; P="libsecurity_agent.xcodeproj/project.pbxproj"
A=ROOT/AR/P; R=ROOT/RR/P; PATCH=ROOT/"patches/libsecurity_agent-36399-ppc32-targets.patch"; M=ROOT/"patches/libsecurity_agent-36399-ppc32-targets.json"
RT="8e1128e00519c982a54cd19b2043c6518f9f66e0"; RB="99900f2b8d077bf11ad41d908e5662d4840ad3b4"; AT="5a1f93d8cd23dea5ebd38e3f804a34d6b0b1535f"
N=(("C27AD22E0987FCDC001272E0","Development","security_agent_client"),("C27AD22F0987FCDC001272E0","Deployment","security_agent_client"),("C27AD2300987FCDC001272E0","Default","security_agent_client"),("C27AD2320987FCDC001272E0","Development","security_agent_server"),("C27AD2330987FCDC001272E0","Deployment","security_agent_server"),("C27AD2340987FCDC001272E0","Default","security_agent_server"),("C27AD2360987FCDC001272E0","Development","security_agent_server"),("C27AD2370987FCDC001272E0","Deployment","security_agent_server"),("C27AD2380987FCDC001272E0","Default","security_agent_server"),("C27AD23A0987FCDC001272E0","Development","security_agent_client"),("C27AD23B0987FCDC001272E0","Deployment","security_agent_client"),("C27AD23C0987FCDC001272E0","Default","security_agent_client"))
B=(("C27AD22A0987FCDC001272E0","Development"),("C27AD22B0987FCDC001272E0","Deployment"),("C27AD22C0987FCDC001272E0","Default"),("C27AD23E0987FCDC001272E0","Development"),("C27AD23F0987FCDC001272E0","Deployment"),("C27AD2400987FCDC001272E0","Default"),("C27AD2460987FCDC001272E0","Development"),("C27AD2470987FCDC001272E0","Deployment"),("C27AD2480987FCDC001272E0","Default"))
def g(*a): return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True).strip()
def blk(s,i,n): x=s.index("\t\t"+i+" /* "+n+" */ = {"); y=s.index("\n\t\t};",x); return s[x:y]
def blobs(t):
 o={}
 for l in g("ls-tree","-r",t).splitlines():
  m,p=l.split("\t",1); mode,k,sha=m.split()
  if k=="blob": o[p]=(mode,sha)
 return o
class T(unittest.TestCase):
 def test_identity(self):
  self.assertEqual(g("rev-parse","HEAD:"+RR),RT); self.assertEqual(g("rev-parse","HEAD:"+RR+"/"+P),RB); self.assertEqual(g("rev-parse","HEAD:"+AR),AT); self.assertEqual(json.loads(M.read_text())["active_tree_sha"],AT)
 def test_delta(self):
  r=R.read_text(encoding="latin-1"); a=A.read_text(encoding="latin-1"); e=r
  for i,n,p in N:
   old=blk(e,i,n); new=old.replace("\t\t\tbuildSettings = {\n","\t\t\tbuildSettings = {\n\t\t\t\tARCHS = ppc;\n",1).replace("\t\t\t\tPRODUCT_NAME = "+p+";","\t\t\t\tPRODUCT_NAME = "+p+";\n\t\t\t\tVALID_ARCHS = ppc;",1); e=e.replace(old,new,1)
  self.assertEqual(a,e); p="".join(difflib.unified_diff(r.splitlines(keepends=True),a.splitlines(keepends=True),fromfile="a/"+AR+"/"+P,tofile="b/"+AR+"/"+P)); self.assertEqual(PATCH.read_text(),p)
 def test_boundaries(self):
  s=A.read_text(encoding="latin-1")
  for i,n,p in N:
   q=blk(s,i,n); self.assertEqual(q.splitlines().count("\t\t\t\tARCHS = ppc;"),1); self.assertEqual(q.splitlines().count("\t\t\t\tVALID_ARCHS = ppc;"),1)
  for i,n in B:
   q=blk(s,i,n); self.assertNotIn("ARCHS =",q); self.assertNotIn("VALID_ARCHS =",q)
 def test_project_only(self):
  a=blobs("HEAD:"+AR); r=blobs("HEAD:"+RR); self.assertEqual(set(a),set(r)); self.assertEqual({p for p in a if a[p]!=r[p]},{P})
if __name__=="__main__": unittest.main()
