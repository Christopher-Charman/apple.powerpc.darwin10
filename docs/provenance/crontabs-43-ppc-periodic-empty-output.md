# crontabs-43: restore periodic empty-output reporting

Target: Apple's exact `crontabs-43` source in the 10.6.8 release inventory, tag commit `c75a21b541f047e6b82bb7c4d4afe06c4cd573e2`, source tree `a1a0f7dba71eb908343e729d74b9734efa26e74d`. The tracked PowerPC working component matched the pristine 10.6.8 snapshot before this correction. The snapshot remains unchanged.

Apple's PPC-era predecessor `crontabs-34` (commit `80b71c1013777450c0cf88220b03d042e3dd2809`) always prints an empty-run summary. In `crontabs-43`, Apple introduced the `*_show_empty_output` option and set the shell variable `empty_output` to `YES` or `NO`, but its reporting branch compares that variable with `TRUE`. Neither setting can satisfy the comparison. The regression affects the PowerPC working source's scheduled `periodic` output; the logic error itself is architecture-neutral. The date header and mail behavior are outside this correction.

Change only the comparison to `"$empty_output" = YES`. `YES` now prints the empty-run summary and `NO` suppresses it, matching the documented option. The exact release-to-working delta is `patches/crontabs-43-ppc-periodic-empty-output.patch`; its pinned source record is `patches/crontabs-43-ppc-periodic-empty-output.json`.

`tests/test_crontabs_43_ppc_periodic_empty_output.py` checks the exact delta and runs the source shell script against a temporary empty-output daily job with both option values. The test invokes no compiler, linker, build tool, or target binary. PowerPC runtime behavior remains unverified.
