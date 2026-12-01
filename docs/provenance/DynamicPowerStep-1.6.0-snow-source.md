# DynamicPowerStep-1.6.0: promote the PowerPC configd power-policy bundle

## Source identity and working-tree delta

The immutable donor remains Apple tag `DynamicPowerStep-1.6.0`, upstream
commit `24811419030c3cc6bb092802ecabb43b6e540989`, tree
`19caaba7efe55b28c0c9e0f06a411afb83659206` with two blobs.

The active working source is
`src/powerpc/DynamicPowerStep-1.6.0/`, tree
`eac21b919113fa6b62096b3cb02e486be70a6929`.

`DynamicPowerStep.c` is byte-identical to the donor. Only the legacy
Project Builder metadata changes.

## PowerPC build-policy correction

DynamicPowerStep is intrinsically PowerPC-specific: its load entry returns
immediately when `__ppc__` is not defined. The old one-target PBX project,
however, leaves the selected architecture implicit.

The working project adds:

- project-level `ARCHS = ppc`;
- bundle-target `VALID_ARCHS = ppc`.

The exact donor-to-working delta is retained in
`patches/DynamicPowerStep-1.6.0-ppc-arch.patch`.

## Snow Leopard SystemConfiguration contract

Snow Leopard's `configd-293.8` source retains all three private headers used
by the plugin:

- `SystemConfiguration/SCDPlugin.h`;
- `SystemConfiguration/SCPrivate.h`;
- `SystemConfiguration/SCValidation.h`.

`SCDPlugin.h` retains the configd bundle load function type taking a
`CFBundleRef` and `Boolean bundleVerbose`, matching
`DynamicPowerStep::load`.

`SCValidation.h` retains the inline CF-type validators used by the source,
including `isA_CFDictionary` and `isA_CFNumber`. The 10.6.8
`SCDynamicStore` API retains create/copy-value/notification/run-loop-source
operations used by the plugin.

## Snow Leopard IOKit power contract

The 10.6.8 IOKitUser power-management headers retain:

- `IOPMFindPowerManagement`;
- `IOPMSetAggressiveness`;
- `IOPMFeatureIsAvailable`;
- `kIOPMDynamicStoreSettingsKey`;
- `kIOPMReduceSpeedKey`;
- `kIOPMDynamicPowerStepKey`.

Snow XNU's `IOPM.h` retains the legacy aggressiveness selector
`kPMSetProcessorSpeed` on PPC.

The 10.6.8 IOKitLib header also retains the registry/notification operations
used by DynamicPowerStep, including `IORegistryEntryFromPath`,
`IONotificationPortCreate`, `IONotificationPortGetRunLoopSource`,
`IOServiceAddInterestNotification`, `IOObjectRelease`,
`IONotificationPortDestroy` and `IOMasterPort`.

## Acceptance boundary

This promotion establishes editable PPC working source and 10.6.8 source/API
continuity for the historical configd bundle. It does not prove that the bundle
is still enabled by Snow Leopard's runtime configuration, that the kernel
advertises the legacy Dynamic Power Step feature on a particular machine, or
that its load thresholds and `kPMSetProcessorSpeed` policy remain desirable
for every supported PowerPC CPU.

No compilation, configd plugin loading, processor-speed transition or
power-management mutation is performed on PowerPC-Darwin.org.
