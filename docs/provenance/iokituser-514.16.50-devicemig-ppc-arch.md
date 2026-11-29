# IOKitUser-514.16.50: restore PowerPC DeviceMIG generation

Target: Apple's exact `IOKitUser-514.16.50` source in the 10.6.8 inventory, upstream commit `6e5dd8cc074e51190c17b866d68b87e61467b839`, pristine tree `94160a3426312298b83cf11c1715299891e5a70b`. The PowerPC working tree matched that pristine tree before this edit.

## Regression

`DeviceMIG.sh` generates the user stubs consumed by `iokitmig.c`:

- non-LP64 builds include `iokitmig32.c`;
- LP64 builds include `iokitmig64.c`.

Apple's Leopard source (`IOKitUser-388.53.30`, commit `cedec2f5d828435650d35946e522f374036d376f`) generated those interfaces without an explicit architecture flag. Snow Leopard added `mig -arch`, but hard-wired the generated data models through `ARCHS_STANDARD_32_BIT` and `ARCHS_STANDARD_64_BIT`. In the Snow Leopard Xcode generation those standard macros are the Intel 32/64 path even though the IOKitUser project still retains `ppc`, `ppc970`, `ppc7400` and `ppc64` as valid architectures and its DeviceMIG configurations retain G5 tuning.

That means a requested PowerPC build can reach DeviceMIG while the generated interface source is parameterized for the wrong architecture.

## Correction

Preserve Apple's original standard-macro path by default. Before generation, inspect the requested `ARCHS` list:

- if it contains `ppc`, `ppc7400`, `ppc970` or `ppc64`, generate the 32-bit MIG interface with `-arch ppc` and the LP64 interface with `-arch ppc64`;
- otherwise continue using `ARCHS_STANDARD_32_BIT` and `ARCHS_STANDARD_64_BIT` exactly as before.

The script still generates the same four declared outputs and still applies `-D__LP64__` only to the 64-bit interface. No IOKit ABI, MIG definitions, embedded target settings, or pristine Apple source are otherwise changed.

Exact delta: `patches/IOKitUser-514.16.50-devicemig-ppc-arch.patch`; manifest: `patches/IOKitUser-514.16.50-devicemig-ppc-arch.json`.

`tests/test_iokituser_devicemig_ppc_arch.py` checks the exact pristine-to-working delta, shell syntax, preservation of the non-PPC standard-macro defaults and the explicit PPC/PPC64 data-model mapping. This is source-only validation; no compilation, MIG generation, linking, or hardware execution is performed on PowerPC-Darwin.org.
