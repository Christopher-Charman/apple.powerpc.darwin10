"""Regression for SpamAssassin-144.2 required Perl source dependencies."""
import json
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SA = ROOT / "src/powerpc/SpamAssassin-144.2/SpamAssassin"
CPAN = ROOT / "src/powerpc/CPAN-27"
MANIFEST = ROOT / "patches/SpamAssassin-144.2-required-perl-deps.json"

class SpamAssassinRequiredPerlDependencyClosure(unittest.TestCase):
    def test_required_modules_and_minimums(self):
        text = (SA / "lib/Mail/SpamAssassin/Util/DependencyInfo.pm").read_text(encoding="latin-1")
        required = text.split("my @OPTIONAL_MODULES", 1)[0]
        self.assertIsNotNone(re.search(r"'module'\s*=>\s*'Digest::SHA1'.*?'version'\s*=>\s*'0\.00'", required, re.S))
        self.assertIsNotNone(re.search(r"'module'\s*=>\s*'HTML::Parser'.*?'version'\s*=>\s*'3\.43'", required, re.S))
        self.assertIsNotNone(re.search(r"module\s*=>\s*'Net::DNS'.*?'0\.34'", required, re.S))
        optional = text.split("my @OPTIONAL_MODULES", 1)[1]
        self.assertIn("IO::Socket::SSL", optional)
        self.assertNotIn("IO::Socket::SSL", required)

    def test_exact_snow_cpan_contains_satisfying_distributions(self):
        for inc in ("5.10.inc", "5.8.inc"):
            text = (CPAN / inc).read_text(encoding="latin-1")
            self.assertIn("Digest-SHA1-2.11", text)
            self.assertIn("HTML-Parser-3.59", text)
            self.assertIn("Net-DNS-0.65", text)

    def test_snow_cpan_propagates_releasecontrol_architecture(self):
        outer = (CPAN / "GNUmakefile").read_text(encoding="latin-1")
        inner = (CPAN / "Modules/Makefile.inc").read_text(encoding="latin-1")
        self.assertIn("ifndef RC_CFLAGS", outer)
        self.assertIn("export RC_CFLAGS = $(foreach A,$(RC_ARCHS),-arch $(A)) $(RC_NONARCH_CFLAGS)", outer)
        self.assertIn("RC_ARCHS='$(RC_ARCHS)'", outer)
        self.assertIn("ARCHFLAGS := ARCHFLAGS='$(RC_CFLAGS)'", inner)
        self.assertIn("$(ARCHFLAGS) $(ENV) perl Makefile.PL", inner)
        self.assertIn("$(ARCHFLAGS) $(ENV) make $(MAKEARGS)", inner)

    def test_manifest_matches_source_closure(self):
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(data["providers"]["cpan"], "CPAN-27")
        self.assertEqual(len(data["required_modules"]), 3)
        self.assertIn("no native compile/link", data["validation_boundary"])

if __name__ == "__main__":
    unittest.main()
