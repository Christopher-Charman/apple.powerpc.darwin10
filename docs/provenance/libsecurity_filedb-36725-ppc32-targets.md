# libsecurity_filedb-36725: explicit PowerPC32 native targets

Apple `libsecurity_filedb-36725` is commit `bcfa3c3c608481360266f0fb8158adcb7e7e1bf4`; predecessor `32868` is `aed7e9bd2b0b1cb72ddd87569c49f3d1d1f587e2`. Pristine Snow tree: `d9b4cdc3057802e57ba542ccf45818e4dbc2a7d0`; project blob: `b4b6b198bc6a5bc9f5321e091cc2eb12ec1f7c7e`.

The framework and source-bearing static library each inherit architecture in Development, Deployment and Default. All six native configs now set `ARCHS = ppc` and `VALID_ARCHS = ppc`; PBXProject configs and every implementation/header/resource blob remain unchanged.

The one-commit `32868 → 36725` source delta was reviewed rather than assumed portable. In `lib/AtomicFile.cpp`, scalar 32-bit writes use `htonl(inData)`; array writes use native words only when `HOST_LONG_IS_NETWORK_LONG` is defined and otherwise convert each word with `htonl(inData[i])`. This preserves network-byte-order serialization on big-endian PPC32. The active source keeps those semantics unchanged.

Resulting active tree: `fc42dcba82a5fde96e9d818e1cc5c931119da08f`, based on `PowerPC` `50d1a9c36fce94b25ef86c5ad375b58ec3554a63`.

No compilation, linking, FileDB operation, framework/static-library loading or runtime validation is performed.
