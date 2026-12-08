# security_dotmac_tp-38498: explicit PowerPC32 source-bearing bundle

Apple's Snow Leopard `security_dotmac_tp-38498` tag object is
`97c9fadc72fe9e31ac2f48f63b78e9c8f33ab0aa` and resolves to commit
`c3ac2e96573aab72f9d7f41363dd280dc05d597d`. Snow uses
`security_dotmac_tp-36564` through 10.6.3 and updates to 38498 for
10.6.4–10.6.8.

The immutable 10.6.8 release tree is
`821d0a02fb279b0767202cebb3764587f0b04472`; its Xcode project blob is
`b1ac4e88b146880cdbdb9f450f55550b583f7f4a`.

The last Leopard release is `security_dotmac_tp-33607`, tag object
`d5d07d3de1ed20fabac5c8df6b0783b56cc4495b`, commit
`ad0d3529660c97b6e3c0cdd87c2fa7d626d25aca`. The complete
33607→38498 delta is two commits and changes only the bundle Info.plist,
project metadata and one implementation line in `lib/dotMacXmlRpc.cpp`.
The source blob is unchanged from 33607 through early Snow 36564 at
`bb925014563c20d61595361dd99ac938b590c008`; 38498 changes only the
authentication argument so `CFHTTPMessageAddAuthentication` explicitly
requests `kCFHTTPAuthenticationSchemeDigest`, producing blob
`ccdabb480e1d9bfd79f5b962950d598fe46122b8`. This is protocol behavior,
not CPU-family, endian, pointer-width or ABI selection.

The project has two PBXNativeTargets, but only one contains compiled source:

- `dotmac_tp.bundle` (`0582D18D0648269100577DEB`,
  `com.apple.product-type.bundle`) owns Resources, Sources and Frameworks
  phases and all compiled DotMac TP implementation files.
- `security_dotmac_tp.framework` (`05B8665306C0211B005E1549`) has a
  Headers phase only, with no Sources or Frameworks phase and therefore no
  compiled payload to architecture-select.

Neither the Leopard nor Snow project explicitly selects `ARCHS` or
`VALID_ARCHS` for the bundle. For this PowerPC reconstruction only the
bundle's Development, Deployment and Default configurations now set:

```
ARCHS = ppc;
VALID_ARCHS = ppc;
```

The header-only framework, aggregate `world` target and PBXProject
configurations remain unchanged.

The resulting active component tree is
`3707f8d09c3e263fffe65db84739de908ebe1053`; the patched project blob is
`0c34f4b9d372c863e9aa8a19cb36b21c76a15193`.

Exact delta:
`patches/security_dotmac_tp-38498-ppc32-target.patch`.

Machine-readable record:
`patches/security_dotmac_tp-38498-ppc32-target.json`.

Regression:
`tests/test_security_dotmac_tp_38498_ppc32_target.py`.

No compilation, linking, trust-policy loading, XML-RPC/network operation or
runtime validation is performed on PowerPC-Darwin.org.
