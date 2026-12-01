# PowerPC serial drivers: Snow Leopard working-source promotion

## Source identity

Two exact Leopard 10.5.8 PowerPC serial donors are promoted into the active
Snow Leopard working tree:

| Project | Immutable donor tree | Active tree |
| --- | --- | --- |
| `AppleRS232Serial-130.2.7` | `b0d39eefbc7332f0ab42d69f692290f6b1971bbd` | `149f0d2e097f16392c663c9e41146065dd00a83f` |
| `AppleSCCSerial-132.4.2` | `44bcfc7a47cbbdfcf545fa1279ca5bc9a20f795d` | `5d06f87062c1d8020d872981c2a07d4de8f3c9ff` |

All C/C++ and header blobs remain byte-identical to their immutable donors.
Only project build metadata changes.

## PowerPC build-policy corrections

`AppleRS232Serial-130.2.7` uses an older PBX project with one
`AppleRS574Serial` bundle target shared by Development and Deployment build
styles. The active tree adds `VALID_ARCHS = ppc` to that target.

`AppleSCCSerial-132.4.2` has Development, Deployment and Default
`AppleSCCSerial` target configurations. The active tree adds
`VALID_ARCHS = ppc` to each of those three configurations.

The exact deltas are retained as:

- `patches/AppleRS232Serial-130.2.7-ppc-arch.patch`
- `patches/AppleSCCSerial-132.4.2-ppc-arch.patch`

## Active Snow Leopard dependency closure

The active `IOSerialFamily-56` source retains `IOSerialDriverSync` and
`IOSerialKeys`. The serial donors subclass/implement that synchronous serial
surface and install as IOSerialFamily plug-ins.

Snow XNU `xnu-1504.15.3` retains:

- `AppleMacIODevice`, used as the provider by both drivers;
- PowerPC `IODBDMA` descriptors and the DBDMA start/stop/reset/pause/continue
  operations used by the SCC DMA paths;
- IOService matching, platform-function and power-management APIs used by the
  modem, SCC and RS-232 implementations.

The donor source therefore has a represented source-level dependency path
through the active Snow tree without reverting IOSerialFamily or XNU.

## Acceptance boundary

This establishes editable PowerPC working source and removes architecture
ambiguity from the serial KEXT targets. It does not validate serial line
discipline, SCC register timing, modem/audio routing, DBDMA coherency,
interrupt delivery, sleep/wake transitions, or physical serial hardware.

No compilation, linking, KEXT loading, serial I/O, DMA execution, modem control
or hardware validation is performed on PowerPC-Darwin.org.
