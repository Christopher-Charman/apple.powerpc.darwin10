# syslog-100.2: reviewed unchanged PowerPC Snow source

Acceptance base: canonical `PowerPC` commit
`d733fc2b06b3f69bd5cddf3cabb8c30852162c55`, immediately after merged
PR #373.

Apple's active and pristine 10.6.8 `syslog-100.2` trees are byte-identical at
`8bd506ec9ed2c22f34cfbeffb656bfdbbae78091`.

Snow's syslog sequence is `syslog-97.1` for 10.6–10.6.2,
`syslog-100.0.1` for 10.6.3, and `syslog-100.2` from 10.6.4 through
10.6.8. The final source is therefore reviewed on its own source/build path,
with Leopard used only as historical PowerPC evidence.

## PowerPC build path

The top-level project and all four subprojects use
`CoreOS/ReleaseControl/BSDCommon.make`. The accepted
`CoreOSMakefiles-63` path includes `Common.make`, derives compiler
architecture flags from `RC_ARCHS`, propagates `RC_ARCHS` into recursive
subproject builds, and uses the resulting CFLAGS/LDFLAGS for compile and link
commands.

The component Makefiles do not replace that architecture set with an
Intel-only `ARCHS` or `VALID_ARCHS` list.

`aslcommon` has one explicit MIG detail when an SDKROOT is present:
`Extra_MIG_Flags = -arch $(firstword $(RC_ARCHS))`. For the reconstructed
single-architecture PowerPC build this selects `ppc`; it does not introduce
an Intel-only path. Its generated IPC definitions are shared by the
PowerPC-built static `aslcommon` library and the tools that link it.

## Source architecture and byte order

The syslog component source contains no `__i386__`, `__x86_64__`,
`__ppc__`, `__ppc64__`, PowerPC-specific source branch, or direct
byte-order selector.

Persistent ASL store message IDs are converted with
`asl_core_htonq()` / `asl_core_ntohq()`. The accepted
`Libc-594.9.5` implementation explicitly handles big-endian targets:
under `__BIG_ENDIAN__` both conversions return the 64-bit value unchanged;
the little-endian branch swaps the two 32-bit halves. This is the relevant
PowerPC byte-order path rather than an x86 assumption inside syslog.

Network ports use the standard `htons()` interface.

## Historical PowerPC boundary

The Darwin 9A581 build manifest records global
`RC_ARCHS = "ppc i386"` and `syslog = { ... version = 64; }` without a
syslog-specific architecture override. Leopard therefore provides direct
PPC32 precedent for the same BSDCommon/XBS project family.

## Acceptance

Mutation: **none**. The exact final Snow source is accepted unchanged for the
PowerPC working tree.

This is static source/build-policy validation only. It does not claim
successful compilation, launchd/service operation, ASL database
interoperability, network logging behavior, or PowerPC runtime validation.
No compilation is performed on powerpc-darwin.org.
