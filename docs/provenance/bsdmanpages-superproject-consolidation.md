# bsdmanpages superproject consolidation into Snow source owners

## Historical source identity

The archived Darwin 10.6.8 superproject retains a `bsdmanpages` gitlink at
`c62819a460dcc7906465c4c213a7fc0211148960`. The corresponding Apple OSS
tree contains 77 blobs: Project Builder metadata plus a compact collection of
BSD manual pages.

`bsdmanpages` is not selected as an independent project by the tracked
10.5.8, 10.6, or 10.6.8 release manifests. Its retained superproject link is
therefore historical source lineage rather than evidence that a separate
Snow Leopard binary/source component is missing.

## Snow ownership

The old collection has been redistributed into the current projects that own
the documented interfaces and commands. Representative exact Snow working
sources include:

- `xnu-1504.15.3/bsd/man/man3/queue.3`, including the CIRCLEQ/LIST/TAILQ
  link set, and `bsd/man/man8/sticky.8`;
- `Libc-594.9.5/man/assert.3` and `man/environ.7`, while
  `util/Makefile.inc` installs `forkpty.3` and `login_tty.3` as links
  from `openpty.3`;
- `Libinfo-330.10/rpc.subproj/bindresvport.3`;
- `remote_cmds-22.1/rpcinfo.tproj/rpcinfo.8`;
- `system_cmds-498.2/accton.tproj/accton.8`;
- `bootp-198.2/bootpd.tproj/bootptab.5`.

This is a multi-owner consolidation, so the source graph records all six
current owner projects rather than pretending that one release successor
replaced the old documentation bundle.

## Resolution

The `bsdmanpages` superproject link is classified as **consolidated into
current Snow source owners**. No duplicate `src/powerpc/bsdmanpages*` tree
is created. If a later image build proves that a specific manual page from
the historical bundle has no current producer, that page can be reconciled
as a bounded packaging gap without reviving the whole obsolete project.

This remains reconstruction of the official Snow Leopard base system, not an
A5/Beta image or modern-MacPorts overlay.

## Validation boundary

This closes source/package ownership only. It does not claim that manpage
installation, formatting, aliases, or the owning binaries have been built or
tested. Native build and installation validation remain deferred to the
PowerPC homelab stage.
