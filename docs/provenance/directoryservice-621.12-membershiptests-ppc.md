# DirectoryService-621.12: restore PPC membershipTests architectures

The shipping DirectoryService daemon and framework PowerPC configurations are already restored separately. The remaining plain Intel-standard selectors in the project were confined to the generic `membershipTests` command-line validation target.

This incremental patch starts from working project blob `60fe7060c7618bb5439e27adeb4eb5e133033ea8` and changes only the Development, Deployment and Default `membershipTests` configurations from `ARCHS_STANDARD_32_64_BIT` to `ARCHS = ppc`. Framework and daemon configuration changes from earlier restorations are preserved.

The pristine 10.6.8 source tree remains `f29ae461575b52e3061d6178d9ee34e15cb14acd`, upstream commit `efdac78d65018f461adea259d24fd132c4a5109d`.

This is validation-support source only. No compilation or DirectoryService runtime testing is performed on PowerPC-Darwin.org.
