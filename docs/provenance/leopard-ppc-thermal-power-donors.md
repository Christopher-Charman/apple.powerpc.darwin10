# Leopard PPC thermal, fan, GPIO and dynamic-power donor layer

This layer recovers four exact Mac OS X 10.5.8 PowerPC machine-management sources as immutable donors. They are retained under `src/releases/10.5.8/`; no source is promoted into the active Snow Leopard working tree by this admission.

| Project | Apple tag | Commit | Exact tree | Blobs |
| --- | --- | --- | --- | ---: |
| DynamicPowerStep | `DynamicPowerStep-1.6.0` | `24811419030c3cc6bb092802ecabb43b6e540989` | `19caaba7efe55b28c0c9e0f06a411afb83659206` | 2 |
| AppleThermal | `AppleThermal-101.3.2` | `6b1e76608d130a1a9da3e6f500e1f6f35148195f` | `0b6f780f2600ac0fc1048964bc049b27bb5eeb99` | 4 |
| AppleFan | `AppleFan-110.3.1` | `ea2710edf4c5f53bb98a9f4022982a5d2f9f299e` | `012bd9b905b0540b8f79552166cb8ec69ae37b59` | 13 |
| AppleGPIO | `AppleGPIO-131.0.0` | `fb16319de8da7619f9e3d88a58453684d4328233` | `4dbf8e63de70cde797f8af861491dfc80077ff47` | 14 |

All four repository subtrees have been verified exactly against the listed Apple Git trees, including the non-text project artifact preserved through a Git blob.

## Source-backed dependency edges

`AppleThermal` includes `<IOKit/i2c/PPCI2CInterface.h>`, locates `PPCI2CInterface.i2c-uni-n`, and performs its thermostat transactions through the PPC I²C interface recovered in the ADB/I²C donor layer.

`AppleFan` and its ADM103x/ADT746x support also consume `PPCI2CInterface` and I²C fan-controller registers. Its source explicitly distinguishes AppleFan-owned thermal-control platform functions from alternate I²C fan-controller drivers.

`AppleGPIO` supplies platform-function GPIO services for MacIO and I²C GPIO providers. Its matching metadata includes `IOI2CService` / `I2CGPIODevice`, and its I²C GPIO implementation waits for `PPCI2CInterface.*` resources. This ties the GPIO donor directly to the recovered I²C family rather than treating it as an unrelated peripheral.

`DynamicPowerStep` is a user-space SystemConfiguration power-management bundle whose source returns immediately on non-PowerPC hardware and drives processor-speed policy through IOPM. It therefore belongs to the same PowerPC machine-management closure even though it is not a KEXT.

## Scope boundary

These sources cover legacy PPC thermal/fan/GPIO and dynamic processor-speed behavior. Snow Leopard already contains later power-management and platform-plugin code, so donor admission does not authorize replacing those later components wholesale. Promotion requires per-driver matching, I²C/platform-function and power-management contract review.

No compilation, fan/thermal control, GPIO writes, processor-speed changes or hardware validation is performed on PowerPC-Darwin.org.
