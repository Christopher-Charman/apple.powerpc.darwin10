"""Source/API guard for DACA/Texas-family PPC32 codec targets."""

import difflib, json, subprocess, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
ACTIVE_PATH="src/powerpc/AppleOnboardAudio-258.3.1"; DONOR_PATH="src/releases/10.5.8/AppleOnboardAudio-258.3.1"
ACTIVE=ROOT/ACTIVE_PATH; DONOR=ROOT/DONOR_PATH; PROJECT="AppleOnboardAudio.xcodeproj/project.pbxproj"
SOURCE_GAP_FILES={"AppleOnboardAudio/AppleOnboardAudioUserClient.h","AppleOnboardAudio/AppleDBDMAClip.c"}
I2C=ROOT/"src/powerpc/AppleI2C-400.0.3/PPCI2CInterface.h"; XNU=ROOT/"src/powerpc/xnu-1504.15.3"; KEYLARGO=ROOT/"src/powerpc/AppleKeyLargo-172.3.1"
MANIFEST=ROOT/"patches/AppleOnboardAudio-258.3.1-daca-texas-ppc32.json"
ACCEPTANCE_TREE="a3b1bafb8c40897b55d000857b85aa0c88c8d8f5"; DONOR_TREE="88fd23eb2748bfbdd0899d62fc01358f627c56a7"
PREVIOUS=(
(("D6F778370A26590C0016CDAB","D6F778380A26590C0016CDAB","D6F778390A26590C0016CDAB","D6F7783A0A26590C0016CDAB"),"AppleDBDMAAudio"),
(("D6F7780F0A26590C0016CDAB","D6F778100A26590C0016CDAB","D6F778110A26590C0016CDAB","D6F778120A26590C0016CDAB"),"AudioI2SControl"),
(("D6F7785A0A26590C0016CDAB","D6F7785B0A26590C0016CDAB","D6F7785C0A26590C0016CDAB","D6F7785D0A26590C0016CDAB"),"AudioDeviceTreeUpdater"),
(("D6F7785F0A26590C0016CDAB","D6F778600A26590C0016CDAB","D6F778610A26590C0016CDAB","D6F778620A26590C0016CDAB"),"AppleDallasDriver"),
(("D6F778050A26590C0016CDAB","D6F778060A26590C0016CDAB","D6F778070A26590C0016CDAB","D6F778080A26590C0016CDAB"),"Apple02DBDMAAudio"),
(("D6F778000A26590C0016CDAB","D6F778010A26590C0016CDAB","D6F778020A26590C0016CDAB","D6F778030A26590C0016CDAB"),"libApple02DBDMAAudioFloatLib.a"),
(("D6F778190A26590C0016CDAB","D6F7781A0A26590C0016CDAB","D6F7781B0A26590C0016CDAB","D6F7781C0A26590C0016CDAB"),"AppleScreamerAudio"),
(("D6F7780A0A26590C0016CDAB","D6F7780B0A26590C0016CDAB","D6F7780C0A26590C0016CDAB","D6F7780D0A26590C0016CDAB"),"AppleBurgundyAudio"),)
DACA=("D6F778140A26590C0016CDAB","D6F778150A26590C0016CDAB","D6F778160A26590C0016CDAB","D6F778170A26590C0016CDAB")
TEXAS=("D6F7781E0A26590C0016CDAB","D6F7781F0A26590C0016CDAB","D6F778200A26590C0016CDAB","D6F778210A26590C0016CDAB")
TEXAS2=("D6F778230A26590C0016CDAB","D6F778240A26590C0016CDAB","D6F778250A26590C0016CDAB","D6F778260A26590C0016CDAB")
def go(*a): return subprocess.check_output(["git"]+list(a),cwd=str(ROOT),universal_newlines=True)
def obj(path): return go("rev-parse","HEAD:"+path).strip()
def blobs(path):
 r={}
 for line in go("ls-tree","-r","HEAD:"+path).splitlines():
  meta,name=line.split("\t",1); mode,kind,sha=meta.split()
  if kind=="blob": r[name]=(mode,sha)
 return r
def block(s,ident,label=None):
 marker="\t\t"+ident+" /* "+(label if label else "")
 start=s.index(marker); end=s.index("\n\t\t};",start); return s[start:end]
def add_ppc(s,ids,product):
 for ident in ids:
  start=s.index("\t\t"+ident+" /* "); end=s.index("\n\t\t};",start); b=s[start:end]; needle="\t\t\t\tPRODUCT_NAME = "+product+";"
  if b.count(needle)!=1 or "VALID_ARCHS =" in b: raise AssertionError(ident)
  b=b.replace(needle,needle+"\n\t\t\t\tVALID_ARCHS = ppc;"); s=s[:start]+b+s[end:]
 return s
