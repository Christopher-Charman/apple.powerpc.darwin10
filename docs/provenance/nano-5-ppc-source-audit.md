# nano-5: reviewed unchanged PowerPC source

Apple's annotated `nano-5` tag object is
`3e1343c30954c9744a379da9362af989c8c00e1b` and resolves to
`cf8ad08682f1e57ffcd225928672f3bd1dce3255`. Every Snow Leopard manifest
from 10.6 through 10.6.8 uses this tag.

The pristine and active trees are identical at
`8e89e8dd255729bfc141d768bf51628afd0f40cd`.

Apple's Makefile delegates architecture selection to
`CoreOS/ReleaseControl/GNUSource.make`, supplies no component-local
`ARCHS`/`VALID_ARCHS` override, and applies one configure patch for
ncurses-wide-character library detection. The Makefile blob is
`6603dae83a0272020a8875c2514512c83e585cb5`; the patch blob is
`a1040286c5f2f44e6fb37083d578382c6424e39a`; the upstream 2.0.6 archive is
`9407295e25b72ba9ab5a42368ff3a6c9a9ea6501`.

Static inspection of the packaged 2.0.6 source finds no endian- or
word-size-frozen configure policy and no Intel-only implementation selector.
Its GNU config helpers recognise PowerPC/PowerPC64 and Darwin, including a
Darwin fallback to `powerpc`.

Mutation: **none**. This is static source/build-policy review only; no
compilation, editor execution, terminal interaction or runtime validation was
performed on PowerPC-Darwin.org.
