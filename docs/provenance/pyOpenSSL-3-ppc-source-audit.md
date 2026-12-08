# pyOpenSSL-3: reviewed unchanged PowerPC Snow source

Apple's annotated `pyOpenSSL-3` tag object is
`1222b6ef91a3c7e3e857864b1b351bb767134b82`, resolving to commit
`3550642236344a05feaa9035b09767b97380b74d`.

Every Snow Leopard manifest from 10.6 through 10.6.8 uses
`pyOpenSSL-3`. The pristine and active trees are identical at
`1d160e5d9a35b617fb2d8d2b2bc48db4becbbc20`.

## Architecture propagation

The Apple wrapper includes
`CoreOS/ReleaseControl/Common.make`. The exact Snow
`Common.make` derives `CC_Archs = $(RC_ARCHS:%=-arch %)` and exports
both `CFLAGS` and `LDFLAGS` through `Environment`. The included
`Standard/Implicit.make` builds both flag sets from `CC_Archs`.

The wrapper invokes:

`$(Environment) /usr/bin/python setup.py build`

and likewise for install, so Python distutils receives the architecture-bearing
compiler/linker environment rather than a component-local Intel-only target
list.

## Extension source boundary

The packaged pyOpenSSL 0.7 source defines three native extensions:
`OpenSSL.crypto`, `OpenSSL.rand`, and `OpenSSL.SSL`. Its
`setup.py` selects only Windows versus non-Windows/OpenSSL library naming
and Darwin include/library search paths. Static source inspection finds no
`__i386__`, `__x86_64__`, `__ppc__`, PowerPC-only exclusion,
`WORDS_BIGENDIAN`, or host-byte-order implementation split in the native
extension sources.

Apple applies `CVSid.patch`, `PyObject.patch`, and `unused.patch`.
Those patches adjust source identifiers, Python object initialization and
unused-variable cleanup; they do not narrow architecture selection.

Pinned blobs:

- `Makefile`: `efa9d78aa77a2490d4be8b8bbb5e26bffcb7612d`
- `pyOpenSSL-0.7.tar.gz`: `ee3946ce6b88af1f4763d2c17c6a3c9290e115a0`
- `patches/CVSid.patch`: `a7b7f0bd5bce79994ff68b41f77f2213c6c4283c`
- `patches/PyObject.patch`: `18c1b581cfc23313f86dd9e46165c36d12bb8e9a`
- `patches/unused.patch`: `bf4855f44a0debea53d428ff1569e8010231c811`

Mutation: **none**. This is static source/package/build-policy review only.
It does not claim successful Python extension compilation, linking against
OpenSSL, import, TLS operation or runtime validation.

No compilation is performed on PowerPC-Darwin.org.
