# security_crlrefresh-36090: explicit PowerPC32 executable target

Apple's Snow Leopard `security_crlrefresh-36090` tag object is
`90bc5dec8c441c3adb8a54d0b2e8e371e37e1b6c` and resolves to commit
`a86efb3d8f6a17c5c6b2168376d7533c102de74b`. The immutable 10.6.8
release tree is `8a3915a821179a91b107805ad0399bd92de1f362`; its project blob is
`f5d2817a68519bdcf90f6b931c302bbf81a8b292`.

The PPC-era predecessor is `security_crlrefresh-31832`, commit
`691ff653c8390f67ba82890206afb1862de0cb9d`. Its sole implementation
source, `src/crlRefresh.cpp`, is byte-identical to Snow at
`ca3ea209d50a2008bccb8fc9ccb76f9f6c3a6aff`; the upstream 31832→36090
change is project metadata only.

The Snow project has one native `crlrefresh` tool target
(`4CA1FEB5052A3C6D00F22E42`). Development, Deployment and Default inherit
host/Xcode architecture. For the PowerPC reconstruction those three native
configurations now set `ARCHS = ppc` and `VALID_ARCHS = ppc`. The three
PBXProject configurations remain unchanged.

No implementation, headers, man page, dependency, install path, network/CRL
logic, ocspd interface or framework linkage changes. The active component tree
is `482a84fafda5e0741fd97b51ae95fe22aeb52543`; patched project blob
`02795b9004f26a444bc590cd14655c0e56a16187`.

Exact delta: `patches/security_crlrefresh-36090-ppc32-target.patch`.
Machine record: `patches/security_crlrefresh-36090-ppc32-target.json`.
Regression: `tests/test_security_crlrefresh_36090_ppc32_target.py`.

No compilation, linking, CRL fetch/refresh, ocspd interaction, cache mutation
or runtime validation is performed on PowerPC-Darwin.org.
