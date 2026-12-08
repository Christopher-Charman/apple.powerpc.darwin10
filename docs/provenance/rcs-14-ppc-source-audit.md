# rcs-14: reviewed unchanged PowerPC Snow source

Apple's annotated `rcs-14` tag object is
`f3ce25edededeafa074c2f2eca54a535d75f025c`, resolving to commit
`ad6dd3cb367c3702eadd94100614ce5299731362`.

Every Snow Leopard manifest from 10.6 through 10.6.8 uses `rcs-14`.
The pristine and active trees are identical at
`6a4e0fba40bee330e5609fc9f6466b859d472291`.

The Apple wrapper uses `CoreOS/ReleaseControl/GNUSource.make` with no
component-local `ARCHS` or `VALID_ARCHS` narrowing. RCS's configuration
script probes native C/POSIX types including `off_t`, `size_t`,
`ssize_t`, `time_t`, `pid_t`, and `uid_t`; file positioning and
buffer sizing in the source use those configured/native types.

Static source inspection finds no Intel/PowerPC implementation selector in
the RCS source tree. RCS revision files are textual rather than a
host-endian binary interchange format, so no component-specific byte-order
adaptation is required.

Pinned blobs:

- `Makefile`: `bd994bfc36121d8fee7c65792c9fb388ac19cd0c`
- `rcs/src/conf.sh`: `238bf96e45aa32717356f4756fdbf99ef30e07ae`
- `rcs/src/rcsbase.h`: `cfef99d7b7099481d052b099b957c8717bbf9582`

Mutation: **none**. Static source/build-policy/type-width review only; no
compilation, repository mutation, diff/merge command execution or runtime
validation was performed.

No compilation is performed on PowerPC-Darwin.org.
