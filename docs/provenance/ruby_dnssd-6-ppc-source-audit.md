# ruby_dnssd-6: reviewed unchanged PowerPC Snow source

Apple's annotated `ruby_dnssd-6` tag object is
`5cad21103e115d3c76c3894d69154ff6a3136228`, resolving to commit
`632e695bf5bcc381030e5f4ca8660794fb85030a`. The upstream tree is
`f0f50f40f12f589be4c4bcfe1ed754ef919498dd`.

Every tracked Apple release manifest from Leopard 10.5.1 through Snow Leopard
10.6.8 uses the same `ruby_dnssd-6` tag. The pristine 10.6.8 and active
PowerPC trees are byte-identical at that exact tree.

## Build and architecture boundary

The Apple wrapper includes `CoreOS/ReleaseControl/Common.make` and installs
the bundled `dnssd-0.6.0.gem` through `/usr/bin/gem install`. It does not
set a component-local `ARCHS`, `VALID_ARCHS`, Intel-only selector, or
PowerPC-only selector.

The gem declares `platform: ruby` and registers `ext/extconf.rb` as its
native extension build script. That script uses Ruby `mkmf`, checks the
system mDNS/DNS-SD library and `dns_sd.h`, then creates the `rdnssd`
extension Makefile. It therefore follows the installed Ruby architecture
configuration rather than carrying a prebuilt x86 binary.

This review is deliberately chained behind the accepted `ruby-75.3`
PowerPC correction: the active Ruby `rbconfig.diff` blob
`98eecb70273a689ec2f5854efe420f27ff599e61` restores the ordinary
native-extension fallback to `-arch ppc -arch i386` while preserving
explicit `ARCHFLAGS` and `RC_ARCHS` overrides.

The packaged C/header source has no `__i386__`, `__x86_64__`,
`__ppc__`, or `__ppc64__` implementation branch. Length-sensitive helper
code uses `size_t`; DNS-SD interaction is through the public
`DNSService*` API rather than a component-defined host-endian wire format.

Pinned blobs:

- `Makefile`: `1db5f3d814e3e9a8d0168d7fafe0ec10fc9f6f60`
- `gems/dnssd-0.6.0.gem`: `e0402d30c157821724469da6510ffce13e8990b9`
- `ruby_dnssd.plist`: `581d4eef2486c773c66469d48b9c7b311546d05e`
- `ruby_dnssd.txt`: `870a5f22d629d263af6e0729e6b8fe998c214b5a`

Mutation: **none**. Static source/package/build-policy/API review only; no Ruby
extension compilation, gem installation, DNS-SD registration/browse activity,
network operation or runtime validation was performed.

No compilation is performed on PowerPC-Darwin.org.
