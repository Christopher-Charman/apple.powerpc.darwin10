# net_snmp-127: restore RC_CFLAGS architecture propagation

## Source identity

Apple's annotated `net_snmp-127` tag object is
`7c922a3ac795b9ad81f0c4e17ed9014714d83886` and resolves to commit
`382d5878493290916f9706798d5900e7e5782c41`. Every Snow Leopard release
manifest from 10.6 through 10.6.8 uses this same tag.

The pristine 10.6.8 component tree is
`04dacf06c43ce7f564e8529779d9a76f6d0e3ba4`.

## Snow architecture policy and defect

The Snow wrapper explicitly documents the architecture requirement for Perl
module builds:

```
# For Perl to build correctly, both CFLAGS (CC_Flags) and CCFLAGS (Cxx_Flags)
# must be properly defined.
...
# also need ARCHFLAGS
Default_AARCHFLAGS = -arch ppc -arch i386  -arch x86_64
ifneq "$(RC_CFLAGS)" ""
    ARCHFLAGS=$(RC_CLFLAGS)
else
    ARCHFLAGS=$(Default_AARCHFLAGS)
endif
```

The conditional's right-hand side is a misspelling: `RC_CLFLAGS` is not the
XBS architecture variable used elsewhere; `RC_CFLAGS` is.

This matters to the PowerPC reconstruction because the source explicitly
enables Perl modules and deliberately includes `ppc` in the fallback
universal architecture set. The surrounding Apple patch stack also carries a
`universal_builds.patch` for Darwin shared-library construction, so
architecture propagation is part of the intended Snow build policy rather
than dead metadata.

## Later Apple source confirmation

Apple corrected the same line in later net-snmp source. In
`net_snmp-151` (tag object
`4f5e14ab7886bb3f12f423a252675b4ac1638651`, commit
`c281b8390dfddd6af99b608e779ebd9d59a2b715`), Makefile blob
`3fc8e2228dbf18ce68e458905ff65394f0413ab1` contains:

```
ifneq "$(RC_CFLAGS)" ""
    ARCHFLAGS=$(RC_CFLAGS)
else
    ARCHFLAGS=$(Default_ARCHFLAGS)
endif
```

Later releases drop PPC from their default architecture set because they
target post-Snow Intel systems. This reconstruction therefore carries back
only Apple's variable-name correction and deliberately preserves Snow's
`-arch ppc -arch i386 -arch x86_64` fallback.

## Correction

The active PowerPC source changes exactly one line:

```
-    ARCHFLAGS=$(RC_CLFLAGS)
+    ARCHFLAGS=$(RC_CFLAGS)
```

Resulting identities:

- release tree: `04dacf06c43ce7f564e8529779d9a76f6d0e3ba4`
- active tree: `5a9d10ba04539bad143758583c5731a43d6c0b09`
- pristine Makefile blob: `deb878677a3f3fcb690105395c6581b176c74538`
- corrected Makefile blob: `ed6f0dfae8f8f504adba349cd8ec1d88a6d635c5`
- `universal_builds.patch`: `6b8df2d5635301357ce3b950cb27a3812e2da659`

No other component path changes.

## Validation boundary

This is static source/build-policy reconciliation only. It does not claim a
successful net-snmp build, Perl XS/module build, universal-binary inspection,
SNMP daemon/client execution, or runtime validation.

No compilation is performed on PowerPC-Darwin.org.
