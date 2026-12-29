# Adapter contract v2

[SDK](README.md) · [Registry](https://github.com/mrdulasolutions/bloodlink-registry) · [Runtime](https://github.com/mrdulasolutions/bloodlink)

The distribution unit is a single UTF-8 JSON manifest. Public manifests contain declarative operations. They cannot specify an executable, a filesystem target or a command to run. Operations requiring access to physical hardware are reserved for reviewed built-in handlers.

## Format and limits

See the [temperature example](examples/temperature/manifest.json) and [editor schema](schemas/manifest.schema.json). The [Blood validator](registry.blood) checks byte bounds and semantic restrictions beyond the editor schema. Unknown fields are rejected.

| Field | Rule |
|---|---|
| `schema` | Integer `2` |
| `id` | Lowercase ASCII letter followed by lowercase letters, digits or hyphens. At most 63 bytes. The ID `index` is reserved |
| `version` | Three dot-separated decimal numbers, each one to seven digits with no redundant leading zeros |
| `name` | Nonblank printable ASCII, up to 80 bytes. No double quote or backslash |
| `transport` | `virtual`, `usb`, `ble`, `serial` or `network`. A label alone grants no transport access |
| `actions` | 1–64 records with unique IDs. Each contains exactly `id`, `op` and `value` |

Each action ID follows the adapter grammar and also permits dots and underscores after its initial letter. Values are strings up to 1,024 UTF-8 bytes. The entire manifest is limited to 16 KiB.

- `number.scale` divides a finite numeric input by a positive decimal integer from 1 to 1,000,000,000. The evaluator uses floating point. Use the returned string when checking exact precision.
- `text.prefix` joins the configured prefix and the input.
- `literal` returns the configured value without using the input.

Keep expected outputs free of the reserved `Error:` prefix. Virtual evaluation accepts inputs up to 4,096 bytes. Expressions requiring code execution or raw hardware operations need a separate reviewed implementation.

## USB descriptor fields

Use transport `usb` and operation `usb.field` to select one kernel-provided property by name. The supported values are `vendor_id`, `product_id`, `product` and `interfaces`. The first two are four hex digits, the third is a product label, and the last returns a JSON array of two-digit interface classes. See the [USB adapter](examples/usb/manifest.json) and [synthetic cases](examples/usb/fixtures.json).

The SDK expects its input string to contain a JSON object with all four fields. It never contacts a physical device. In the runtime an owner must approve a matching hardware selector before a live device read. Do not use synthetic output to infer a physical connection. Serial numbers, endpoints, arbitrary paths and raw writes are outside this operation.

## Fixtures

Each [fixture file](examples/temperature/fixtures.json) contains an array of 1–256 cases within 64 KiB. Each case contains exactly three strings, `action`, `input` and `expected`. Every declared action must have coverage. Comparisons use exact output text. The suite stops at the first invalid result.

## Distribution

Review the manifest in the [runtime](https://github.com/mrdulasolutions/bloodlink) and run offline and authorized live checks separately. For a pull request to the [community registry](https://github.com/mrdulasolutions/bloodlink-registry), include the reviewed public manifest, updated index and sanitized test evidence. Keep workspace notes and local proof files private. A review statement never enables new hardware operations.
