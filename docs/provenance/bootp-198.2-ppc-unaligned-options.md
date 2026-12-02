# bootp-198.2: aligned DHCP option formatting for PowerPC

## Source and comparison

- Active file: `src/powerpc/bootp-198.2/bootplib/dhcp_options.c`.
- Pristine 10.6.8 member: `src/releases/10.6.8/bootp-198.2/bootplib/dhcp_options.c`, byte-identical to Apple OSS [`bootp-198.2`](https://github.com/apple-oss-distributions/bootp/blob/bootp-198.2/bootplib/dhcp_options.c), Git blob `87b80efeb0a89ed156f0358ee53b45c847da466b`, tag commit `e7e7bef9ddcf494e501d1ddbd2789a6791938206`.
- PPC-era comparison: the repository's official 10.5.8 release manifest pins [`bootp-170.1`](https://github.com/apple-oss-distributions/bootp/blob/bootp-170.1/bootplib/dhcp_options.c), tag commit `ba687b146280c0bb7987059ad609b17ca8795c4b`. Its formatter has the same 16 and 32 bit pointer casts; it does not provide a corrected donor implementation.

## Correction

`dhcpol_parse_buffer` stores pointers to variable-length wire options. `dhcptag_fprint` passes `opt + OPTION_OFFSET` to `dhcptype_fprint_simple`. Since preceding option lengths vary by one byte, numeric data can begin at an odd address. The original `uint16_t *` and `uint32_t *` casts require alignment that this packet layout does not guarantee on PowerPC. The working source copies numeric bytes into aligned local scalars before `ntohs`/`ntohl` and checks the declared option length before copying. The printed wire value and supported option types are unchanged.

The exact working-source delta is `patches/bootp-198.2-ppc-unaligned-options.patch`. The pristine release tree remains untouched. `BootpUnalignedOptionsTests` in `tests/test_ppc_source_guards.py` pins the Apple blob, asserts the exact patch and checks the byte-safe numeric read path. The existing `source-graph` workflow runs that source-only test file. No compilation, linking, build or hardware test was performed; runtime behavior remains unverified.
