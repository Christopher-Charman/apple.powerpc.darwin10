# AppleMacRISC4PE-204.0.9: promote the MacRISC4/U3 PowerPC platform expert

## Source identity

The immutable donor remains:

- Apple tag: `AppleMacRISC4PE-204.0.9`
- upstream commit: `2da5ad05042ee400eee42c47542922b351f8281c`
- donor tree: `83eef0342bb954fd7d8f999ea796f3e776586272`
- tracked blobs: 13

The active working source is:

- `src/powerpc/AppleMacRISC4PE-204.0.9/`
- active tree: `8b6c05dbe911cfa0a61c1b9202be8de5dcb39e1b`

All C/C++/header blobs are byte-identical to the donor. The only changed blob is
`AppleMacRISC4PE.xcodeproj/project.pbxproj`.

## PowerPC build-policy correction

The upstream Development configuration already contained `VALID_ARCHS = ppc`,
but Deployment and Default omitted that constraint and no target configuration
explicitly selected `ARCHS = ppc`.

The PowerPC working tree makes all three target configurations deterministic:

```
ARCHS = ppc;
VALID_ARCHS = ppc;
```

No source implementation is rewritten. The existing big-endian and PPC compiler
settings remain intact, including `OTHER_CFLAGS = "-D_BIG_ENDIAN"` and
`PER_ARCH_CPLUSPLUSFLAGS_ppc = "-mno-string"`.

The reproducible donor-to-working delta is recorded in
`patches/AppleMacRISC4PE-204.0.9-ppc-arch.patch`.

## Snow Leopard dependency and KPI review

The KEXT matches `MacRISC4` machines and contains the MacRISC4 platform expert,
CPU driver, U3 platform service, PCI-slot power domain and USB power domain.

Its external source contracts remain present in the active Snow Leopard
reconstruction:

- `MacRISC4PE : public ApplePlatformExpert`; Snow XNU retains
  `platformAdjustService`, `callPlatformFunction`, `PMRegisterDevice`,
  `hasPMFeature` and `hasPrivPMFeature`;
- `MacRISC4CPU : public IOCPU`; Snow XNU retains the reviewed CPU lifecycle,
  signalling and time-base virtual methods;
- Snow PPC machine routines retain `ml_processor_register`, the
  `ml_processor_info_t` fields used by the driver, `ml_ppc_sleep` and
  `ml_phys_write`;
- Snow IOPCIFamily retains the 8/16/32-bit PCI configuration accessors used by
  U3 and slot power management;
- Snow IOService/root-domain power management retains `PMinit`,
  `joinPMtree`, `registerPowerDriver`, `setPowerState`,
  `maxCapabilityForDomainState`, `initialPowerStateForDomainState`,
  `powerStateForDomainState`, `IOPMrootDomain::construct` and
  `publishFeature`;
- the project declares `com.apple.driver.IOPlatformFunction >= 1.0.0`.
  Its older bundled declaration uses the same
  `platformFunctionMatch`/`getCommandIterator`/`getNextCommand`
  signatures consumed from the active MacRISC2 IOPlatformFunction
  implementation.

The supporting PowerPC platform sources already active in `src/powerpc/`
include IOPlatformFunction/MacRISC2, AppleMPIC, AppleKeyLargo/K2,
AppleMacRiscPCI, AppleVIA, IOI2CFamily and AppleI2C.

## ApplePMU / IOPMU provider boundary

The accepted MacRISC4 source retains an external PMU provider dependency.
`MacRISC4CPU` waits for the published `IOPMU` resource and calls
`sleepNow` and `setSpeedNow`; `AppleU3::prepareForSleep()` also resolves
the `IOPMU` resource. Those interfaces are visible in Apple's published
Leopard source but the source-complete later ApplePMU provider is not present in
the public Leopard/Snow release graph.

This does not revoke MacRISC4 source/API/build-policy acceptance. It means
sleep/speed runtime closure is explicitly contingent on the separate ApplePMU
reconstruction recorded in
`docs/provenance/ApplePMU-snow-client-contract.md`.

## Acceptance boundary

This is source/API/build-policy promotion, not binary or hardware acceptance.
It does not prove KEXT linking, MacRISC4 CPU bring-up, SMP/IPI delivery,
U3/U4 register behaviour, DART/ECC handling, PCI sleep policy, hibernation,
platform-plugin selection or sleep/wake on G5/iMac G5 hardware.

No compilation, KEXT loading, power transition, PCI register access or
hardware validation is performed on PowerPC-Darwin.org.
