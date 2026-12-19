# Apple ADB input devices: Snow Leopard PowerPC32 working source

## Source identity

This increment promotes three exact Mac OS X 10.5.8 ADB input-device donors into the editable PowerPC working tree:

- `AppleADBKeyboard-239.1`: upstream commit `8ded65e596fceeb6f84b6a3295f14990a7850992`, immutable donor tree `851143a7adf05b08081bf155eb77beb4ef3e84cd`, active acceptance tree `c22c0d91293563cef2615e4b338a7d95583aadd5`;
- `AppleADBMouse-212`: upstream commit `90ca94adbc14a39170fdd8187c4ce32cd43ac71e`, immutable donor tree `1c1bd6d9dcc0161540bd165f2340b98c67075188`, active acceptance tree `fc8eca7073514860946aa63d49524ed46437c90a`;
- `AppleADBButtons-300`: upstream commit `e4e2a51c35f26354826c3b3e237517e361c4b61d`, immutable donor tree `ddc1d80742f119469e93fb230ef19044e520ed08`, active acceptance tree `c979fa81a8d43ee407daed5ebc2a63c213814efe`.

All C/C++/header/resource/build-helper blobs remain donor-identical. The only changed blob in each active tree is its Xcode/Project Builder project file.

## Build-policy delta

`AppleADBKeyboard` and `AppleADBMouse` are legacy PBX bundle targets; each receives one target-level `VALID_ARCHS = ppc` setting. `AppleADBButtons` receives `VALID_ARCHS = ppc` in its Development, Deployment and Default KEXT configurations.

No source path, personality, bundle dependency, class name or implementation code is changed.

## Active IOADB contract

All three KEXT personalities match `IOProviderClass = IOADBDevice`. Active `IOADBFamily-6` retains every device API the donors consume:

- `seizeForClient()` / `releaseFromClient()`;
- `readRegister()` / `writeRegister()`;
- `handlerID()` / `defaultHandlerID()`;
- `setHandlerID()`.

Active `IOADBFamily-6` is now tree `894750c7a79597a68534e56a230e12b2e96a9443`: the donor-complete IOADB KEXT with its PMU-backed controller restored and the single PPC32 build-policy delta retained. The separately restored `AppleCuda-110.0.2` tree `8ddd28d2474a1ac432fe35d31b4e6f4e253d1cb2` continues to supply the independent open CUDA-era concrete ADB controller.

## Snow IOHID continuity

Active `IOHIDFamily-315.7.16` tree `9f2b15763d797912ababfac1a60bbce2a177dc9b` contains the Snow `IOHIDSystem` KEXT and the legacy interfaces used by these drivers.

`AppleADBKeyboard` and `AppleADBButtons` subclass `IOHIKeyboard`; Snow retains their start/stop/open/free, keyboard event, feedback, key-lock, device-flag and parameter-property contracts. `AppleADBMouse` and its Type1/Type2/Type4 subclasses use `IOHIPointing`; Snow retains start/probe, relative-pointer dispatch, button count, resolution and parameter-property contracts.

The device bundles continue to declare `com.apple.iokit.IOADBFamily` and `com.apple.iokit.IOHIDSystem`, matching the active working-source families.

## Cross-device service edges

The trackpad path in `AppleADBMouseType4` waits for the `AppleADBKeyboard` service and calls its `get_last_keydown` platform function. `AppleADBButtons` registers publish/termination notifications for `AppleADBKeyboard` and uses the keyboard service for device type and device flags. Snow `IOService` retains `serviceMatching`, `waitForService`, notifications and `callPlatformFunction`.

Grouping the three devices therefore closes their mutual source/service dependency rather than promoting them independently with a dangling keyboard edge.

## PowerPC/device-tree boundary

The keyboard retains PowerBook-era device-tree lookups containing `via-pmu` and comments describing PMU transport. The compiled driver does not service-match `ApplePMU`, register for PMU interrupts or invoke PMU misc-command APIs; F-key/LED device traffic is issued through the accepted `IOADBDevice` register interface.

Those device-tree paths are hardware-layout/runtime behavior, not evidence that the input-device KEXTs directly depend on ApplePMU. Historical ApplePMU implementation source from Darwin 1.0/xnu-1.1 remains pinned as donor evidence, with later OpenDarwin/XPostFacto OpenPMU retained as interface-reconstruction evidence; neither is promoted as the active Snow Leopard provider. The PMU-backed `IOPMUADBController` is now separately accepted in active IOADBFamily because its dynamic consumer contract is source-closed; actual ApplePMU attachment, ADB interrupts and bus traffic remain provider/native/runtime gates.

The donors also contain native multi-byte ADB field reads that were authored for big-endian PowerPC. Constraining the KEXTs to `ppc` preserves that source assumption instead of pretending the same source is architecture-neutral.

## Acceptance boundary

This is source/API/build-policy acceptance for the three PPC32 ADB input-device KEXTs. No compilation, linking, KEXT loading, ADB transaction, HID event injection, LED or F-key register write, trackpad input, eject/button activity, sleep/wake exercise or hardware validation is performed on PowerPC-Darwin.org.

Exact project deltas:

- `patches/AppleADBKeyboard-239.1-ppc-arch.patch`;
- `patches/AppleADBMouse-212-ppc-arch.patch`;
- `patches/AppleADBButtons-300-ppc-arch.patch`.

Manifest: `patches/adb-input-devices-ppc.json`.
Regression: `tests/test_adb_input_devices_snow_source.py`.
