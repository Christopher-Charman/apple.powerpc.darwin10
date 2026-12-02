"""Source-only guard for the Snow Leopard mod_perl architecture link flags."""

import difflib
import hashlib
import os
import tarfile
import unittest
from pathlib import Path

ROOT = Path(os.environ.get('PPC_MOD_PERL_TEST_ROOT', Path(__file__).resolve().parents[1]))
WORK = ROOT / 'src/powerpc/apache_mod_perl-104'
RELEASE = ROOT / 'src/releases/10.6.8/apache_mod_perl-104'
PATCH = WORK / 'files/ppc-archflags-link.diff'
ARCHIVE_SHA1 = '65299a16ec414a690a48a2bbe63acaa3c6bb897b'


def archived_source(archive, name):
    with tarfile.open(archive, 'r:gz') as source:
        return source.extractfile('mod_perl-2.0.4/' + name).read().decode()


class ModPerlPowerPCLinkFlagsTests(unittest.TestCase):
    def test_pristine_release_archive_and_exact_patch(self):
        release = (RELEASE / 'mod_perl-2.0.4.tar.gz').read_bytes()
        working = (WORK / 'mod_perl-2.0.4.tar.gz').read_bytes()
        self.assertEqual(hashlib.sha1(release).hexdigest(), ARCHIVE_SHA1)
        self.assertEqual(working, release)

        original = archived_source(WORK / 'mod_perl-2.0.4.tar.gz',
                                   'lib/Apache2/Build.pm')
        needle = 'sub perl_config_lddlflags {\n    my ($self, $val) = @_;\n'
        replacement = (needle + '\n'
            '    # Keep the selected Darwin architecture when linking mod_perl and XS bundles.\n'
            '    if (DARWIN && $ENV{ARCHFLAGS}) {\n'
            '        $val = "$ENV{ARCHFLAGS} $val";\n'
            '    }\n')
        self.assertEqual(original.count(needle), 1)
        self.assertNotIn('$ENV{ARCHFLAGS}', original)
        corrected = original.replace(needle, replacement, 1)
        expected = ''.join(difflib.unified_diff(
            original.splitlines(keepends=True),
            corrected.splitlines(keepends=True),
            fromfile='lib/Apache2/Build.pm',
            tofile='lib/Apache2/Build.pm'))
        self.assertEqual(PATCH.read_text(), expected)

    def test_recipe_applies_patch_before_generating_link_rules(self):
        recipe = (WORK / 'Makefile').read_text()
        pristine = (RELEASE / 'Makefile').read_text()
        self.assertEqual(recipe, pristine.replace(
            'Patches        = CVE-2009-0796.diff\n',
            'Patches        = CVE-2009-0796.diff ppc-archflags-link.diff\n', 1))
        self.assertLess(recipe.index('for patch in $(Patches)'),
                        recipe.index('ARCHFLAGS="$(RC_CFLAGS)" perl Makefile.PL'))

    def test_shared_lddlflags_reaches_core_module_and_xs_bundles(self):
        archive = WORK / 'mod_perl-2.0.4.tar.gz'
        build = archived_source(archive, 'lib/Apache2/Build.pm')
        buildmm = archived_source(archive, 'lib/ModPerl/BuildMM.pm')
        self.assertIn('print $fh $self->canon_make_attr($_, $self->perl_config($_));', build)
        self.assertIn('qw(cc cpprun\n    rm ranlib lib_ext obj_ext cccdlflags lddlflags optimize)', build)
        self.assertIn('$(MODPERL_LD) $(MODPERL_LDDLFLAGS)', build)
        self.assertIn('$lddlflags = " " . $build->perl_config(\'lddlflags\');', buildmm)
        self.assertIn('LDDLFLAGS   => $lddlflags,', buildmm)


if __name__ == '__main__':
    unittest.main()
