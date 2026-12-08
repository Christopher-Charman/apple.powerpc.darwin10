# ruby-75.3: restore the PowerPC native-extension default

## Source pins

Apple's Snow Leopard `ruby-75.3` tag object is
`eff955e0eac8d8d2fd0178b830623add17302f48`, resolving to commit
`ef3b5adcdcaad3505557df519413bcfb010842fa`. The pristine 10.6.8
component tree is `7707805b938e501ac3c45ba72e77b5cd65ddc2c3`; its original
`patches/rbconfig.diff` blob is
`4ce607e660792e364690436998ef2fb2e0495437`.

Apple's last compared PPC-era Leopard `ruby-67.4` tag object is
`1cab6ee547eeec5ef9273371977b709c89f17670`, resolving to commit
`401e98ffb74d319eb5cd518d33b79e6f83c7edb8`. Its
`patches/rbconfig.diff` blob is
`cd0949b798d349685c44b4a71960182fd7fffdb4`.

## Defect

Snow's `rbconfig.diff` keeps the normal precedence:

1. use `ENV['ARCHFLAGS']` when explicitly supplied;
2. otherwise derive `-arch` flags from `ENV['RC_ARCHS']`;
3. otherwise use a hard-coded default.

The Snow default is `-arch i386 -arch x86_64`. On an installed PowerPC
Snow system, ordinary Ruby extension/gem builds normally run without XBS
`RC_ARCHS`. They therefore fall through to an Intel-only compiler/linker
architecture set even though the shipped Ruby source still documents and
builds PowerPC.

This conflicts with the rest of Apple's own Snow policy:

- `ruby.plist` states that Ruby libraries are built 4-way fat:
  `i386`, `ppc`, `x86_64`, and `ppc64`;
- the Ruby command-line binary and Tk extension are intentionally kept
  2-way `i386+ppc` for compatibility;
- the post-install `rbconfig.rb` rewrite retains placeholders for
  `ppc`, `ppc64`, `i386`, and `x86_64`;
- `ext_tk_extconf.rb.diff` explicitly removes only `ppc64` and
  `x86_64`, preserving `ppc+i386`.

Apple's Leopard `ruby-67` through `ruby-67.4` used the same rbconfig
environment precedence but defaulted to `-arch ppc -arch i386`.

## Correction

The tracked PowerPC working source changes exactly one line in
`src/powerpc/ruby-75.3/patches/rbconfig.diff`:

`-arch i386 -arch x86_64` → `-arch ppc -arch i386`.

This restores the PPC-era default for native extension builds while
preserving Snow's explicit `ARCHFLAGS`/`RC_ARCHS` overrides, 4-way
system-library build, and deliberate 2-way Ruby CLI/Tk compatibility
boundary. PPC64 is not added to the fallback because the default interpreter
product is itself kept 32-bit `ppc+i386` by Apple's Snow packaging.

The active component tree after this source mutation is
`461d7b1c18a3c48281f842061d946a5befcd75b0`.

Exact source delta:
`patches/ruby-75.3-ppc-extension-arch-default.patch`.

## Validation boundary

The regression test locks the pristine Snow fallback, the restored working
fallback, the one-file component diff, Leopard historical evidence, and
Snow's 4-way/2-way architecture policy. No Ruby build, extension compilation,
gem installation, dylib loading or runtime execution is performed on
PowerPC-Darwin.org.
