# apache_mod_perl-104: preserve PowerPC link architecture

Target: Apple's Snow Leopard 10.6.8 `apache_mod_perl-104`, paired with the
`perl-63` versioner and `apache-747.3` source recipes. Apple's release manifest
lists this exact tag. The working project was byte-identical to the immutable
`src/releases/10.6.8/apache_mod_perl-104/` snapshot before this change.

Upstream source: [Apple apache_mod_perl-104](https://github.com/apple-oss-distributions/apache_mod_perl/tree/apache_mod_perl-104),
commit `5ca14da58579e34f49ee429f7f073adea1f611e2`. Its bundled
`mod_perl-2.0.4.tar.gz` has SHA-1
`65299a16ec414a690a48a2bbe63acaa3c6bb897b` as stated in Apple's
`mod_perl.plist`. Apache License notices remain in that pristine archive.

The PowerPC-era [Apple apache_mod_perl-101](https://github.com/apple-oss-distributions/apache_mod_perl/tree/apache_mod_perl-101)
recipe used two local patches to add `RC_CFLAGS` to the mod_perl and XS
link commands. The 10.6.8 recipe instead passes `ARCHFLAGS="$(RC_CFLAGS)"`
to `perl Makefile.PL`, but mod_perl 2.0.4 reads Perl's unmodified
`Config{lddlflags}` for both its generated `MODPERL_LDDLFLAGS` and the
`ModPerl::BuildMM` XS `LDDLFLAGS` override. Neither path incorporates
`ARCHFLAGS`; the intended `-arch ppc` or `-arch ppc64` selection can therefore
be lost at link time. This is a source-path finding, not a reported build
failure.

The working recipe now applies
`src/powerpc/apache_mod_perl-104/files/ppc-archflags-link.diff` after Apple's
existing CVE patch. The new patch changes only `lib/Apache2/Build.pm` in the
unpacked archive: on Darwin, `perl_config_lddlflags` prepends the `ARCHFLAGS`
that the recipe already supplies. That one shared function feeds both link
paths. The archive and immutable release snapshot remain byte-identical.
The patch is the exact unified diff against the pinned archive member; the
working `Makefile` differs from its release counterpart only in the patch list.

`tests/test_apache_mod_perl_ppc_link_flags.py` checks archive identity,
exact patch content, application order, and both source-level link consumers.
A dedicated Python-only GitHub workflow runs this test alongside the existing required source checks. No compilation,
linking, build, CI build probe, Mach-O inspection, or PPC runtime validation
was performed or authorised. Runtime compatibility and actual architecture
slices remain unverified.
