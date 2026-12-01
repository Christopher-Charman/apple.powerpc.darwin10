# RubyGems-17.1: keep legacy PowerPC gemspecs selectable

## Source and provenance

Apple's [RubyGems-17.1](https://github.com/apple-oss-distributions/RubyGems/tree/RubyGems-17.1) is the 10.6.8 release member, pinned to commit `b0272b85f2c2f73cd56e6b63d994741f8034b688`. Its pristine `specification.rb` blob is `3630b4adf5cbe2749946d109e5d9ff58df741283`; its pristine `test_gem_specification.rb` blob is `e18b0f73ef003d48fe8c85297c875e112d4e01d9`. The same legacy setter conversion exists in PPC-era [RubyGems-15.2](https://github.com/apple-oss-distributions/RubyGems/tree/RubyGems-15.2), commit `7e49d988487e05d529cabd75ef92d31c1cdb2081`. This correction changes only the tracked `src/powerpc/` working source. The `src/releases/10.6.8/` snapshot and bundled upstream archive remain untouched.

## Failure and correction

`Gem::Specification#platform=` converted the legacy string `powerpc-darwin` to a `Gem::Platform` whose CPU is `ppc`. The PowerPC Darwin 10 local platform has CPU `powerpc`, and `Gem::Platform#===` compares CPU names literally. `Gem::SourceIndex#search` filters specifications with `Gem::Platform.match spec.platform`, so a legacy PowerPC gemspec could be excluded even though the platform matcher recognizes the same legacy string as PowerPC. The earlier [Darwin 10 platform correction](rubygems-17.1-ppc-darwin10-platform.md) handles version parsing; this is a separate gemspec conversion path.

The setter now creates `Gem::Platform.new 'powerpc-darwin'`. The original legacy platform string remains available for serialization. The bundled upstream test expectation is updated to the normalized CPU. The exact two-line source and test delta is [the patch](../../../patches/RubyGems-17.1-ppc-legacy-spec-platform.patch). No other platform conversions change.

## Source-only verification

`python3 -m unittest discover -s tests -p 'test_rubygems_ppc_legacy_spec.py' -v` checks the two pristine Apple blob IDs, exact patch, the source-index selection call, and the actual historical setter body evaluated against the working platform matcher for PowerPC Darwin 10. It also checks the original platform string and a versioned platform remain intact. The Ruby invocation uses `--disable-gems`; it does not run setup, install gems, build extensions, compile, link, or test hardware. Source-script success does not establish target Ruby 1.8, image, or G4/G5 runtime compatibility.
