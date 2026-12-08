# security_systemkeychain-39457: explicit PowerPC32 tool targets

Apple's Snow Leopard `security_systemkeychain-39457` tag object is
`a15cb4bd6f7b458d7b7517816046947d059485b0` and resolves to commit
`91bdfc9703efcee41ad2be0e9b71bac168bab2cb`. Snow uses
`security_systemkeychain-36515` through 10.6.4 and updates to 39457 for
10.6.5–10.6.8.

The immutable 10.6.8 release tree is
`a2038a686d0d1529957c44e8b72fb02adec0df89`; its Xcode project blob is
`d6cf9383683145c8670fcc9dcb0e0caeb4fcdb94`.

The 10.5.8 PPC predecessor is `security_systemkeychain-33578`, tag object
`78b2e0f6978b3637145a080484d4ac0caae7d7b8`, commit
`7a88accbdf8a574bd871248638f02701686eacf4`. The 33578→39457 delta is
two commits. It modernizes codesigning/request handling and converts the
historical `security_systemkeychain` PBXToolTarget into a PBXNativeTarget
while retaining the same target ID and build-configuration list. The other
three native tools—`tokenadmin`, `codesign`, and `csreq`—already exist
as native PPC-era targets.

The changed source was reviewed for CPU-family, endian and width assumptions.
The final source contains no `__i386__`, `__x86_64__`, `__ppc__` or
`__ppc64__` implementation fork. Width-sensitive changes use native or
API-defined types such as `CFIndex`, `string::size_type`, `UInt32` and
`sizeof`; later Snow codesigning/keychain behavior is retained.

## PowerPC target selection

The 10.6.8 project has four source-bearing native executable products:

- `security_systemkeychain` / product `systemkeychain`
  (`4CA1FEB5052A3C6D00F22E42`)
- `tokenadmin` (`52558D310B274C4400CD7E39`)
- `codesign` (`C21CFB690A24CBDB006CD5B1`)
- `csreq` (`C297EE4E0AAE898700084FFC`)

Each owns a Sources phase and each has Development, Deployment and Default
configurations that previously inherited host architecture. The
`tokenadmin`, `codesign`, and `csreq` settings also retain Apple's
existing `GCC_MODEL_TUNING = G5` where present.

All twelve native configurations now set:

```
ARCHS = ppc;
VALID_ARCHS = ppc;
```

The aggregate `World` target and PBXProject Development/Deployment/Default
configurations remain byte-identical to Apple's 10.6.8 project policy.

The resulting active component tree is
`bc0c2c50ab855d067d03d14e235ff308060ccd02`; the patched project blob is
`fc396185368a52ea41ca2aa7c5175bd8e7d9f03b`. Every implementation,
header, script, plist and manpage blob remains identical to the pristine
10.6.8 release tree.

Exact delta:
`patches/security_systemkeychain-39457-ppc32-targets.patch`.

Machine-readable record:
`patches/security_systemkeychain-39457-ppc32-targets.json`.

Regression:
`tests/test_security_systemkeychain_39457_ppc32_targets.py`.

No compilation, linking, code signing, keychain mutation, token operation or
runtime validation is performed on PowerPC-Darwin.org.
