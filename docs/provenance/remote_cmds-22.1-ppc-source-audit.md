# remote_cmds-22.1: reviewed unchanged PowerPC Snow source

Apple's annotated `remote_cmds-22.1` tag object is
`ce518dcb361ec3c0dab3972d8730c97aeea7563f`, resolving to commit
`eb51189ba4bad7cdd9cb7f81bc0479dee97d7c27`.

Snow Leopard uses `remote_cmds-22` through 10.6.4 and updates to
`remote_cmds-22.1` in 10.6.5, retaining it through 10.6.8. The pristine
and active final trees are identical at
`10972a0969487777d7e7cd2e1a5019b605e533f1`.

## Architecture and protocol boundary

The top wrapper selects the desktop or embedded subproject set with
`TARGET_OS_EMBEDDED` and includes
`CoreOS/ReleaseControl/BSDCommon.make`. It contains no local `ARCHS`,
`VALID_ARCHS`, Intel-only, or PowerPC-only source selection.

The network-facing programs explicitly convert protocol fields using
`htonl`, `ntohl`, `htons`, and `ntohs`. The timed implementation has
paired `bytenetorder` / `bytehostorder` routines for sequence and time
fields; rwhod converts received header fields back to host order before file
output; talk/talkd, TFTP, rlogin/rsh and YP/RPC paths likewise convert network
integers explicitly. Big-endian PowerPC therefore does not rely on Intel host
byte order.

## 22 to 22.1 delta

The final Snow update is one upstream commit and changes only
`rshd.tproj/Makefile`, `rshd.tproj/rshd.c`, and a new
`rshd.tproj/rshd.pam`. It enables desktop PAM/session integration, links
`-lpam` outside embedded targets, and adjusts the embedded launchd socket.
The delta is target-environment-specific, not CPU-specific, and introduces no
architecture narrowing.

Pinned blobs:

- `Makefile`: `375b231c7c5933b7d21bbda1e6ba8f160f142346`
- `timed.tproj/timed.tproj/byteorder.c`: `24866b67faad805af1e8d0ae6f841a4f72867b69`
- `rwhod.tproj/rwhod.c`: `ec668cec032011847b5d3682fdf0e7fba1362680`
- `talkd.tproj/process.c`: `791aa0ce47e2a80b83158bcc8b4761c69f12f108`
- `tftp.tproj/tftp.c`: `6362573825a28e35a52db2deb32558ccc2ab34db`

Mutation: **none**. Static source/build-policy/network-order review only; no
compilation, daemon startup, login/RPC activity or network runtime validation
was performed.

No compilation is performed on PowerPC-Darwin.org.
