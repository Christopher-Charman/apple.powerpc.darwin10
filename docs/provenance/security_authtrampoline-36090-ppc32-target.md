# security_authtrampoline-36090: explicit PowerPC32 executable target

Apple's Snow Leopard `security_authtrampoline-36090` tag object is
`d738a8d894e0327f74e15550917ad110dc1904a9` and resolves to commit
`b70041f59d00d0df872446b93f1d0883f1cbb125`. The immutable 10.6.8
release tree is `47ad97f943cf2676a9d4ef5c10e1ebfba4cc1c4f`; its Xcode project
blob is `0315141db949c4243372bfd1f86e9798dd9166bb`.

The PPC-era predecessor is `security_authtrampoline-32534`, commit
`afe06d64a0838da551664143faaffa956184c3bc`. The 32534 → 36090
implementation delta is architecture-neutral: `AuthorizationTrampoline.cpp`
adds `Security/AuthorizationTags.h` and replaces the literal
`"system.privilege.admin"` with `kAuthorizationRightExecute`. The Snow
source retains its explicit host-to-network conversion of authorization
status values through `security_utilities/endian.h`.

The Snow Xcode project has one native executable target,
`security_authtrampoline` (`4CA1FEB5052A3C6D00F22E42`,
`com.apple.product-type.tool`). Its Development, Deployment and Default
native configurations inherit architecture and contain neither `ARCHS` nor
`VALID_ARCHS`. For the PowerPC reconstruction those three native
configurations now set:

```
ARCHS = ppc;
VALID_ARCHS = ppc;
```

The three PBXProject configurations remain unchanged. No implementation,
header, documentation, build phase, framework dependency, install path,
setuid mode, authorization-right semantics, environment handoff or file
descriptor behavior changes.

The resulting active component tree is
`24470742d0f52de30d6140d579582e9900c1dd62`; the patched project blob is
`9f20cfd9a67acd1bf9aee035975b0a23e72a200d`.

Exact delta:
`patches/security_authtrampoline-36090-ppc32-target.patch`.

Machine-readable record:
`patches/security_authtrampoline-36090-ppc32-target.json`.

Regression:
`tests/test_security_authtrampoline_36090_ppc32_target.py`.

No compilation, linking, setuid execution, Authorization Services operation,
tool execution or runtime validation is performed on PowerPC-Darwin.org.
