# libdispatch-84.5.5: restore PPC example architectures

The shipping libdispatch Release target was restored separately. Two generic example projects still retained Snow Leopard Intel-standard architecture selectors:

- DispatchLife Release: `ARCHS_STANDARD_32_BIT`
- DispatchWebServer Debug and Release: `ARCHS_STANDARD_32_64_BIT`

Their project files were still byte-identical to the pristine 10.6.8 snapshot before this patch. This restoration selects `ARCHS = ppc` only in those example configurations. It does not alter libdispatch runtime code or assert runtime correctness.

Upstream: `libdispatch-84.5.5`, commit `72538b442a5112614507196d8d7ef94787f362b6`. Pristine release tree: `c5b42ddb7f3106cd0cdb7a4a664e5603f1e7cbd2`.

No compilation is performed on PowerPC-Darwin.org.
