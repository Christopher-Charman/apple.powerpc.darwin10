# srm-6: reviewed unchanged PowerPC Snow source

Acceptance base: canonical `PowerPC` commit `b9bf4da24b4672b1f98295f70bdb0f249377e717`, immediately after merged PR #368.

Apple's active and pristine 10.6.8 `srm-6` trees are byte-identical at
`4a525f3beaf4a4d74cb857e9276ddaf79d48608b`. The same `srm-6` release tag is used by every checked manifest from Mac OS X 10.5.1 through 10.5.8 and every Snow Leopard manifest from 10.6 through 10.6.8, so the exact source already spans Apple's PowerPC Leopard lineage and Snow.

## XBS/GNU architecture propagation

The top-level `Makefile` (blob `cbcc074d8fcef63222a186917c75e4787fc96008`) uses
`CoreOS/ReleaseControl/GNUSource.make`.

The selected CoreOSMakefiles-63 policy is architecture-aware:

- `GNUSource.make` (blob `21540890c202273d7dd9d80440414bd7b39ea54a`) includes `Common.make` and passes the shared build environment into configure/make.
- `Common.make` (blob `0c5fda20e757bd6ca92d9d7487a0356bd59dbcd8`) derives `CC_Archs = $(RC_ARCHS:%=-arch %)`.
- `Standard/Implicit.make` (blob `c89ad0514415ad0cdb6526633613d492ba72109d`) folds `CC_Archs` into `CC_Flags` and then `CFLAGS`.

The srm wrapper does not replace that architecture set with an Intel-only target list.

## Source architecture review

The implementation source under `srm/src` and portability helpers under `srm/lib` contain no `__i386__`, `__x86_64__`, `__ppc__`, `__ppc64__`, byte-order selector, or architecture-specific assembly branch.

Apple's `srm-6` plist records one change as “crash (divide by 0) when using srm -v on an empty file (Intel only)”. The resulting implementation is not Intel-specific: `update_progress()` in `srm/src/sunlink.c` returns immediately when `bytes_total` is zero before either percentage division. That guard is outside any CPU conditional and is therefore valid for the PowerPC path as well. Other Apple-specific source paths are guarded only by `__APPLE__` and use Darwin APIs such as `F_NOCACHE` and the resource-fork path, not CPU-family selection.

## Acceptance

Mutation: **none**. The exact Snow/late-Leopard source is accepted unchanged as the PowerPC working source.

This is static source/build-policy review only. It does not claim compilation, installation, secure-erasure behavior, filesystem semantics, media guarantees or PowerPC runtime validation.

No compilation is performed on powerpc-darwin.org.
