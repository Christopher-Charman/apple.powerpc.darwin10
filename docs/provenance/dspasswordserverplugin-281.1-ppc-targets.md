# DSPasswordServerPlugin-281.1: bind PasswordServer auth targets to PPC32

Target: Apple's exact Snow Leopard 10.6.8 `DSPasswordServerPlugin-281.1` source, upstream commit `df46f103d4712e066acb37a762258b811326640f`, pristine release tree `fd9f9ee61f0f4862855eed74413347a6ad9ed3b2`.

PowerPC base: `0c5865e71176f2ac64b17523fd0f166dc4782608`.

DirectoryService lineage check: Leopard `DirectoryService-514.25`, commit `310ba8e5163716c60b6bc3737c07c441326b5109`.

## Existing source correction

The working source already carries the separately documented big-endian PasswordServer reference fix:

`patches/DSPasswordServerPlugin-281.1-ppc-ref-decode.patch`

That change corrects the 32-hex-character/16-byte reference conversion bound in `AuthFile.mm`. It does not alter the Xcode project or determine which architecture the auth products build.

The Xcode project itself was still byte-identical to Apple's pristine 10.6.8 project before this restoration.

## Consumer architecture contract

The `PasswordServerPlugin` target produces `PasswordServer.dsplug` under DirectoryService's plugin directory and links with:

```
-bundle_loader /usr/sbin/DirectoryService
```

The `PasswordServerFramework` target produces the private PasswordServer framework that the DirectoryService daemon weak-links.

Those binaries therefore need to match the architecture of the daemon that loads them.

This is specifically a **PPC32** contract, not a PPC64 widening:

- Leopard `DirectoryService-514.25` builds the daemon for `ppc, i386` and declares only `ppc i386` valid.
- Snow `DirectoryService-621.12` adds x86_64 to the Intel side but still excludes ppc64 from the daemon's valid architectures.
- the current PowerPC working daemon selects PPC32 for the owned target.
- both PasswordServer targets themselves explicitly list `ppc` as valid in all Development/Deployment/Default configurations.

Leaving those PasswordServer configurations at `$(NATIVE_ARCH_ACTUAL)` makes the auth products depend on the build host and can therefore produce an architecture that cannot be loaded by the PPC32 DirectoryService daemon.

## Restoration

All three configurations for both native auth targets now select:

```
ARCHS = ppc;
```

Affected target/configuration IDs:

- PasswordServerPlugin: `AAA5BEB5`, `AAA5BEB6`, `AAA5BEB7`
- PasswordServerFramework: `AAA5BEBD`, `AAA5BEBE`, `AAA5BEBF`

No auth implementation source is changed by this patch. The earlier big-endian reference repair remains independently preserved and guarded.

Exact project delta: `patches/DSPasswordServerPlugin-281.1-ppc-targets.patch`. Machine-readable provenance: `patches/DSPasswordServerPlugin-281.1-ppc-targets.json`.

No compilation, framework/plugin linking, installation, DirectoryService launch, authentication testing, or hardware validation is performed on PowerPC-Darwin.org.
