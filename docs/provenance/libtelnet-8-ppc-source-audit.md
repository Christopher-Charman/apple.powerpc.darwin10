# libtelnet-8: reviewed unchanged PowerPC source

## Source identity

Apple's annotated `libtelnet-8` tag resolves to commit
`389d9615db2479527a7008ecf87e192fd2246de5`. The exact Snow release tree
and the active PowerPC tree are both
`382c871cb9284d7a61b78fc21f4504b6f9d82e26`.

The reviewed public/release blobs match exactly:

- `Makefile`: `01ab35e01a6f5577cb0ce550a5ee947ad544da1a`
- `auth.c`: `f10e6ecde752aa7048788585095abe8f7ca8c3b4`

The 10.5.8 predecessor is `libtelnet-7`, commit
`2a9f4d51d963f28c8b44f2278fcc06252f8b8125`. The `7 → 8` upstream
delta is one commit and changes only `GNUmakefile`, `Makefile`, and
`auth.c`.

## Build-policy review

Snow's `Makefile` declares:

```
Project = telnet
ProductType = staticlib
include $(MAKEFILEPATH)/CoreOS/ReleaseControl/BSDCommon.make
```

It has no component-local `RC_ARCHS`, `ARCHS`, `VALID_ARCHS`, i386 or
x86_64 restriction. The exact Snow `CoreOSMakefiles-63` dependency provides
the architecture path used by this project:

- `ReleaseControl/Common.make` derives
  `CC_Archs = $(RC_ARCHS:%=-arch %)`;
- `Standard/Implicit.make` includes `$(CC_Archs)` in `CC_Flags`;
- `BSDCommon.make` compiles each C source with its style `CFLAGS` and
  archives the resulting objects with `libtool -static`.

The component therefore does not need a project-specific PPC architecture
edit.

## Snow predecessor delta

The Snow makefile disables the former default `ENCRYPTION`,
`DES_ENCRYPTION`, and `KRB4` defines while retaining KRB5/RSA/authentication
support. Its only C-source delta adds `#ifdef ENCRYPTION` / `#endif` around
`auth_encrypt_user(savename)`, matching that new build policy. This is not
an Intel-specific change.

A static scan of all tracked C/header files finds no `__i386__`,
`__x86_64__`, `__ppc__`, `__ppc64__` or architecture-selector branch.
That absence is evidence of architecture-neutral source selection, not a
claim that all external Kerberos/RSA dependencies are runtime-validated.

## Acceptance

Mutation: **none**. The exact Snow source is accepted for the PPC32 working
tree. Validation is static source/build-policy only; no compilation, linking,
telnet authentication, encryption, Kerberos, RSA, network or runtime testing
is performed on PowerPC-Darwin.org.
