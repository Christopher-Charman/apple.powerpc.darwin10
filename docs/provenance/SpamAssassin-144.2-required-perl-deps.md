# SpamAssassin-144.2 required Perl dependency closure

## Objective

Close the source/build-policy dependency boundary left open by the earlier `SpamAssassin-144.2` wrapper correction. This record covers only the Perl modules required by SpamAssassin's own dependency declaration and the architecture propagation needed to build their Snow Leopard CPAN extensions. It does not convert optional features into base-system requirements and does not claim a native PowerPC build.

## Required dependency set

`SpamAssassin/lib/Mail/SpamAssassin/Util/DependencyInfo.pm` declares exactly three required modules in `@MODULES`:

- `Digest::SHA1`, minimum version 0.00;
- `HTML::Parser`, minimum version 3.43;
- `Net::DNS`, minimum version 0.34 on Unix.

The remaining entries are in `@OPTIONAL_MODULES` and are not prerequisites for the base SpamAssassin build. In particular SSL support is optional and requires an explicit `ENABLE_SSL=yes` path; it is not promoted into this closure.

## Snow source closure

Apple's exact Snow `CPAN-27` source (official import commit `edb298537ac80eb59581af7301ea71c602acef48`; pristine repository tree pinned as `458efcd95b16b12a405df0e6cc20878f4cc9129d`) carries the required distributions for both versioned Perl builds:

- `Digest-SHA1-2.11`;
- `HTML-Parser-3.59`;
- `Net-DNS-0.65`.

Those versions exceed SpamAssassin's minimums. `CPAN-27/GNUmakefile` builds Perl 5.10 and 5.8, derives and exports `RC_CFLAGS` from `RC_ARCHS` when the caller does not supply flags, and invokes the per-version Makefile with `RC_ARCHS`. `Modules/Makefile.inc` then passes `ARCHFLAGS='$(RC_CFLAGS)'` through module configuration, build and installation. The apparent absence of an `RC_ARCHS` fallback in the inner `Makefile` is therefore not a defect: the exported flag is established by the outer Snow build entry point before the recursive build.

The exact `perl-63` Snow source is already accepted unchanged. Its wrapper likewise propagates selected architectures and its Perl 5.10 path consumes extension architecture flags.

For historical comparison, Apple's PowerPC-era `CPAN-20` already built the same three required module families and its module wrapper consumed `RC_CFLAGS`; Snow changes the wrapper mechanics but retains the architecture-input contract.

## Result

The required **source dependency graph** for SpamAssassin-144.2 is closed against the canonical Snow tree:

`SpamAssassin-144.2 -> perl-63 + CPAN-27 { Digest-SHA1-2.11, HTML-Parser-3.59, Net-DNS-0.65 }`.

No new implementation patch is justified for CPAN-27. The existing SpamAssassin wrapper correction remains the only active SpamAssassin source delta required by this review.

## Validation boundary

This is source/build-policy closure only. It does not claim that CPAN-27 modules or `spamc` have been compiled or linked on Darwin 10 PowerPC, that Perl modules load successfully on a reconstructed system, that SpamAssassin has been installed or exercised, or that optional SSL/network services work. Those remain native/runtime qualification gates.
