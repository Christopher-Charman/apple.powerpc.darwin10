# svk-13: reviewed unchanged PowerPC Snow source

Acceptance base: canonical `PowerPC` commit
`df1de9ae7c1145419a98b8abb2abcaf88ad4566f`, immediately after merged
PR #371.

Apple's active and pristine 10.6.8 `svk-13` trees are byte-identical at
`a2e7021946d027d98d18f8c3ccb58977334a7c61`. Snow keeps this exact
`svk-13` release from 10.6 through 10.6.8. Leopard 10.5.1 through 10.5.8
used `svk-9`.

The package carries four upstream Perl distributions:

- SVK v2.2.1 — SHA-1 `5632ff4e2720c7adac8c77d28d801a7699a77e66`
- SVN-Dump 0.04 — SHA-1 `20ba53a5cb7db1f01c67a529a83b50bd8ede84b7`
- SVN-Mirror 0.75 — SHA-1 `ce78647269f5c984aea444dc503e3f8dec6f4866`
- SVN-Simple 0.27 — SHA-1 `b63f6cbbaa0dfdfb229952b6dd244d8a61d7acf1`

## PowerPC architecture path

The outer `Makefile` iterates Apple's versioned Perl installations through
`VERSIONER_PERL_VERSION` and delegates each version to `modules/Makefile`.

The module orchestrator passes
`ARCHFLAGS="$(RC_CFLAGS)"` on every recursive package invocation. Its own
comment explicitly identifies that value as the compile/link architecture
input. The shared `modules/Makefile.inc` then runs each distribution's
`perl Makefile.PL` and generated makefile without replacing the selected
architecture.

That path matches the accepted Snow `perl-63` behavior. Perl 5.10's
`Config_heavy.pl` reads `$ENV{ARCHFLAGS}` and prepends it to the relevant
configuration flag values, including `ccflags`, `lddlflags` and
`ldflags`. Apple's Perl documentation describes `ARCHFLAGS` as the
supported mechanism for choosing extension architectures.

The four Apple-local SVK patches only alter optional dependencies and Perl
library search paths; they do not select Intel architectures or replace
`ARCHFLAGS`.

## Historical PowerPC boundary

The repository's Darwin 9A581 build manifest records global
`RC_ARCHS = "ppc i386"` and `svk = { ... version = 9; }` without an
SVK-specific architecture override. Apple's `svk-9` module wrapper likewise
fed `RC_CFLAGS` into extension compile/link arguments. The Snow
`ARCHFLAGS` route is therefore a later Perl integration of an already
PowerPC-capable package path, not an Intel-only replacement.

## Acceptance

Mutation: **none**. The exact 10.6.8 source is accepted unchanged for the
PowerPC working tree.

This is a static source/build-path review. It does not claim that every
archived CPAN distribution was compiled, that every optional extension is
present, that Subversion Perl bindings load successfully, or that SVK has
been run on PowerPC hardware. No compilation is performed on
powerpc-darwin.org.
