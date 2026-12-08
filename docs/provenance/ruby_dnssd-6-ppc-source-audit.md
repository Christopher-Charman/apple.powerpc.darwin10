# ruby_dnssd-6: reviewed unchanged behind the restored Ruby PPC build policy

Apple's annotated `ruby_dnssd-6` tag object is
`5cad21103e115d3c76c3894d69154ff6a3136228`, resolving to
`632e695bf5bcc381030e5f4ca8660794fb85030a`.

Every Snow Leopard manifest from 10.6 through 10.6.8 uses
`ruby_dnssd-6`. The pristine and active component trees are identical at
`f0f50f40f12f589be4c4bcfe1ed754ef919498dd`.

The Apple wrapper installs the bundled `dnssd-0.6.0.gem` using the system
RubyGems tool. The gem's native extension uses Ruby `mkmf`; its
`extconf.rb` adds only warning/debug flags, performs Darwin DNS-SD
feature/header checks, and does not set `ARCHFLAGS`, `RC_ARCHS`, or an
Intel-only compiler architecture.

The extension therefore inherits compiler/linker flags from Ruby's
`RbConfig`. This review is chained behind the `ruby-75.3` PowerPC
`rbconfig` correction, where explicit `ARCHFLAGS` and `RC_ARCHS`
remain authoritative and the no-environment fallback is restored to
`-arch ppc`.

The DNS-SD extension also probes `htons` and `ntohs`; it contains no
component-local CPU selector.

Pinned blobs:

- `Makefile`: `1db5f3d814e3e9a8d0168d7fafe0ec10fc9f6f60`
- `gems/dnssd-0.6.0.gem`:
  `e0402d30c157821724469da6510ffce13e8990b9`

Mutation: **none** in `ruby_dnssd-6`. The required PowerPC architecture
repair lives in the canonical Ruby build policy rather than being duplicated
inside this extension package.

Validation is static source/package/build-policy review only. No compilation,
gem installation, DNS-SD calls, Ruby loading, or runtime validation is
performed on PowerPC-Darwin.org.
