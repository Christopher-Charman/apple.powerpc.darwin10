# standalone USBTracer source dependency boundary

## Objective

Close the source-facing dependency boundary for the separately tracked Snow Leopard
`USBProberV2/USBTracer` tool after its PowerPC architecture restoration, without
executing the tracer or treating kernel tracing as a source-only validation target.

## Direct project dependencies

The standalone `USBTracer.xcodeproj` links exactly:

- `/System/Library/Frameworks/IOKit.framework`;
- `/usr/lib/libutil.dylib`.

The IOKit user framework is represented by canonical Snow
`IOKitUser-514.16.50`. The utility library is represented by canonical
`libutil-21`.

The source calls `reexec_to_match_kernel()`; `libutil-21/libutil.h` declares it
and `libutil-21/libutil.exports` exports `_reexec_to_match_kernel`. This closes
the previously open architecture-reexec helper dependency at source level.

## USB and kernel-trace interfaces

`USBTracer.h` consumes:

- `IOKit/pwr_mgt/IOPM.h`;
- `IOKit/usb/USB.h`;
- `IOKit/usb/USBTracepoints.h`;
- `sys/kdebug.h`;
- component-local `IOUSBFamilyInfoPlist.pch`.

Those interfaces are represented in the canonical tree:

- `xnu-1504.15.3/iokit/IOKit/pwr_mgt/IOPM.h`;
- `IOUSBFamily-424.4.1/IOUSBFamily/Headers/USB.h`;
- `IOUSBFamily-424.4.1/IOUSBFamily/Headers/USBTracepoints.h`;
- `xnu-1504.15.3/bsd/sys/kdebug.h`;
- `IOUSBFamily-424.4.1/IOUSBFamilyInfoPlist.pch`.

The standalone project deliberately searches
`/System/Library/Frameworks/System.framework/PrivateHeaders` and defines
`PRIVATE` / `__APPLE_PRIVATE`. That is an installed Snow SDK/runtime header
surface backed by the represented xnu/IOKit/IOUSB sources above; this record does
not claim that every SDK packaging step is source-produced by USBTracer itself.

## Runtime boundary

USBTracer is not a passive inspection utility. Its source can:

- call `reexec_to_match_kernel()`;
- allocate, configure, enable, remove and read the kernel kdebug trace buffer;
- set `debug.USB` sysctl state and USB trace/debug flags;
- run continuously while collecting live USB tracepoints.

Those are runtime effects and are explicitly outside source reconciliation.
They must not be invoked merely to validate the PowerPC source graph.

## Native qualification gate

`tools/native-usbtracer-424.4.1-ppc-build.sh` is the bounded next gate. On a
Darwin 10 PowerPC host it builds the standalone `usbtracer` Release target as a
thin PPC executable and records `file`, `lipo`, and checksum evidence.

The gate **does not execute the produced binary**. It records that tracer
execution, kdebug/sysctl mutation, USB debug-flag changes, live trace
collection, USB transactions and hardware validation were not performed.

The gate is included in the aggregate native PowerPC qualification suite.

## Result

The standalone USBTracer source dependency graph is closed against represented
Snow IOUSBFamily, IOKitUser, xnu and libutil sources. No additional USBTracer
implementation mutation is justified by this review.

Native compile/link remains the next build gate; trace-buffer semantics, kernel
trace ABI behavior, USB debug sysctls, live USB tracing and hardware behavior
remain later runtime/system validation gates.
