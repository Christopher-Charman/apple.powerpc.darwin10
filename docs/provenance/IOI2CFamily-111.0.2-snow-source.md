# IOI2CFamily-111.0.2: materialize the Snow Leopard PowerPC source

## Identity chain

The Darwin 10.6.8 superproject already pins `IOI2CFamily` as a gitlink at commit:

```
7e0cc3f7e809668d5ec44d360b6e8974348b7537
```

That is exactly the Apple OSS commit represented by `IOI2CFamily-111.0.2`. The recovered source tree is:

```
fd6506dace2f0886ec3e83d994fc3e44bba7e3c8
```

and contains 18 tracked blobs.

The active working source at `src/powerpc/IOI2CFamily-111.0.2/` is materialized directly from that exact repository tree. Therefore:

- active PowerPC tree = `fd6506dace2f0886ec3e83d994fc3e44bba7e3c8`;
- recovered comparison/dependency tree = the same tree;
- Snow Leopard 10.6.8 superproject gitlink = Apple commit `7e0cc3f7e809668d5ec44d360b6e8974348b7537`.

No source file is modified during promotion.

## Existing PowerPC build contract

The source already carries an explicit PowerPC-only build contract. The Development, Deployment and Default configurations for the major products all declare:

```
VALID_ARCHS = ppc;
```

including:

- `IOI2C.framework`;
- `IOI2CFamily.kext`;
- `IOI2CControllerPMU.kext`;
- `IOI2CControllerSMU.kext`;
- `IOI2CControllerPPC.kext`;
- `IOI2CUserLib.a`.

There is therefore no architecture-selector restoration to invent for this source. Materialization makes an already-PowerPC Snow Leopard dependency first-class in the active source tree.

## Why promotion is justified

Unlike the Leopard-only donor layers, IOI2CFamily has direct Snow Leopard provenance: the 10.6.8 superproject itself references this exact commit. The source is also a verified dependency of the recovered PowerPC I²C, thermal/fan/GPIO and onboard-audio layers.

The active working copy is consequently classified as Snow Leopard source materialization rather than a Leopard KEXT backport.

## ApplePMU provider boundary

`IOI2CControllerPMU.kext` is a real source-phase target in this exact Snow
project and is already PPC-constrained. Its `start()` waits for the
`ApplePMU` service and all PMU-bus transactions are forwarded through the
later `sendMiscCommand` platform-function parameter block. Source identity and
PPC build intent are therefore accepted here, while successful runtime use of
that controller remains dependent on the separately reconstructed Snow-compatible
ApplePMU provider.

This dependency is mapped in
`docs/provenance/ApplePMU-snow-client-contract.md`.

## Validation boundary

This promotion proves source identity and build-policy intent only. It does not claim that Xcode 3.x can currently compile/link the project against the rest of the reconstructed tree, nor that the controllers have been loaded or exercised on hardware.

No compilation, I²C transaction, KEXT loading or hardware validation is performed on PowerPC-Darwin.org.
