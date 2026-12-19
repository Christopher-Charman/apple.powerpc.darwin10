# Leopard PPC ADB and I2C donor layer

This layer recovers the exact Apple source needed for two PowerPC-era platform buses: ADB input devices and I²C platform/control devices. The sources are retained as immutable donor snapshots under `src/releases/10.5.8/`; they are not silently promoted into the Snow Leopard working tree.

| Project | Apple tag | Commit | Exact tree | Blobs |
| --- | --- | --- | --- | ---: |
| IOI2CFamily | `IOI2CFamily-111.0.2` | `7e0cc3f7e809668d5ec44d360b6e8974348b7537` | `fd6506dace2f0886ec3e83d994fc3e44bba7e3c8` | 18 |
| AppleI2C | `AppleI2C-400.0.3` | `24566fc9341f8ea6e7a7b77e1e3552e567814d2e` | `1ec00cff53444fce1999e382be93bfa66eddf607` | 18 |
| IOADBFamily | `IOADBFamily-6` | `228caa6338975842d71d2bb671c967214c02d83b` | `2a1a5e26636168143bdff3a3def412f004ffea1c` | 15 |
| AppleADBKeyboard | `AppleADBKeyboard-239.1` | `8ded65e596fceeb6f84b6a3295f14990a7850992` | `851143a7adf05b08081bf155eb77beb4ef3e84cd` | 14 |
| AppleADBMouse | `AppleADBMouse-212` | `90ca94adbc14a39170fdd8187c4ce32cd43ac71e` | `1c1bd6d9dcc0161540bd165f2340b98c67075188` | 14 |
| AppleADBButtons | `AppleADBButtons-300` | `e4e2a51c35f26354826c3b3e237517e361c4b61d` | `ddc1d80742f119469e93fb230ef19044e520ed08` | 3 |

All six imported subtrees match the listed Apple Git trees exactly, including file modes and the two non-text project artifacts preserved through Git blob objects.

## Snow Leopard continuity

`IOI2CFamily` has stronger continuity than a Leopard-only donor. The repository's pinned Apple Darwin 10.6.8 superproject contains a gitlink at:

`src/apple-darwin-10.6.8/IOI2CFamily`

whose commit is exactly `7e0cc3f7e809668d5ec44d360b6e8974348b7537`, the same commit represented by `IOI2CFamily-111.0.2`. The full source bytes were previously absent; this recovery materializes the exact source behind that existing Snow Leopard gitlink without changing the gitlink itself.

## Verified dependency edges

The ADB device drivers explicitly consume `IOADBFamily`:

- `AppleADBKeyboard.h` and `AppleADBMouse.h` include `<IOKit/adb/IOADBDevice.h>`;
- `AppleADBButtons.h` also includes `IOADBDevice.h`;
- their project metadata declares `com.apple.iokit.IOADBFamily` dependencies and matches against `IOADBDevice`.

`AppleI2C` provides the PowerPC `PPCI2CInterface`, an I²C user client and KeyLargo/PMU/SMU/Uni-N I²C matches. The recovered `IOI2CFamily` supplies the corresponding family/controller/user-space source layer.

## Promotion state and scope boundary

`IOI2CFamily-111.0.2` is materialized unchanged under `src/powerpc/` because the exact commit is already pinned by the Darwin 10.6.8 superproject.

`AppleI2C-400.0.3` is now also materialized unchanged under `src/powerpc/` after Snow public-source consumers established that its `PPCI2CInterface` class/header/resource contract remains required alongside IOI2CFamily. Snow IOGraphics, AppleHWSensor and IOI2C user code still consume that interface, while IOI2CFamily itself does not implement it. See `docs/provenance/AppleI2C-400.0.3-snow-source.md`.

`IOADBFamily-6` is now active as the donor-complete PPC32 IOADB KEXT. All implementation/header blobs remain donor-identical; the current project restores Apple’s `IOPMUADBController` source/header phases and original `AppleMacIODevice`/`adb` personality while retaining the single accepted `VALID_ARCHS = ppc` delta. The controller dynamically consumes the separately reconstructed ApplePMU `sendMiscCommand`, interrupt-registration and deregistration contract, so consumer-side source/API closure no longer requires the provider to be active. ApplePMU itself remains a non-active provider reconstruction pending native PowerPC qualification and explicit promotion. See `docs/provenance/IOADBFamily-6-core-snow-source.md` and `docs/provenance/IOADBFamily-6-pmu-adb-snow-source.md`.

The separately published historical `AppleCuda-110.0.2` source is also materialized under `src/powerpc/` as the open CUDA-era concrete ADB controller. `IOCudaADBController` subclasses the active IOADB core and AppleCuda matches the already active `AppleVIADevice`; all implementation/header blobs remain Apple-tag-identical and only project build policy selects PPC. See `docs/provenance/AppleCuda-110.0.2-snow-source.md`.

The keyboard/mouse/button projects are now also materialized under `src/powerpc/` after their Snow IOADB, IOHIDSystem, IOService notification/platform-function and device-tree contracts were reviewed. All implementation/header blobs remain donor-identical; project metadata only constrains their KEXT targets to `ppc`. Their cross-device Keyboard service edges are represented in the same active layer. PMU-backed ADB is now separately source/API/build-policy accepted through the restored `IOPMUADBController`; legacy `via-pmu` device-tree names remain hardware-layout evidence only, and the ApplePMU provider itself remains non-active. See `docs/provenance/adb-input-devices-snow-source.md` and `docs/provenance/IOADBFamily-6-pmu-adb-snow-source.md`. The AppleI2C promotion likewise does not claim PMU/SMU provider runtime closure, PPC64 KEXT safety, compilation or hardware operation. No compilation, KEXT loading, input-device mutation, ADB/I²C transactions or hardware validation is performed on PowerPC-Darwin.org.
