# ruby-75.3: restore the native PowerPC extension default

Apple's final Snow Leopard Ruby source is `ruby-75.3` (annotated tag object
`eff955e0eac8d8d2fd0178b830623add17302f48`, commit
`ef3b5adcdcaad3505557df519413bcfb010842fa`). Snow progresses through
`ruby-75`, `75.1`, `75.2`, then `75.3` for 10.6.7–10.6.8.

The pristine 10.6.8 tree is
`7707805b938e501ac3c45ba72e77b5cd65ddc2c3`. The PowerPC working tree
after this correction is `0ca82e65e4988ae50faf7eb9dbcd596545b4e12c`.

## Demonstrated regression

Snow's `patches/rbconfig.diff` installs this default for native extension
builds when neither `ARCHFLAGS` nor `RC_ARCHS` is supplied:

`-arch i386 -arch x86_64`

That fallback cannot produce a loadable native extension on a PowerPC-only
Snow system.

The last Leopard PowerPC Ruby, `ruby-67.6` (tag object
`963d5efad10210f79cdd6d671fb19b9192849aad`, commit
`084ac3bf65d7eb03a9e95481a1ef8911cbff3089`), used a PowerPC-capable
fallback in the same Apple `rbconfig.diff`: `-arch ppc -arch i386`
(blob `92bb4a9624060e5db01df6be30ee7c0dd1a8c9da`).

The final Snow source still explicitly supports PowerPC:

- `ruby.plist` records four-way framework/library builds
  (`i386, ppc, x86_64, ppc64`) and a two-way compatibility command
  (`i386, ppc`);
- `rbconfig.diff` already honors explicit `ARCHFLAGS`, then
  `RC_ARCHS`, before using its fallback;
- Ruby's Darwin endian handling trusts compiler target byte-order macros
  rather than configure's single-host result;
- the Tk extension deliberately removes 64-bit slices for compatibility.

## Correction

Change only the final fallback in the active PowerPC tree:

- pristine Snow: `-arch i386 -arch x86_64`
- PowerPC working source: `-arch ppc`

Explicit `ARCHFLAGS` or `RC_ARCHS` remains authoritative, so PPC64 can
still be requested where appropriate. The default is deliberately PPC32:
that matches the compatibility command-line interpreter policy and runs on
both G4 and G5 machines without forcing a 64-bit extension slice.

Pinned blobs:

- pristine Snow `patches/rbconfig.diff`:
  `4ce607e660792e364690436998ef2fb2e0495437`
- PowerPC `patches/rbconfig.diff`:
  `ae489dcb1b80e543e51e35eaeda06e3ed77092c9`
- `ruby.plist`: `7f52531c291dd41cb79dc60cb1aee34034183f75`
- `ruby/defines.h`: `87b89f4f02e164a658af1257b4d383c53210f2cd`
- `patches/ext_tk_extconf.rb.diff`:
  `0b4299e59757afb82d2f4be489b44a2186cb825a`

Validation is static source/build-policy/ABI review only. No Ruby or native
extension compilation/execution is performed on PowerPC-Darwin.org.