class DacaTexasTests(unittest.TestCase):
 def test_identity(self):
  m=json.loads(MANIFEST.read_text()); self.assertEqual(m["source_tree_sha"],ACCEPTANCE_TREE); self.assertEqual(obj(DONOR_PATH),DONOR_TREE)
  a,d=blobs(ACTIVE_PATH),blobs(DONOR_PATH); self.assertEqual(set(a),set(d)); self.assertEqual({p for p in a if a[p]!=d[p]},{PROJECT}|SOURCE_GAP_FILES)
  for p in a:
   if p.endswith((".c",".cpp",".h",".s",".S")) and p not in SOURCE_GAP_FILES: self.assertEqual(a[p],d[p],p)
 def test_exact_incremental_patch(self):
  base=(DONOR/PROJECT).read_text(encoding="latin-1")
  for ids,product in PREVIOUS: base=add_ppc(base,ids,product)
  exp=add_ppc(base,DACA,"AppleDACAAudio"); exp=add_ppc(exp,TEXAS,"AppleTexasAudio"); exp=add_ppc(exp,TEXAS2,"AppleTexas2Audio")
  cur=(ACTIVE/PROJECT).read_text(encoding="latin-1")
  for ident in DACA+TEXAS+TEXAS2: self.assertIn("VALID_ARCHS = ppc;",block(cur,ident))
  ep="".join(difflib.unified_diff(base.splitlines(keepends=True),exp.splitlines(keepends=True),fromfile="a/"+ACTIVE_PATH+"/"+PROJECT,tofile="b/"+ACTIVE_PATH+"/"+PROJECT))
  self.assertEqual((ROOT/"patches/AppleOnboardAudio-258.3.1-daca-texas-ppc32.patch").read_text(),ep)
 def test_one_source_audioi2s_dependency_and_bundle_boundary(self):
  p=(ACTIVE/PROJECT).read_text(encoding="latin-1")
  cases=(("AppleDACAAudio","F6AB50530188E72D01CE1665","F6AB50570188E72D01CE1665",DACA),("AppleTexasAudio","F6635A27017C7E0C01CE1665","F6635A2A017C7E0C01CE1665",TEXAS),("AppleTexas2Audio","AD440DB0017FA6A304CE15E3","AD440DB3017FA6A304CE15E3",TEXAS2))
  for name,tid,sid,cfgs in cases:
   tb=block(p,tid); self.assertIn("AudioI2SControl",tb); self.assertIn("<key>com.apple.driver.Apple02Audio</key>",tb); self.assertIn("<key>com.apple.driver.Apple02DBDMAAudio</key>",tb); self.assertIn("<key>com.apple.driver.AudioI2SControl</key>",tb)
   marker="\t\t"+sid+" /* Sources */ = {"; ps=p.index(marker); pe=p.index("\n\t\t};",ps); sb=p[ps:pe]; self.assertEqual(sb.count(" in Sources */"),1)
   for ident in cfgs: self.assertEqual(block(p,ident).count("VALID_ARCHS = ppc;"),1)
 def test_i2c_keylargo_dallas_and_kunc_contracts(self):
  iface=I2C.read_text(encoding="latin-1"); kl="\n".join((KEYLARGO/n).read_text(encoding="latin-1") for n in ("AppleKeyLargo.cpp","AppleK2.cpp")); kunc=(XNU/"osfmk/UserNotification/KUNCUserNotifications.h").read_text(encoding="latin-1")
  for name,path in (("AppleDACAAudio","AppleLegacyAudio/AppleDACAAudioII/AppleDACAAudio.cpp"),("AppleTexasAudio","AppleLegacyAudio/AppleTexasAudio/AppleTexasAudio.cpp"),("AppleTexas2Audio","AppleLegacyAudio/AppleTexas2Audio/AppleTexas2Audio.cpp")):
   s=(ACTIVE/path).read_text(encoding="latin-1")
   for sym in ("openI2CBus","setPollingMode","writeI2CBus","closeI2CBus"): self.assertIn(sym,s); self.assertIn(sym,iface)
   self.assertIn("keyLargo_powerI2S",s); self.assertIn("keyLargo_powerI2S",kl)
   if name.startswith("AppleTexas"): self.assertIn('serviceMatching ("AppleDallasDriver")',s); self.assertIn("KUNCUserNotificationDisplayNotice",s); self.assertIn("KUNCUserNotificationDisplayNotice",kunc)
 def test_provider_boundary(self):
  m=json.loads(MANIFEST.read_text()); self.assertIn("runtime provider target remains unaccepted",m["snow_dependencies"]["Apple02Audio"])
  for h in ("AppleLegacyAudio/AppleDACAAudioII/AppleDACAAudio.h","AppleLegacyAudio/AppleTexasAudio/AppleTexasAudio.h","AppleLegacyAudio/AppleTexas2Audio/AppleTexas2Audio.h"): self.assertIn("public Apple02Audio",(ACTIVE/h).read_text(encoding="latin-1"))
if __name__=="__main__": unittest.main()
