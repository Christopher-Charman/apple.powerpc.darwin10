# texi2html-5: reviewed unchanged PowerPC Snow source

Acceptance source base: canonical `PowerPC` commit
`ad110f4960dae9c10d8ca6597a8225f387932f47` after merged PR #383.
The review branch also carries the documentation synchronization prepared by
PR #384; no texi2html source mutation is introduced here.

The active and pristine Apple 10.6.8 `texi2html-5` trees are byte-identical
at `8039a64dd9756558a7550023da15ae2c6449bc19`.

Apple's package is texi2html 1.70, imported 11 August 2004 with upstream MD5
`54f128b42dd93d119adbeb64a80998ee`.

## Historical continuity

Every checked Apple release manifest from Mac OS X 10.5.1 through 10.5.8 and
10.6 through 10.6.8 selects the exact same `texi2html-5` source release.
This gives direct PowerPC Leopard provenance for the same package used by
Snow Leopard.

## Architecture boundary

The extracted `texi2html` source tree is
`5130685d2253894b2f6eafdcb120b419542aa6ed` with 132 recursive entries.
It contains no C, C++, Objective-C or assembly source files.

The installed program is a configured Perl script:

- `texi2html.pl` begins with the `@PERL@` interpreter placeholder;
- configure locates Perl and substitutes that placeholder;
- `Makefile.in` declares `bin_SCRIPTS = texi2html`;
- Apple's wrapper uses the standard GNU-source path but applies no local source
  patches.

The program source contains no PowerPC/Intel selector. There is therefore no
native CPU instruction, ABI, alignment or endian implementation path to
restore for this component.

## Acceptance

Mutation: **none**. The exact Apple 10.6.8 source is accepted unchanged for
the PowerPC working tree.

This is static source/packaging validation only. It does not claim successful
installation, Perl-module availability, document-conversion correctness, or
runtime validation on G4/G5 hardware.

No compilation is performed on PowerPC-Darwin.org.
