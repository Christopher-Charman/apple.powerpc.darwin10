# ntp-45.1: reviewed unchanged PowerPC Snow source

Apple's annotated `ntp-45.1` tag object is
`fa8fb17a00aba9195b096534a8850fd0825b30ca` and resolves to commit
`f91d233af54702a352cfb83fefeee6bd9acd3aa1`.

Every Snow Leopard manifest from 10.6 through 10.6.8 uses `ntp-45.1`.
The pristine 10.6.8 and active PowerPC trees are identical at
`da626e47a53627278df7cc007271e69baee3117b`.

## PowerPC build path

The Apple wrapper includes
`CoreOS/ReleaseControl/GNUSource.make` and does not define a local
`ARCHS` or `VALID_ARCHS` narrowing. The GNU release-control layer includes
`Common.make`, where XBS `RC_ARCHS` is transformed into
`CC_Archs = $(RC_ARCHS:%=-arch %)`; `Standard/Implicit.make` folds that
into `CFLAGS`, and `Common.make` exports those flags into configure/build.

The NTP wrapper adds warnings/security definitions through
`Extra_CC_Flags`; it does not replace the XBS architecture list.

## Big-endian and protocol representation

The packaged NTP 4.2.4p4 source
(blob `c9d7d2563e29be73b28828e0cb98a81f99458bf0`) recognises Darwin
PowerPC/PowerPC64 through GNU config helpers.

Its byte-order policy is explicit:

- `include/ntp_machine.h` maps `WORDS_BIGENDIAN` to
  `XNTP_BIG_ENDIAN`, otherwise to `XNTP_LITTLE_ENDIAN`;
- `include/ntp_fp.h` serializes fixed-point timestamp halves using
  `htonl` / `ntohl`;
- address, port, control, authentication, and crypto metadata paths use
  `htonl`, `ntohl`, `htons`, and `ntohs`;
- refclock sources contain explicit big-endian conditional handling where
  device wire formats require it.

Apple's patch stack changes socket behavior, DNS/IPv6 integration, wake/time
policy, OpenSSL compatibility, and command formatting. Static search finds no
Intel-only CPU selector or PowerPC exclusion in the applied patch set.

## Acceptance

Mutation: **none**. The exact Snow source/package is accepted as the PowerPC
working source. This is static source/build-policy/protocol-representation
review only. It does not claim successful compilation, daemon startup,
clock adjustment, network synchronization, crypto operation, or runtime
validation.

No compilation is performed on PowerPC-Darwin.org.
