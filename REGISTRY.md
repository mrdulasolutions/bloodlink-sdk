# BloodLink adapter catalogs

A catalog tracks device descriptions and declared actions. The runtime grants no permissions or executable handlers when you import metadata. Running a new hardware driver still requires implementation, review and tests. An installed community record never replaces the bundled Mentra Live handler.

## Unified CLI

From the [runtime checkout](https://github.com/mrdulasolutions/bloodlink), use `./bloodlink registry` wherever the examples below say `python registry.py`. The top-level shortcuts work from that same checkout.

| Command | Effect |
|---|---|
| `./bloodlink search mentra` | Search the active verified snapshot offline |
| `./bloodlink install mentra-live` | Return the bundled record or install a new community ID as metadata |
| `./bloodlink update` | Fetch the preview's pinned Git revision and verify the index and every manifest before switching the local selection |
| `./bloodlink update --revision COMMIT --sha256 DIGEST` | Select another reviewed snapshot using a full 40-character Git revision and the 64-character index digest |
| `./bloodlink publish FILE` | Validate a new manifest and preview it locally |
| `./bloodlink publish FILE --submit` | Use Git and the authenticated GitHub CLI to fork if needed, push a new branch and open a pull request on the registry |

For submission, configure your Git author identity and GitHub HTTPS credentials. Check `gh auth status` first. The branch contains only the manifest and rebuilt index. Git author information is public too. The command handles new IDs. Changes to existing IDs go through manual review. A failed PR creation after a successful push may leave a branch on GitHub.

## Local inventory

Run from the project root. The registry uses only Python's standard library.

```sh
python registry.py list
python registry.py show mentra-live
python registry.py export mentra-live /tmp/mentra-live.json
python registry.py inspect /tmp/mentra-live.json
```

The export preserves the original bytes and prints the SHA-256 digest. Use a fresh destination. Local records and their pins live under `.local/registry` by default. Set `BLOODLINK_REGISTRY` to a private directory to share records between worktrees. Treat that directory as trusted. Anyone able to edit both a file and its local pin can replace them.

## Exchange a community catalog

Prepare an empty directory containing one `<id>.json` file per reviewed manifest. To try this offline, create a sample record and publish a local index.

```sh
bundle=$(mktemp -d)
cat > "$bundle/example.json" <<'JSON'
{
  "schema": 1,
  "id": "example",
  "version": "0.1.0",
  "name": "Example",
  "transport": "ble",
  "actions": ["devices", "inspect"]
}
JSON
python registry.py index "$bundle"
```

Index creation validates each file and prints the index digest. Distribute the directory as a snapshot and provide the digest through a separate trusted channel. Use a fresh directory per release. The offline commands below use files only.

As a recipient, inspect a snapshot using the trusted index digest. Review the record before importing it. For a local demonstration use the digest printed above.

```sh
pin='replace-with-trusted-index-sha256'
python registry.py search "$bundle" --sha256 "$pin" --query example
python registry.py import "$bundle" example --sha256 "$pin"
python registry.py show example
```

For a single manifest, run `python registry.py install FILE --sha256 HASH` with the trusted **file** digest. Pinning checks the exact bytes, including whitespace. A digest supplied alongside untrusted files does not verify authorship. Each locally installed ID accepts one immutable version. Reinstalling identical bytes is harmless. Review upgrades in a separate registry directory before switching.

## Format and limits

See [the bundled record](catalog/mentra-live.json). Every field is required. IDs use lowercase letters, digits and hyphens, starting with a letter. Versions use major.minor.patch. Transport is one of `ble`, `usb`, `serial`, or `network`. Each of the 1–64 action labels starts with a lowercase letter and may also contain lowercase letters, digits, dots, underscores and hyphens. No extra fields or duplicate keys are accepted. The file limits are 16 KiB per adapter, 256 KiB per index and 512 records per registry. Community labels are untrusted metadata even after a digest check.
