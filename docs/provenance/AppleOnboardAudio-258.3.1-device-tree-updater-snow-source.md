# AppleOnboardAudio-258.3.1: PowerPC AudioDeviceTreeUpdater target

## Incremental source identity

This reconciliation starts from PowerPC commit `2d8ab6646ee4caf806c619526b06a93f5995bc56`, where the active AppleOnboardAudio tree is `843351543f720c81c61f272783babc472328f53c` after the accepted DBDMA and AudioI2SControl target updates.

The resulting active tree is `c4b14e45eb40dd8bb5637f41fae0c51e21ec0999`. The immutable Leopard donor remains upstream commit `46f2f8a643cc36e1332feece6e39dd42a37302ab`, donor tree `88fd23eb2748bfbdd0899d62fc01358f627c56a7`.

All implementation C/C++/assembly/header blobs remain byte-identical to the donor. This increment changes only `AppleOnboardAudio.xcodeproj/project.pbxproj` by adding four `VALID_ARCHS = ppc` settings to the AudioDeviceTreeUpdater target.

## Accepted target

`AudioDeviceTreeUpdater` is a one-source KEXT. Its source phase contains only `AppleLegacyAudio/AppleDeviceTreeUpdater/AppleDTUpdater.cpp`, and its PBX target has no target dependencies.

The embedded personalities target Power Macintosh and PowerBook device-tree layouts and patch configured `sound` nodes beneath `mac-io/davbus`.

Debug, Debug_KPrintf, Release and Default now explicitly set `VALID_ARCHS = ppc`.

## Snow device-tree API continuity

The updater subclasses `IOService`, calls `super::start`, walks its configured patch dictionaries, locates device-tree nodes, creates missing nodes, attaches them into `gIODTPlane`, and merges properties.

Active Snow XNU retains every consumed interface:

- `IOService::start(IOService *)`;
- `IORegistryEntry::fromPath(...)`;
- `IORegistryEntry::attachToParent(...)`;
- `IORegistryEntry::getPropertyTable()`;
- `IORegistryEntry::setName(...)`;
- `gIODTPlane` from `IODeviceTreeSupport.h`.

No main AppleOnboardAudio provider, codec, DMA engine or transport object is needed by this target.

## Acceptance boundary

This promotion establishes source/build-policy coverage for the updater target only. It does not validate the historical machine-specific property payloads against physical systems, device-tree mutation at boot, audio initialization, or any other AppleOnboardAudio target.

No compilation, linking, KEXT loading, device-tree mutation, audio initialization, sleep/wake exercise or hardware validation is performed on PowerPC-Darwin.org.

Incremental delta: `patches/AppleOnboardAudio-258.3.1-device-tree-updater-ppc.patch`.
Manifest: `patches/AppleOnboardAudio-258.3.1-device-tree-updater-ppc.json`.
Regression: `tests/test_apple_onboard_audio_device_tree_updater_snow_source.py`.

## Subsequent target-level project updates

The AudioDeviceTreeUpdater acceptance tree `c4b14e45eb40dd8bb5637f41fae0c51e21ec0999` is a historical target checkpoint. Later target-specific project metadata may advance the aggregate AppleOnboardAudio tree; the updater guard preserves this acceptance hash in its manifest, verifies the stored incremental patch against the reconstructed DBDMA + AudioI2SControl baseline, and requires the accepted updater PPC settings in the current tree.
