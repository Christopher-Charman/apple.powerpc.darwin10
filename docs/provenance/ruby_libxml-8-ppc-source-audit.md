# ruby_libxml-8: reviewed unchanged behind the restored Ruby PPC build policy

Apple's annotated `ruby_libxml-8` tag object is
`934a3edef6ee7f3822d1e177ad8e99d73c1b8178`, resolving to commit
`1f506c784413ea4484e7e0d8df430c0dfb9689a9`.

Every Snow Leopard manifest from 10.6 through 10.6.8 uses
`ruby_libxml-8`. The pristine and active component trees are identical at
`fbf9699b2bed0086385c897eaa64bf26ed8f8eea`.

The Apple wrapper installs the bundled `libxml-ruby-1.1.2.gem` with the
system RubyGems tool and does not set an architecture list locally.

The gem's native `ext/libxml/extconf.rb` loads `rbconfig` and `mkmf`,
then explicitly initializes `$CFLAGS` from `Config::CONFIG['CFLAGS']`
and `$LDFLAGS` from `Config::CONFIG['LDFLAGS']`. Static inspection finds
no `ARCHFLAGS`, `RC_ARCHS`, `-arch i386`, `-arch x86_64`, or
PowerPC exclusion in the gem's Darwin native-extension path.

This review is therefore chained behind the `ruby-75.3` PowerPC
`rbconfig` correction. The extension inherits the corrected native
`-arch ppc` fallback while retaining explicit `ARCHFLAGS` and
`RC_ARCHS` override behavior from Ruby itself.

The extension delegates XML parsing and representation to the system
libxml2 library; no component-local endian serialization layer or
architecture-specific assembly is present.

Pinned blobs:

- `Makefile`: `4a544196206e9b9d2b6184fab4e161343b9614aa`
- `gems/libxml-ruby-1.1.2.gem`:
  `9ecc6589b5144a2531a96da612f31fd796bb4a3e`

Mutation: **none** in `ruby_libxml-8`. The PowerPC architecture repair is
centralized in the canonical Ruby build policy.

Validation is static source/package/build-policy review only. No compilation,
gem installation, XML parsing, Ruby loading, or runtime validation is
performed on PowerPC-Darwin.org.
