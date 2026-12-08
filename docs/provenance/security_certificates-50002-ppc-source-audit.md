# security_certificates-50002: reviewed architecture-neutral Snow payload

Apple's Snow Leopard `security_certificates-50002` tag object is
`b523f61427c920edd648a3bb7e151e72f674033d` and resolves to commit
`25df8b4bb663c8d5819d0ab43ae631a0000a3723`.

The pristine and active 10.6.8 trees are byte-identical at
`0fc57a585b04df9cd1db0d11139dbe03f2210cfa`.

This component does not build a machine-code product. Its Xcode project
contains one `PBXAggregateTarget` for copying built keychains/trust data and
one `PBXLegacyTarget` that invokes the top-level Makefile. There is no
`PBXNativeTarget` or `PBXSourcesBuildPhase`. The Makefile's `build`,
`installhdrs`, `installsrc`, and `clean` actions are null operations;
its install action only creates the CRL cache directory with ownership/mode
metadata.

Static inspection of the complete 50002 tree finds no C, C++, Objective-C or
assembly source and no Mach-O/fat binary payload. Executable files are shell
scripts; keychains, certificates, DER/CRT/CER files and plists are data.

Snow's final `40570 → 50002` update is one commit. It changes trust/keychain
payloads, EV/trust settings, root certificate membership and project metadata;
it does not introduce compiled code or an architecture-specific build target.

Pinned blobs:
- `Makefile`: `1c73c7e3d83a0c874a21794b718fad3277a3895c`
- `security_certificates.xcodeproj/project.pbxproj`:
  `557ce350ff92b71c165ecf97cf3daf1823f393e5`

Mutation: **none**. This acceptance is limited to static source/package and
architecture-neutral payload review. It does not claim certificate-policy
correctness, keychain loading, CRL cache behavior, Security.framework
integration or runtime validation.

No compilation is performed on PowerPC-Darwin.org.
