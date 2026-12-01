# RubyGems-17.1: retain PowerPC fixes during source extraction

## Source pins and predecessor

The exact Apple 10.6.8 member is [RubyGems-17.1](https://github.com/apple-oss-distributions/RubyGems/tree/RubyGems-17.1), commit `b0272b85f2c2f73cd56e6b63d994741f8034b688`. Its pristine `Makefile` is Git blob `dd8507079cd6eba85357ca32c316ebf56dfdca95`. The bundled `rubygems-1.3.5.tgz` has SHA-256 `594d23cb387fac0cb2037db5e528d3b42dcfb740d10713396fc77093af76fe83` and remains byte-identical to the pristine release copy.

Apple's PPC-era [RubyGems-15.2](https://github.com/apple-oss-distributions/RubyGems/tree/RubyGems-15.2), commit `7e49d988487e05d529cabd75ef92d31c1cdb2081`, uses the same `install_source` extract/replace/patch recipe and sets `AEP_Patches = setup.rb.diff`. This is direct precedent for applying local source corrections after archive extraction.

## Failure and correction

The 17.1 `install_source` target extracts `rubygems-1.3.5.tgz`, removes `$(SRCROOT)/rubygems`, and moves the extracted directory into its place. Since `AEP_Patches` was empty, running that target discarded the two previously reviewed Darwin 10 PowerPC fixes in the tracked `rubygems` directory before the `build` target installed the package. The archive contains the original one-digit Darwin platform matchers, the `ppc-darwin` legacy gemspec conversion and its old test expectation. These failures and their source-level corrections are documented in [platform matching](rubygems-17.1-ppc-darwin10-platform.md) and [legacy gemspec conversion](rubygems-17.1-ppc-legacy-spec-platform.md).

The working `Makefile` now names `ppc-darwin10-platform.diff` in `AEP_Patches`. The local [archive-relative patch](../../src/powerpc/RubyGems-17.1/patches/ppc-darwin10-platform.diff) contains exactly those three reviewed file deltas, with paths suitable for the existing `patch -p0` command. The separate [Makefile patch](../../patches/RubyGems-17.1-ppc-extraction.patch) records the one-line working-tree change against Apple's release. No pristine source, bundled archive, unrelated project or architecture record changes.

## Source-only verification

`python3 -m unittest discover -s tests -p 'test_rubygems_ppc_*.py' -v` checks the Apple `Makefile` blob, exact one-line recipe delta, archive SHA-256 and release identity, and the complete archive-to-working-source diff for all three patched Ruby files. The RubyGems source workflow runs these scripts only. This checks source packaging; it does not run `make`, `install_source`, `setup.rb`, gem installation, extension building, compilation, linking or PPC hardware validation.
