# ruby_libxml-8: reviewed unchanged PowerPC Snow source

Apple's annotated `ruby_libxml-8` tag object is
`934a3edef6ee7f3822d1e177ad8e99d73c1b8178`, resolving to commit
`1f506c784413ea4484e7e0d8df430c0dfb9689a9`. The exact source tree is
`fbf9699b2bed0086385c897eaa64bf26ed8f8eea`.

Snow Leopard uses `ruby_libxml-8` from 10.6 through 10.6.8. The last
tracked Leopard releases use `ruby_libxml-6.1` (10.5.7-10.5.8), tag object
`5db40ce6b83e9d7b48e9eb04db9128a0ba76b1b7`, commit
`41130c7527c3a702871cc4e2641a3bc70d959482`, tree
`a2512260f84265d1e75e771862ee5aa8a1f64d4b`.

The pristine 10.6.8 and active PowerPC trees are byte-identical at the exact
Snow tree.

## Packaged native extension boundary

The Apple wrapper includes `CoreOS/ReleaseControl/Common.make` and installs
the bundled `libxml-ruby-1.1.2.gem` through the system RubyGems tool. The
wrapper Makefile is byte-identical to the last Leopard `ruby_libxml-6.1`
wrapper; the material Snow change is the packaged gem and plist metadata.

Both the Leopard `libxml-ruby-0.9.5.gem` and Snow
`libxml-ruby-1.1.2.gem` declare `platform: ruby` and register
`ext/libxml/extconf.rb` as the native extension entrypoint. The Snow
`extconf.rb` loads `mkmf`, derives `$CFLAGS` and `$LDFLAGS` from
Ruby's active `CONFIG`, probes libxml2/zlib/iconv and creates
`libxml_ruby`; it contains no `ARCHFLAGS`, `RC_ARCHS`, or hard-coded
Intel/PowerPC `-arch` list.

The Snow gem contains two pieces of historical build residue that must not be
confused with its executable build policy. `ext/libxml/build.log` is a
Windows/Rake failure log. Separately, `ext/libxml/extconf.rb` carries an
old generated x86_64-Linux Makefile template **after Ruby's `__END__`
marker**. Ruby does not execute source after `__END__`; the executable
portion ends after `create_makefile('libxml_ruby')`. RubyGems registers
only `ext/libxml/extconf.rb` as the extension build script, so installation
runs the executable `mkmf` logic and regenerates the Makefile from the
active Ruby `CONFIG`. Neither historical residue is an architecture input.

Static comparison of the Leopard and Snow native source sets finds no
`__i386__`, `__x86_64__`, `__ppc__`, `__ppc64__`,
`WORDS_BIGENDIAN`, `__BIG_ENDIAN__`, or component-defined byte-swap
selector. The binding delegates XML parsing/representation to libxml2 and
uses native `sizeof`/Ruby/libxml types.

## Accepted dependencies

This audit is chained behind two already accepted source boundaries:

- `ruby-75.3`: active `rbconfig.diff` blob
  `98eecb70273a689ec2f5854efe420f27ff599e61` restores the ordinary
  extension fallback to `-arch ppc -arch i386` while preserving explicit
  `ARCHFLAGS`/`RC_ARCHS`.
- `libxml2-21.11.1`: accepted unchanged tree
  `72340bc682b64623434ce3e69da19bc94712a3f2`; its source/configure audit
  found no CPU-specific implementation selector or generated endian/width
  constant requiring a PowerPC fork.

Pinned Snow blobs:

- `Makefile`: `4a544196206e9b9d2b6184fab4e161343b9614aa`
- `gems/libxml-ruby-1.1.2.gem`: `9ecc6589b5144a2531a96da612f31fd796bb4a3e`
- `libxml-ruby.plist`: `2de8945740900304c2c5638a0fb71681033e40ed`

Mutation: **none**. Static source/package/build-policy/dependency review only;
no extension compilation, gem installation, XML parsing, dynamic loading or
runtime validation was performed.

No compilation is performed on PowerPC-Darwin.org.
