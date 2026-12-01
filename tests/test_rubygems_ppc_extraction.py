"""Source-only contract for RubyGems' archive extraction and PPC corrections."""

import difflib
import hashlib
import os
import tarfile
import unittest
from pathlib import Path

ROOT = Path(os.environ.get('RUBYGEMS_TEST_ROOT', Path(__file__).resolve().parents[1]))
PROJECT = Path('RubyGems-17.1')
WORKING = ROOT / 'src/powerpc' / PROJECT
PRISTINE = ROOT / 'src/releases/10.6.8' / PROJECT
LOCAL_PATCH = WORKING / 'patches/ppc-darwin10-platform.diff'
RECIPE_PATCH = ROOT / 'patches/RubyGems-17.1-ppc-extraction.patch'
ARCHIVE_SHA256 = '594d23cb387fac0cb2037db5e528d3b42dcfb740d10713396fc77093af76fe83'
APPLE_MAKEFILE_BLOB = 'dd8507079cd6eba85357ca32c316ebf56dfdca95'
PATHS = (
    'lib/rubygems/platform.rb',
    'lib/rubygems/specification.rb',
    'test/test_gem_specification.rb',
)


def unified(before, after, old_path, new_path):
    return ''.join(difflib.unified_diff(
        before.decode().splitlines(keepends=True),
        after.decode().splitlines(keepends=True),
        fromfile=old_path, tofile=new_path,
    ))


class RubyGemsPPCExtractionTests(unittest.TestCase):
    def test_apple_recipe_and_exact_working_delta(self):
        original = (PRISTINE / 'Makefile').read_bytes()
        blob = b'blob ' + str(len(original)).encode() + b'\0' + original
        self.assertEqual(hashlib.sha1(blob).hexdigest(), APPLE_MAKEFILE_BLOB)
        working = (WORKING / 'Makefile').read_bytes()
        self.assertEqual(
            working,
            original.replace(b'AEP_Patches    = \n',
                             b'AEP_Patches    = ppc-darwin10-platform.diff\n'),
        )
        self.assertEqual(
            RECIPE_PATCH.read_text(),
            unified(original, working,
                    'a/src/powerpc/RubyGems-17.1/Makefile',
                    'b/src/powerpc/RubyGems-17.1/Makefile'),
        )
        self.assertIn(b'patch -p0 < $(SRCROOT)/patches/$$patchfile', working)
        self.assertIn(b'$(MV) $(SRCROOT)/$(AEP_ExtractDir) $(SRCROOT)/$(Project)', working)

    def test_bundled_archive_exactly_recreates_reviewed_working_source(self):
        archive = (WORKING / 'rubygems-1.3.5.tgz').read_bytes()
        self.assertEqual(hashlib.sha256(archive).hexdigest(), ARCHIVE_SHA256)
        self.assertEqual(archive, (PRISTINE / 'rubygems-1.3.5.tgz').read_bytes())
        diffs = []
        with tarfile.open(WORKING / 'rubygems-1.3.5.tgz', 'r:gz') as source:
            for path in PATHS:
                original = source.extractfile('rubygems-1.3.5/' + path).read()
                self.assertEqual(original, (PRISTINE / 'rubygems' / path).read_bytes())
                diffs.append(unified(original, (WORKING / 'rubygems' / path).read_bytes(),
                                     path, path))
        self.assertEqual(LOCAL_PATCH.read_text(), ''.join(diffs))
        self.assertEqual(len(diffs), 3)
        self.assertTrue(all(diffs))


if __name__ == '__main__':
    unittest.main()
