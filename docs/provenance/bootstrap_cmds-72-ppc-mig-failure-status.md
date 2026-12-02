# bootstrap_cmds-72: propagate MIG compiler failure

The active `src/powerpc/bootstrap_cmds-72/migcom.tproj/mig.sh` was byte-identical
to the pristine Apple 10.6.8 file before this correction (blob
`6cadcb4615ecb6b54d569f0eb49d1fe02dc50453`). Apple's release member is
`bootstrap_cmds-72`, tag commit `46504af5bfee6086d69d889c07bd5ca865b29fd1`,
source tree `dc3e678ebd2950cbced29edbb5a0d544a6c42908`. The 10.5.8
PowerPC-compatible `bootstrap_cmds-60.1` (commit
`70e4c527732ee04799e0fa3cbc5c075b535269a2`) and immediate predecessor
`bootstrap_cmds-68` (commit `271c5d3ed3639b35e2e4bd03fa942e6562f972de`)
contain the same failure branch. This is a bounded correction to an inherited
source defect, not an upstream donor copy.

For each `.defs` input, the wrapper pipes preprocessing into `migcom`. If
`migcom` fails, Apple's branch runs cleanup in a pipeline with `exit` on its
right side. Pipeline commands run in child processes, so that `exit` does not
leave the wrapper. The wrapper can then reach its final `exit 0`, falsely
reporting successful PowerPC interface generation. The correction keeps the
same cleanup and exits from a brace group in the wrapper shell using the
pipeline's nonzero status. The preprocessor, successful generation path,
argument handling and output locations are unchanged. A preprocessor failure
whose downstream `migcom` still returns zero is outside this correction.

The exact source delta is
`patches/bootstrap_cmds-72-ppc-mig-failure-status.patch`; the adjacent JSON
pins provenance. `tests/test_bootstrap_cmds_ppc_mig_failure_status.py` checks
the pristine-to-working delta and replays only the failure-control shell
fragment with shell builtins. No compiler, MIG executable, generated source,
linker or build process is run. Runtime behavior on PowerPC remains unverified.
The existing bootstrap source-only CI test imports this companion test; its
workflow file is unchanged because an open PR already edits that file.
