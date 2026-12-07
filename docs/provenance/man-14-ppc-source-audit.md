# man-14: reviewed unchanged PowerPC source

Apple's annotated `man-14` tag object is
`fea1b42902f29fef6a80970244d51939a1d3b890` and resolves to
`2c93b6008aa3397331c38f32d661d47aec6a03d8`. All Snow Leopard manifests
from 10.6 through 10.6.8 use this tag.

Release and active tree are identical:
`affe3bcdd6d79d9bc06b7c6789677f9ebfb004bb`.

Pinned blobs include:

- `Makefile`: `148bb5ff60549ec1292ffe7fea4d01be8f12af21`
- `man-1.6c.tar.gz`: `803be3d23b0b31bdf5750fea3c665a4b1a7d5a29`
- `patches/configure.diff`: `308a666b08169f0b6a18b11d587903327d54e052`
- `patches/src__Makefile.in.diff`: `13eeabda42ee3fc2cff1a8d1297380c7f6faa807`
- `patches/src__man.c.diff`: `84758e3927e3d33f65b04fca63e5051743db4e3e`
- `patches/src__manpath.c.diff`: `9c6669a33c46b3a41b197ae4b5c859563a73a9b3`

The wrapper delegates architecture selection to
`CoreOS/ReleaseControl/GNUSource.make`. Static review of the component
finds no `ARCHS`/`VALID_ARCHS` override, `__i386__`, `__x86_64__`,
or PPC exclusion. The Apple patch stack changes configuration, manpath,
quoting/shell safety, locale handling, install targets and documentation.
Those changes do not alter CPU-family selection or endian representation.

Mutation: **none**. This acceptance covers source/build-policy only; no
compilation, installation or runtime command execution was performed.
