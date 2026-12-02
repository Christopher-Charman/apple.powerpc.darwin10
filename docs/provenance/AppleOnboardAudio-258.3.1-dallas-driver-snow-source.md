# AppleOnboardAudio-258.3.1: PowerPC AppleDallasDriver target

## Incremental source identity

This reconciliation starts from PowerPC commit `9f2c75f3e9096275d17f11e0e27c7753217bc0f4`, where the active AppleOnboardAudio tree is `c4b14e45eb40dd8bb5637f41fae0c51e21ec0999` after the accepted DBDMA, AudioI2SControl and AudioDeviceTreeUpdater target updates.

The resulting active tree is `a27aac0066897b6c97a3df271f6f53e705b3579d`. The immutable Leopard donor remains upstream commit `46f2f8a643cc36e1332feece6e39dd42a37302ab`, donor tree `88fd23eb2748bfbdd0899d62fc01358f627c56a7`.

All implementation C/C++/assembly/header blobs remain byte-identical to the donor. This increment changes only the Xcode project by adding four `VALID_ARCHS = ppc` settings to AppleDallasDriver.

## Accepted target

`AppleDallasDriver` is a one-source KEXT with no PBX target dependencies. Its source phase contains only `AppleLegacyAudio/AppleDallasDriver/AppleDallasDriver.cpp`.

Its personalities match `AppleMacIODevice` providers named `extint-gpio3` or `extint-gpio16`, which are PowerMac GPIO nodes. Debug, Debug_KPrintf, Release and Default now explicitly select PPC.

## Snow source/API continuity

The donor walks the IODeviceTree plane to find its `.DallasDriver` GPIO node, reads the `AAPL,address` property, describes that physical byte with `IODeviceMemory::withRange`, maps it into the kernel, and bit-bangs the attached Dallas 1-Wire speaker ROM.

Active Snow XNU retains the consumed source interfaces:

- `IORegistryEntry::getChildIterator` and `getProperty`;
- `IODeviceMemory::withRange` and `IOMemoryDescriptor::map`;
- `IODelay` and `IOSleep`;
- `clock_get_uptime`;
- `OSSynchronizeIO` / the PowerPC `eieio` compatibility path;
- `AppleMacIODevice` as an IOService provider class.

## PPC32 boundary

The donor obtains `AAPL,address` through a `UInt32 *` and passes that physical address to `IODeviceMemory::withRange`. Snow XNU defines `IOPhysicalAddress` as 32-bit outside the LP64 kernel path and 64-bit for the LP64 kernel path. This target is therefore accepted for `ppc` only; PPC64 would require an explicit address-property and mapping audit rather than inheriting this result.

The implementation also depends on microsecond-scale Dallas protocol timing and direct GPIO state transitions. Source presence does not prove those timing assumptions on physical Snow Leopard PowerPC hardware.

## Acceptance boundary

This establishes source/build-policy coverage for AppleDallasDriver only. It does not validate GPIO electrical behaviour, Dallas 1-Wire reset/read/write timing, EEPROM contents, speaker identification, provider attachment, sleep/wake or any other AppleOnboardAudio target.

No compilation, linking, KEXT loading, GPIO register access, Dallas 1-Wire transaction, EEPROM read, timing validation, speaker-ID validation or hardware validation is performed on PowerPC-Darwin.org.

Incremental delta: `patches/AppleOnboardAudio-258.3.1-dallas-driver-ppc32.patch`.
Manifest: `patches/AppleOnboardAudio-258.3.1-dallas-driver-ppc32.json`.

## Subsequent target-level project updates

The AppleDallasDriver acceptance tree `a27aac0066897b6c97a3df271f6f53e705b3579d` is a historical PPC32 target checkpoint. Later target-specific project metadata may advance the aggregate AppleOnboardAudio tree; the Dallas guard preserves this acceptance hash in its manifest, verifies the stored incremental patch against the reconstructed prior accepted targets, and requires the Dallas PPC settings and donor-identical implementation in the current tree.
