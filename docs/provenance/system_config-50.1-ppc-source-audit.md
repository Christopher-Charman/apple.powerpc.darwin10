# system_config-50.1: PowerPC MacOSX payload audit

Acceptance base: canonical `PowerPC` commit
`92a0150ec1ece2870d7a254bb8d6c20e221aa87b`, immediately after merged
PR #375.

Apple's active and pristine 10.6.8 `system_config-50.1` trees are
byte-identical at `9b068e8ea7be5f10e6afb0b9e6350f5612312206`.

This component is a configuration/data project rather than a compiled system
binary. Its Xcode project contains three aggregate targets: `MacOSX`,
`AppleTV`, and `man page`.

## MacOSX target

The `MacOSX` target has no `ARCHS` or `VALID_ARCHS` setting. It installs
the source file `MacOSX/com.apple.Boot.plist` to
`/Library/Preferences/SystemConfiguration` and depends only on the manpage
target.

That installed MacOSX plist is architecture-neutral: it contains an empty
`Kernel Flags` string and no `Kernel Architecture`, kernel-cache path,
AppleTV mode, or x86 selector.

## AppleTV separation

The source tree also contains an `AppleTV` aggregate target whose plist
explicitly selects `Kernel Architecture = x86_64`. That target is separate
from `MacOSX`: the MacOSX target neither depends on it nor copies any of its
files. The AppleTV payload is therefore not treated as a PowerPC product and
is not rewritten into one.

This is an important source boundary: accepting the component for the PowerPC
MacOSX reconstruction does not imply that the AppleTV target is PowerPC-safe.

## Documentation boundary

`com.apple.Boot.plist.mxml` documents Snow Leopard's official EFI-era
`i386` / `x86_64` kernel-architecture choices and related keyboard
shortcuts. Those statements are retained as Apple source documentation; they
are not used as evidence about the reconstructed PowerPC boot path.

No unsupported `ppc` / `ppc64` boot-plist value is invented here. PowerPC
boot-loader semantics must be established from the relevant booter source,
not inferred from this Intel-oriented manual.

## Release lineage

Apple used `system_config-49` from 10.5.1 through 10.6.2 and switched to
`system_config-50.1` for 10.6.3 through 10.6.8. Apple's public
`system_config-49` source itself contains an `i386` plist and is therefore
not used as PowerPC precedent.

## Acceptance

Mutation: **none**. The `MacOSX` configuration payload is accepted unchanged
for the PowerPC working source, with the AppleTV target explicitly outside the
PowerPC acceptance boundary.

This is static project/configuration review only. It does not claim boot-loader
behavior, successful boot, kernel-architecture selection, or AppleTV support.
No compilation is performed on powerpc-darwin.org.
