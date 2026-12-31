# Changelog

## 0.6.0

- Support the pinned Mentra Live media 1.0.0 manifest and synthetic JPEG, LC3 and stream status traces on macOS and Linux.
- Check the three reference fixtures with `test-file`. Reject rebindings and preserve the prohibition on draft overrides.

## 0.5.1 preview

- Reserve the built-in media driver ID in the manifest schema, draft tooling and validator.
- Guide agents through in-chat review, offline diagnosis and synthetic tests before a new live request.

## 0.5.0 preview

- Added serial and network drafts, line and bridge fixtures, fixed binary frames and bounded line streams.
- Added `encode ID ACTION [INPUT]` to preview the exact outgoing bytes offline.
- Aligned the editor schema and validator with the runtime and registry. See the [framed probe fixtures](examples/protocol).

## 0.4.0 preview

The Blood test suite added coverage for the initial three examples and generated sensor output. Build directly with the Blood CLI. Existing v2 manifests and fixtures remain compatible.
