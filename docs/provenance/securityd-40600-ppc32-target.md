# securityd-40600: explicit PowerPC32 native daemon target

Apple's final Snow Leopard `securityd-40600` tag object is
`2e94303971e3ef82d2e7a5e14c127ff7b8911812` and resolves to commit
`7ae3c7dd86c32df60cd98c9daab58eed858541fb`.

Snow progresses through `securityd-36975` (10.6–10.6.1),
`securityd-37180` (10.6.2), `securityd-37613` (10.6.3–10.6.4),
`securityd-40120` (10.6.5–10.6.6), and `securityd-40600`
(10.6.7–10.6.8).

The immutable 10.6.8 release tree is
`6c708bd3a67ad6ebcb37ddbbdb7d2c992a442e34`; its project blob is
`c27df0a68e049cd0976c092721cb3a9953ed762c`.

The PPC-era 10.5.8 predecessor is `securityd-36489`, tag object
`e55862b90da2ff71f6590a534a66b62b8c6f3aa6`, commit
`dcd4579c66111e3ec00a076f8f471423be6fa63c`. The 36489→40600 sequence
contains five Apple commits and substantial authorization, auditing,
connection, code-signing, database/keychain, server/session, transition,
DTrace and order-file changes.

## Source representation review

The later Snow source is preserved exactly. Static review found no
`__i386__`, `__x86_64__`, `__ppc__` or `__ppc64__` implementation
fork in the final `src/` tree.

The changed code generally improves or preserves ABI-width correctness:

- file I/O result handling uses `ssize_t` rather than unsigned `size_t`;
- collection loops use CoreFoundation `CFIndex`;
- IPC paths use `mach_port_t`, `audit_token_t`, `pid_t`, `uint32`
  and generated interface types rather than pointer-to-integer casts;
- shared-memory notification fields use
  `OSSwapHostToBigInt32` / `OSSwapBigToHostInt32`, making byte order
  explicit on big-endian PowerPC;
- the changed order-file manglings track deliberate IPC/interface type
  changes and are retained with the Snow source.

Representative final blobs are:

- `src/transition.cpp`:
  `09a01b814d9a24003a0a16c57cc05b0e36f9e19e`
- `src/server.cpp`:
  `b5f29018a0f036dff9375735b301abf5eed1384f`
- `src/SharedMemoryServer.cpp`:
  `2c82c6827c458918abe301ccda243faff03b8f6a`
- `src/AuthorizationRule.cpp`:
  `61fb2c5dc014b9d6d2e8b0b239614c159486c0ac`
- `src/securityd.order`:
  `8c328e26e8b08a486c254561016fb554d88c3edc`

## Native daemon target

The PPC predecessor used a legacy PBXToolTarget. Snow modernizes securityd to
a source-bearing PBXNativeTarget
`AA6D4B890E6F3BB80050206D`
(`com.apple.product-type.tool`) with Sources, Frameworks and CopyFiles
phases plus dependencies on the retained generator/aggregate machinery.

Its four native configurations are:

- Development — `AA6D4B8C0E6F3BB80050206D`
- Deployment — `AA6D4B8D0E6F3BB80050206D`
- normal with debug — `AA6D4B8E0E6F3BB80050206D`
- Default — `AA6D4B8F0E6F3BB80050206D`

Development previously selected `$(NATIVE_ARCH)`; the remaining three
inherited architecture. The normal-with-debug and Default configurations
already retain Apple's `GCC_MODEL_TUNING = G5` intent.

All four native daemon configurations now set:

```
ARCHS = ppc;
VALID_ARCHS = ppc;
```

The PBXProject configurations and the `mig`, `startup`, and `DTrace`
aggregate targets remain byte-identical to Apple's 10.6.8 project.

The resulting active component tree is
`3ccad2ed32454d3a72bfa321347e5125c03bd159`; its project blob is
`2c405a789924ba0d527daa5e47c4c81ba6563b42`. All implementation,
header, DTrace, plist and generated-order source bytes remain pristine.

Exact delta:
`patches/securityd-40600-ppc32-target.patch`.

Machine-readable record:
`patches/securityd-40600-ppc32-target.json`.

Regression:
`tests/test_securityd_40600_ppc32_target.py`.

No compilation, linking, daemon startup, authorization/keychain operation,
IPC exchange, DTrace execution or runtime validation is performed on
PowerPC-Darwin.org.
