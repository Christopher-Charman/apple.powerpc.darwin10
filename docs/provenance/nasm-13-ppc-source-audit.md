# nasm-13: reviewed unchanged PowerPC host-tool source

Apple's annotated `nasm-13` tag object is
`31201cfe1a372e893056b119eddc23ee949492b4` and resolves to
`bfda7352b0110fc2c3881f2ae6debcd089a93128`. Every Snow Leopard manifest
from 10.6 through 10.6.8 uses this tag. The pristine and active trees are
identical at `b9258b0bfa05f43364bb9ab43162ad13b12b9062`.

## PowerPC host build

Apple's local `GNUSource.make` configures/builds/installs one directory per
`RC_ARCHS` member. It translates `ppc` to `powerpc`, invokes the C/C++
compiler with `-arch $$arch`, and merges per-architecture install roots
with `merge-lipo`.

The Apple top-level Makefile selects `Install_Target = install_everything`.
Upstream `Makefile.in` defines that target as `everything install
install_doc`; `install` installs only `nasm`, `ndisasm`, and their man
pages. The optional RDOFF helper suite has a separate `install_rdf` target
and is not part of Apple's Snow product install path.

## Big-endian cross-assembler behavior

NASM's main output support is intentionally host-independent. `nasmlib.h`
defines `WRITESHORT` and `WRITELONG` by emitting individual low-to-high
bytes, rather than writing host-order integers. RDOFF output modules used by
the assembler invoke these helpers for headers/relocations and explicitly
convert address/data fields to little-endian. The upstream changelog also
records a historical fix for `DB` when NASM runs on a big-endian machine,
and the internal design document states that NASM is intended as portable
ANSI C without a little-endian host assumption.

Pinned blobs:
- Apple Makefile: `f358ee787fa218a04eba98ad69414880ad06a1c5`
- Apple `GNUSource.make`: `6a7c75be12d3cdc68a06685dcaf6f59c07699aad`
- `nasm/Makefile.in`: `c7915df19109f45752a88d025cb07ecc8f7c8f98`
- `nasm/nasmlib.h`: `ea1accbd22063c8288132733eb13fb9a599ee8f0`
- `nasm/output/outrdf.c`: `dff7cad0af12f37a0a0157921942ed743445450f`
- `nasm/output/outrdf2.c`: `0baca45a31a61ec4c91a2cba2a0bb1c00569d31f`
- `nasm/CHANGES`: `27d501d06c36bd39dcd95302be6171903d445520`
- `nasm/doc/internal.doc`: `88f06bc244d4a9b17690737c1e2fb04f580452ce`

## Optional RDOFF utilities

The separate `nasm/rdoff` helper programs contain upstream comments about
remaining little-endian assumptions. They are not built or installed by
Apple's `install_everything` path. This acceptance therefore covers the
Snow-installed NASM/NDISASM product path and assembler output modules; it
does not assert that optional `make rdf` / `install_rdf` utilities are
independently PPC-safe.

Mutation: **none**. No compilation, assembly, disassembly, generated-object
inspection, or runtime validation was performed on PowerPC-Darwin.org.
