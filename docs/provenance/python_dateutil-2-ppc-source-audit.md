# python_dateutil-2: reviewed unchanged PowerPC Snow source

Apple's annotated `python_dateutil-2` tag object is
`b9ff00eadf0ef42eb99e750b9c0aa8abf0f223ad`, resolving to commit
`ec2a81d7325ea99bdcfb83f80f8cc92a771d5be2`.

Every Snow Leopard manifest from 10.6 through 10.6.8 uses this same tag. The
pristine and active trees are identical at
`b12b228b04df8e93f9cc49b4b8207b0709552770`.

The packaged python-dateutil 1.2 distribution is pure Python. Its `setup.py`
declares only the `dateutil` and `dateutil.zoneinfo` packages plus zoneinfo
data files; it declares no native extension modules. Static archive inspection
contains no C, Objective-C, C++, or assembly source files.

Apple's wrapper invokes the normal Python `setup.py build/install` path and
includes `CoreOS/ReleaseControl/Common.make`, but no architecture-specific
machine code is produced by this component. There is no component-local
PowerPC or Intel implementation split to restore.

Pinned blobs:

- `Makefile`: `ae10f2b5e48a2d0bb060390b21df6e5b981882a9`
- `python-dateutil-1.2.tar.gz`: `aaf4dea3f8beecad585cc8bb2cc5d0574d91a53f`
- `python_dateutil.plist`: `0235e112f01e81445a1bcc289602019167e71b4b`

Mutation: **none**. This is static package/source review only; no Python
execution, timezone parsing, date arithmetic or runtime validation was
performed.

No compilation is performed on PowerPC-Darwin.org.
