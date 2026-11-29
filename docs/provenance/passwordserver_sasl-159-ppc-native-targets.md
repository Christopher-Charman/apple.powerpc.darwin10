# passwordserver_sasl-159: bind explicit native targets to PPC32

Target: Apple's exact Snow Leopard 10.6.8 `passwordserver_sasl-159` source, upstream commit `762e1db212bb51465fab77d39de17c329bc8083b`, pristine tree `43af0f38c3a822d1b3ae32ca4c121e0d7a58d25c`.

PowerPC base: `049b7b4737767055b75abc84695770d7315a60bf`, after the PasswordServer DirectoryService plugin/framework architecture restoration.

Historical donor: Leopard `passwordserver_sasl-118.1`, commit `52552d1806aea2eb1e555184cd6ed21dc3a15271`.

## Scope

Most Snow SASL runtime targets do **not** hard-code an architecture. The core `libsasl2` target and the standard anonymous/CRAM/DIGEST/PLAIN/login/MySQL/NTLM/OTP mechanism targets inherit the architecture requested by the project/build invocation and are intentionally left unchanged.

Six installed/runtime target families do override that requested architecture:

- native GSSAPI SASL bundle — `$(NATIVE_ARCH_ACTUAL)`
- sasldb SASL bundle — `$(NATIVE_ARCH)`
- sasldb static library — `$(NATIVE_ARCH)`
- saslauthd daemon — `$(NATIVE_ARCH)`
- saslpasswd2 — `$(NATIVE_ARCH)`
- sasldblistusers2 — `$(NATIVE_ARCH)`

Each has Development, Deployment and Default configurations, for 18 explicit host-native selectors.

## Why these are target products

Snow's top-level `ALL` aggregate depends on:

- `KerberosTargets`
- `SecondaryTargets`
- `TertiaryTargets`

`KerberosTargets` depends on the GSSAPI plugin. `SecondaryTargets` builds the core library and primary mechanism bundles. `TertiaryTargets` depends on the sasldb bundle/library, saslauthd, saslpasswd2 and sasldblistusers2.

These are therefore part of the intended target build graph, not tools that need to execute on the build host.

Leopard's SASL tree likewise treats the corresponding products as installed PPC-capable targets and declares `ppc` valid. The native selectors worked when Apple's build host itself was PowerPC; they become wrong for deterministic cross-building from an Intel host.

## PowerPC contract

The PasswordServer/DirectoryService chain this source serves is PPC32. The DirectoryService daemon is deliberately not PPC64 in Leopard or Snow, and the PasswordServer plugin/framework are now bound to PPC32.

Accordingly the explicit host-native overrides are restored to:

```
ARCHS = ppc;
```

This does not force an architecture onto the core SASL library or ordinary mechanism targets; those continue to honor the architecture supplied by the outer build.

Exact delta: `patches/passwordserver_sasl-159-ppc-native-targets.patch`. Machine-readable provenance: `patches/passwordserver_sasl-159-ppc-native-targets.json`.

No compilation, SASL bundle/library linking, installation, saslauthd execution, DirectoryService authentication test, or hardware validation is performed on PowerPC-Darwin.org.
