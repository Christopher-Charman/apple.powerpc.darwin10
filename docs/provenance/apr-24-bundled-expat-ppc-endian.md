# APR-24 bundled Expat byte order for PowerPC

## Source and boundary

Apple's [10.6.8 release manifest](../../source-releases/10.6.8.json) selects
[`apr-24`](https://github.com/apple-oss-distributions/apr/tree/apr-24), upstream
commit `85f6598d564b3b8070ca397f42be1e28225345fb`. The working source before
this change was byte-identical to both that tag and the immutable
`src/releases/10.6.8/apr-24/` snapshot for the two changed files. Apple's
[10.5.8 manifest](../../source-releases/10.5.8.json) selects the PowerPC-era
[`apr-12`](https://github.com/apple-oss-distributions/apr/tree/apr-12), commit
`f340c37a97bdef7d4aad63bbd7fa0fd6e1e8955a`. Its bundled Expat has the
same template ordering; a native Leopard configuration may have masked it.
The separate 10.6.8 `expat-9` working source remains pristine and is not edited.

## Defect and correction

APR-util normally tries the external Expat library, but
`APU_FIND_EXPAT` can configure its bundled `xml/expat` copy. In that copy,
`acconfig.h` puts `XML_BYTE_ORDER` before `@BOTTOM@`, and generated
`config.h.in` puts it before `AP_UNKNOWN_BYTE_ORDER` and
`WORDS_BIGENDIAN`. Thus the preprocessor sees neither later definition at
that point and selects 12 (little-endian), including for a PowerPC slice.
`xmltok.c` then selects the wrong UTF-16 internal encoding and elides the
big-endian internal encoding. This is a source-level consequence, not a
reported hardware failure.

The working templates now place the decision after generated macros. A defined
`WORDS_BIGENDIAN` or Apple/GCC `__BIG_ENDIAN__` selects 21; an otherwise
unknown cross-build order selects 0, which uses the existing runtime byte-order
branch in `xmltok_ns.c`; the known little-endian default remains 12.
`acconfig.h` and its checked-in generated `config.h.in` are both updated so a
later template regeneration retains the fix. The [exact patch](../../patches/apr-24-bundled-expat-ppc-endian.patch)
contains the complete working-source delta. Neither Apple snapshot nor the
separate official `expat-9` source is modified.

## Source-only verification

`python3 -m unittest discover -s tests -p 'test_apr_bundled_expat_ppc_endian.py' -v`
checks pinned snapshot blob IDs, the exact patch, template ordering, the four
static endian-selection cases, and the existing scanner/runtime fallback paths.
The path-scoped workflow runs only this Python source test. No compilation,
linking, build tool, compiled CI job, or hardware run is authorised or claimed.
