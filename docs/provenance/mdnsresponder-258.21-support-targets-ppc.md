# mDNSResponder-258.21: restore PPC support-target architectures

Target: Apple's exact `mDNSResponder-258.21` source in the 10.6.8 inventory, upstream commit `ab368627edf73eb12d0145ddea3c6fd3b0b9ad43`, pristine tree `550d1c8e18e853a1e2ab750f020de64518631748`. The tracked PowerPC working tree matched that pristine tree before this edit.

The remaining plain `ARCHS_STANDARD_32_64_BIT` selectors in this project are not on the mDNSResponder daemon itself. They are the Development configurations for:

- `ddnswriteconfig` (`D284BEE60ADD80A70027CCDF`)
- the Bonjour `PreferencePane` (`D284BF090ADD80B00027CCDF`)

The Leopard lineage, `mDNSResponder-176.3` at commit `5152298c44e32b54e45bfef9d0faada0ac06d538`, contains the same target/configuration identities without an explicit architecture narrowing. Snow Leopard 10.6.8 adds the Intel-oriented standard 32/64 selector to both.

Correction: select `ARCHS = ppc` for those two support targets in the PowerPC working tree. The responder daemon and its architecture-aware shell phases are left unchanged; this patch does not claim to fix DHCP, DNS transport, service discovery or runtime networking behavior.

Exact delta: `patches/mDNSResponder-258.21-support-targets-ppc.patch`; manifest: `patches/mDNSResponder-258.21-support-targets-ppc.json`.

`tests/test_mdns_support_targets_ppc.py` verifies the working tree differs from the pristine source only by these two selector changes, pins both Apple source generations, and checks the named support targets select PPC. Source-only validation; no compilation or network testing is performed on PowerPC-Darwin.org.
