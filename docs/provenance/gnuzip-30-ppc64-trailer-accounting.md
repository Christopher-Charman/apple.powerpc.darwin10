# gnuzip-30 PPC64 trailer accounting

## Source and comparison

- Official Apple 10.6.8 `gnuzip-30`: [annotated tag](https://github.com/apple-oss-distributions/gnuzip/tree/gnuzip-30), commit `bcd5bfd57976499db8a5c86b689f29bd3f6a484c`, tree `1c08934f9b96d98f892b380cb10c4fff8bc691b1`.
- Pristine repository comparison: `src/releases/10.6.8/gnuzip-30/`, the same tree `1c08934f9b96d98f892b380cb10c4fff8bc691b1`; `gzip/zip.c` blob `090fbdfc9feb47be6ee4106df5f410427848acfa`.
- Apple PPC-era [gnuzip-25](https://github.com/apple-oss-distributions/gnuzip/tree/gnuzip-25) (gzip 1.3.10) and [gnuzip-28](https://github.com/apple-oss-distributions/gnuzip/tree/gnuzip-28) (gzip 1.3.12) both use `header_bytes += 2*sizeof(long)` after two `put_long` calls. Apple `gnuzip-30` retains that expression while adding the `PR-7408343` inflate and `PR-7634893` LZW safety fixes. Those fixes remain intact.

## Correction

`gzip/zip.c` writes a CRC32 and an uncompressed-size field with two `put_long` calls. In `gzip.h`, `put_long` emits two `put_short` values and each `put_short` emits two bytes. The gzip trailer is therefore **eight bytes** regardless of the C ABI. On PPC64 Darwin's LP64 ABI, `sizeof(long)` is eight, so the old expression adds sixteen to `header_bytes` and skews the verbose compression ratio computed in `gzip.c`. The file bytes and decompression path are unaffected by this accounting error.

The working source changes only `src/powerpc/gnuzip-30/gzip/zip.c` to add the actual eight trailer bytes. The exact one-line delta is `patches/gnuzip-30-ppc64-trailer-accounting.patch`. The upstream release snapshot, upstream tarball, and Apple patch inputs stay pristine. No PPC32 behavior change is expected because `sizeof(long)` is four there.

## Verification boundary

`tests/test_gnuzip_ppc64_trailer_accounting.py` checks the exact snapshot-to-working delta and patch, and checks the byte-emission source contract. Run it with `python3 -m unittest discover -s tests -p 'test_gnuzip_ppc64_trailer_accounting.py' -v`. This is source-only evidence; no compilation, linkage, execution of gzip, or hardware validation is claimed.
