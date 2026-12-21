# IOATAFamily-251.0.1 PPC architecture pin

Official 10.6.8 source: `src/releases/10.6.8/IOATAFamily-251.0.1/`, preserved without modification. Before the change, the editable PowerPC project file was byte-for-byte identical to this immutable release file.

The project contained four `ARCHS = "$(NATIVE_ARCH_ACTUAL)"` settings and four `ARCHS = "$(NATIVE_ARCH)"` settings, selecting the host CPU rather than the PowerPC target. All eight architecture settings are pinned to `ppc` in the working source. The exact source diff is `patches/IOATAFamily-251.0.1-ppc-arch.patch`. This project does not define explicit `VALID_ARCHS` settings in its project file; no such claim is made.

This corrects PPC32 target selection only. The later review in `IOATAFamily-251.0.1-downstream-transport-boundary.md` closes the source-facing producer/consumer edge from `IOATADevice` into accepted `IOATAPIProtocolTransport-251.0.1`, while preserving that transport's separately bounded closed IOSCSI provider interface. `tools/native-ioatafamily-251.0.1-downstream-ppc-build.sh` prepares the next chained native build gate. Native compile/link, KEXT loading, ATA/ATAPI/SCSI runtime, storage I/O and hardware behavior remain unverified.
