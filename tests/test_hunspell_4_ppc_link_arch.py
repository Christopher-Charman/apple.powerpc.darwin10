"""Source-only regression for Apple's Hunspell 1.2.8 Darwin link patch."""

import hashlib
import io
import json
from pathlib import Path
import subprocess
import tarfile
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
COMPONENT = ROOT / "src/powerpc/hunspell-4"
RECORD = ROOT / "patches/hunspell-4-ppc-only-link-arches.json"


class HunspellPpcLinkArchSourceTest(unittest.TestCase):
    def test_pinned_archive_patch_and_darwin_link_templates(self):
        record = json.loads(RECORD.read_text())
        archive = COMPONENT / record["upstream_archive"]
        self.assertEqual(
            hashlib.sha1(archive.read_bytes()).hexdigest(),
            record["upstream_archive_sha1"],
        )
        source_patch = COMPONENT / "patches/configure.diff"
        source_patch_bytes = source_patch.read_bytes()
        self.assertEqual(
            hashlib.sha1(
                b"blob " + str(len(source_patch_bytes)).encode() + b"\0" + source_patch_bytes
            ).hexdigest(),
            record["after_blob"],
        )
        pristine = ROOT / "src/releases/10.6.8/hunspell-4/patches/configure.diff"
        pristine_bytes = pristine.read_bytes()
        self.assertEqual(
            hashlib.sha1(
                b"blob " + str(len(pristine_bytes)).encode() + b"\0" + pristine_bytes
            ).hexdigest(),
            record["before_blob"],
        )
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / record["working_source"]
            target.parent.mkdir(parents=True)
            target.write_bytes(pristine_bytes)
            subprocess.run(
                ["patch", "--batch", "--forward", "--silent", "-p1"],
                input=(ROOT / record["exact_patch"]).read_bytes(),
                cwd=directory,
                capture_output=True,
                check=True,
            )
            self.assertEqual(target.read_bytes(), source_patch_bytes)
        wrapper = (COMPONENT / "GNUmakefile").read_text()
        self.assertIn("Patch_List     = configure.diff", wrapper)
        self.assertIn("patch -p0 < $(OBJROOT)/patches/$$patchfile", wrapper)

        with tarfile.open(fileobj=io.BytesIO(archive.read_bytes()), mode="r:gz") as tar:
            original = tar.extractfile("hunspell-1.2.8/configure").read()
        with tempfile.TemporaryDirectory() as directory:
            configure = Path(directory) / "configure"
            configure.write_bytes(original)
            subprocess.run(
                ["patch", "--batch", "--forward", "--silent", "-p0"],
                input=source_patch_bytes,
                cwd=directory,
                capture_output=True,
                check=True,
            )
            patched = configure.read_text()

        templates = [
            line for line in patched.splitlines()
            if line.lstrip().startswith((
                "archive_cmds=", "module_cmds=", "archive_expsym_cmds=", "module_expsym_cmds=",
                "archive_cmds_CXX=", "module_cmds_CXX=", "archive_expsym_cmds_CXX=", "module_expsym_cmds_CXX=",
            )) and "-arch ppc" in line
        ]
        self.assertEqual(len(templates), 10)
        for line in templates:
            self.assertEqual(line.count("-arch ppc"), 1, line)
            self.assertNotIn("-arch i386", line)
            self.assertNotIn("-arch x86_64", line)
            self.assertIn("$compiler_flags", line)
        self.assertIn(
            "lt_prog_compiler_pic_CXX='-fno-common -DPIC -fvisibility-inlines-hidden'",
            patched,
        )


if __name__ == "__main__":
    unittest.main()
