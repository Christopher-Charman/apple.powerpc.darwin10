# openmpi-8: reviewed unchanged PowerPC Snow source

Apple's annotated `openmpi-8` tag object is
`ce8ea6f363d86b882514c499e55bd835a75d379d` and resolves to commit
`acdb488389f32a0daea332a65d36c4636f1583eb`.

Every Snow Leopard manifest from 10.6 through 10.6.8 uses `openmpi-8`.
The pristine and active trees are identical at
`3ec8d360ea2bff2392e8d47d4b7ce2a728a5ff2b`.

## Explicit Apple PowerPC fat-build path

Apple disables the generic GNU configure/build/install targets and delegates
the product build to `buildfat.sh`.

That script iterates each `RC_ARCHS` member independently. It maps:

- `ppc` → `powerpc-apple-darwin<release>`
- `ppc64` → `powerpc64-apple-darwin<release>`
- `i386` and `x86_64` to their corresponding Darwin hosts

and passes `-arch $arch` to C, C++, and Objective-C compiler flags. It
installs each architecture into a separate root and then uses `lipo -create`
to combine binaries, libraries, and modules.

The same script constructs a multi-architecture `mpi.h` with explicit
`__ppc__`, `__ppc64__`, `__i386__`, and `__x86_64__` configure
sections.

## Packaged PowerPC runtime support

The packaged Open MPI 1.2.8 source
(blob `aab3a1d125ea42e8488d7e515b2b186a956edd6b`) contains dedicated
PowerPC implementation paths rather than only generic host detection:

- `OMPI_POWERPC32` and `OMPI_POWERPC64` architecture identifiers;
- `OMPI_DARWIN` defined as Darwin / OS X on PowerPC;
- generated `atomic-powerpc32-osx.s`,
  `atomic-powerpc32-64-osx.s`, and `atomic-powerpc64-osx.s`;
- PowerPC atomic and timer headers;
- Darwin backtrace support for both PowerPC 32-bit and 64-bit contexts;
- explicit heterogeneous big/little-endian datatype and TCP transport logic.

`opal/include/opal/types.h` contains byte-swap implementations guarded by
`WORDS_BIGENDIAN`, and the datatype architecture layer detects host byte
order at runtime/configure time for heterogeneous communication.

## Apple patch boundary

Apple applies `romio-suspend.diff`, `xgrid.diff`, and
`Makefile.in.diff`. Those patches modify ROMIO suspend behavior, Xgrid
integration, and build policy. They do not remove the PowerPC host cases,
PowerPC atomics, or big-endian support.

Pinned wrapper/patch blobs:

- `Makefile`: `6cb235e3f4b57187eac8da4cf5717356300bf944`
- `buildfat.sh`: `55fbd92ad44f463ab50d18b16cb7b41e83e23933`
- `openmpi-1.2.8.tar.bz2`: `aab3a1d125ea42e8488d7e515b2b186a956edd6b`
- `files/Makefile.in.diff`: `bb30d9a180d687a655ce8ad22d02d4538a93eb25`
- `files/romio-suspend.diff`: `4fbd42ebd12710cb2d4887d48ce41e1fab981c9f`
- `files/xgrid.diff`: `cacca6907b3649156dbb8e9323b09d1d1c336617`

## Acceptance

Mutation: **none**. The exact Snow source/package is accepted as the PowerPC
working source. This is static source/build-policy/architecture/endian review
only. It does not claim successful compilation, MPI launch, inter-process
communication, network transport, ROMIO I/O, or runtime validation.

No compilation is performed on PowerPC-Darwin.org.
