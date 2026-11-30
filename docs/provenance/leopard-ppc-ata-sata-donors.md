# Leopard PPC ATA/SATA boot-storage donor layer

This layer recovers six exact Apple source projects used by PowerPC-era boot and mass-storage controllers. They are retained as immutable Mac OS X 10.5.8 donor snapshots under `src/releases/10.5.8/`; none is promoted into the active Snow Leopard working tree by this admission.

| Project | Apple tag | Commit | Exact tree | Blobs |
| --- | --- | --- | --- | ---: |
| AppleK2SATA | `AppleK2SATA-104.3.2` | `bc2cc26b253a632989d39bd11f7aad08c1395cae` | `4e26e27091a0ebc97ec754a5215bb4a59014b290` | 5 |
| AppleK2SATARoot | `AppleK2SATARoot-105.2.2` | `de21aee7b3ae37e2d9c86ff4c2fcbd53496f682d` | `bd6f18082295edfd7ce13ece9a6c4af9c01409e8` | 4 |
| AppleKauaiATA | `AppleKauaiATA-121.3.4` | `4e72d7a82339a5f45cf91adf478b98f2721b3ec7` | `77de893402fa465d39036a59b8fc79aaa629fb87` | 9 |
| KeyLargoATA | `KeyLargoATA-111.3.1` | `0a95c1c8ef4fb85ad9223c844520f62024bcf42e` | `0ee9fd8cfc0b3542bdb1cf73f65d410098eebbab` | 6 |
| AppleKiwiATA | `AppleKiwiATA-102.3.2` | `55c011d577064d14019c493b0571195fe196aa53` | `5c121d7eba9493f155e736d2659240c7e8c05899` | 6 |
| AppleKiwiRoot | `AppleKiwiRoot-105.3.1` | `f7fb7c98552b21abd7bb25ab5fff23d6e823897d` | `6ded1c6d0b6e892973642fed5eface7e8fd20679` | 4 |

All six repository subtrees have been verified exactly against the listed upstream Apple Git trees.

## Source-backed controller relationships

`AppleK2SATA` subclasses `IOPCIATA`, consumes `IOATAFamily` and `IOPCIFamily`, and its project metadata marks the KEXT `Local-Root`. `AppleK2SATARoot` provides the companion PCI root/nub and interrupt-controller layer for K2 SATA devices.

`AppleKiwiATA` likewise subclasses `IOPCIATA` and explicitly includes `AppleKiwiRoot.h`; the root project publishes the PCI-facing device/nub and interrupt-controller classes used by the controller.

`AppleKauaiATA` and `KeyLargoATA` subclass the retained `MacIOATA`/IOATA interfaces and declare IOATA/PCI dependencies. Their matching strings cover PowerPC-era Kauai/K2 and KeyLargo ATA hardware.

These edges make the set a bounded boot-storage donor layer rather than a general collection of Leopard disk drivers.

## Scope boundary

The Snow Leopard working tree already contains later IOATA/IOStorage families. Donor admission does not establish ABI/KPI compatibility between these Leopard KEXT sources and Darwin 10.8-era XNU/IOKit. Each controller must undergo source-delta, KEXT dependency and matching review before promotion to `src/powerpc/`.

No compilation, disk I/O, filesystem mutation, KEXT loading or hardware boot validation is performed on PowerPC-Darwin.org.
