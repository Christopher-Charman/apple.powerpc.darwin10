"""Cumulative source guard for libsecurity_sd_cspdl-35752 PPC32 target selection."""

import difflib, json, plistlib, subprocess, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
ACTIVE_ROOT="src/powerpc/libsecurity_sd_cspdl-35752"; RELEASE_ROOT="src/releases/10.6.8/libsecurity_sd_cspdl-35752"
PROJECT="libsecurity_sd_cspdl.xcodeproj/project.pbxproj"; SOURCE="lib/SDDLSession.cpp"
ACTIVE=ROOT/ACTIVE_ROOT/PROJECT; RELEASE=ROOT/RELEASE_ROOT/PROJECT
PATCH=ROOT/"patches/libsecurity_sd_cspdl-35752-ppc32-targets.patch"; MANIFEST=ROOT/"patches/libsecurity_sd_cspdl-35752-ppc32-targets.json"
RELEASE_TREE="e6293f06b9e250ce15540635e760b94c2e80d7dd"; ACTIVE_TREE="9cd8f8d57fa33612ee2e115321cae916ca71765d"
RELEASE_PROJECT="ecc56e5d30f573e6959e117b2cbed29c5e94497e"; RELEASE_SOURCE="3248a244ba0690fd4eddf995cd4e8e903e11b7f5"; ACTIVE_SOURCE="0dcaf03303f80a3a7c1d269400cbce00a0ebea75"
NATIVE=("C27AD3CF0987FCDF001272E0","C27AD3D00987FCDF001272E0","C27AD3D10987FCDF001272E0","C27AD3D20987FCDF001272E0","C27AD3D30987FCDF001272E0","C27AD3D40987FCDF001272E0","C27AD3D50987FCDF001272E0","C27AD3D70987FCDF001272E0","C27AD3D80987FCDF001272E0","C27AD3D90987FCDF001272E0","C27AD3DA0987FCDF001272E0","C27AD3DB0987FCDF001272E0","C27AD3DC0987FCDF001272E0","C27AD3DD0987FCDF001272E0")
PROJECT_CONFIGS=("C27AD3DF0987FCDF001272E0","C27AD3E00987FCDF001272E0","C27AD3E10987FCDF001272E0","C27AD3E20987FCDF001272E0","C27AD3E30987FCDF001272E0","C27AD3E40987FCDF001272E0","C27AD3E50987FCDF001272E0")
def git(*args): return subprocess.check_output(["git"]+list(args),cwd=str(ROOT),universal_newlines=True).strip()
def blobs(t):
    out={}
    for line in git("ls-tree","-r",t).splitlines():
        meta,path=line.split("\t",1); mode,kind,sha=meta.split()
        if kind=="blob": out[path]=(mode,sha)
    return out
def xml_add_arch(text,ident):
    marker="\t\t<key>"+ident+"</key>\n\t\t<dict>\n"; start=text.index(marker); end=text.index("\n\t\t</dict>",start); block=text[start:end]
    needle="\t\t\t<key>buildSettings</key>\n\t\t\t<dict>\n"; add="\t\t\t\t<key>ARCHS</key>\n\t\t\t\t<string>ppc</string>\n\t\t\t\t<key>VALID_ARCHS</key>\n\t\t\t\t<string>ppc</string>\n"
    if block.count(needle)!=1: raise AssertionError(ident)
    return text[:start]+block.replace(needle,needle+add,1)+text[end:]
class SDCSPDLPPC32Tests(unittest.TestCase):
    def test_identity_and_existing_source_fix(self):
        self.assertEqual(git("rev-parse","HEAD:"+RELEASE_ROOT),RELEASE_TREE); self.assertEqual(git("rev-parse","HEAD:"+RELEASE_ROOT+"/"+PROJECT),RELEASE_PROJECT); self.assertEqual(git("rev-parse","HEAD:"+ACTIVE_ROOT),ACTIVE_TREE)
        self.assertEqual(git("rev-parse","HEAD:"+RELEASE_ROOT+"/"+SOURCE),RELEASE_SOURCE); self.assertEqual(git("rev-parse","HEAD:"+ACTIVE_ROOT+"/"+SOURCE),ACTIVE_SOURCE)
        m=json.loads(MANIFEST.read_text()); self.assertEqual(m["active_tree_sha"],ACTIVE_TREE); self.assertEqual(m["accepted_existing_source_delta"]["active_blob_sha"],ACTIVE_SOURCE)
    def test_exact_xml_project_delta(self):
        r=RELEASE.read_text(encoding="utf-8"); a=ACTIVE.read_text(encoding="utf-8"); e=r
        for ident in NATIVE: e=xml_add_arch(e,ident)
        self.assertEqual(a,e)
        p="".join(difflib.unified_diff(r.splitlines(keepends=True),a.splitlines(keepends=True),fromfile="a/"+ACTIVE_ROOT+"/"+PROJECT,tofile="b/"+ACTIVE_ROOT+"/"+PROJECT)); self.assertEqual(PATCH.read_text(),p)
    def test_plist_native_and_project_boundaries(self):
        p=plistlib.loads(ACTIVE.read_bytes()); o=p["objects"]
        for ident in NATIVE:
            b=o[ident]["buildSettings"]; self.assertEqual(b.get("ARCHS"),"ppc"); self.assertEqual(b.get("VALID_ARCHS"),"ppc")
        for ident in PROJECT_CONFIGS:
            b=o[ident]["buildSettings"]; self.assertNotIn("ARCHS",b); self.assertNotIn("VALID_ARCHS",b)
    def test_only_known_cumulative_paths_differ_from_release(self):
        a=blobs("HEAD:"+ACTIVE_ROOT); r=blobs("HEAD:"+RELEASE_ROOT); self.assertEqual(set(a),set(r)); self.assertEqual({p for p in a if a[p]!=r[p]},{PROJECT,SOURCE})
if __name__=="__main__": unittest.main()
