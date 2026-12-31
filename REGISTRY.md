# Adapter contract v2

[SDK](README.md) · [Registry](https://github.com/mrdulasolutions/bloodlink-registry) · [Runtime](https://github.com/mrdulasolutions/bloodlink)

The distribution unit is a single UTF-8 JSON manifest. Public manifests contain declarative operations. They cannot launch executables or supply filesystem targets. The runtime owner selects the endpoint and authorizes hardware actions.

The [Mentra Live reference package](https://github.com/mrdulasolutions/bloodlink-registry/tree/main/packages/mentra-live-sample) binds `ble.photo_once`, `ble.audio_once` and `ble.av_once` exclusively to the reviewed Mac driver. All three require empty values, the exact version and ordered action list, and fresh authorization for live use. The media definition may be reviewed and replayed across platforms. Community drafts cannot substitute their own operations. The separate `mentra-live` definition remains limited to telemetry and inspection.

## Format and limits

See the [temperature example](examples/temperature/manifest.json) and [editor schema](schemas/manifest.schema.json). The [Blood validator](registry.blood) checks byte bounds and semantic restrictions beyond the editor schema. Unknown fields are rejected.

| Field | Rule |
|---|---|
| `schema` | Integer `2` |
| `id` | Lowercase ASCII letter followed by lowercase letters, digits or hyphens. At most 63 bytes. `index` is reserved. Only the exact reference manifest can use `mentra-live-sample` |
| `version` | Three dot-separated decimal numbers, each one to seven digits with no redundant leading zeros |
| `name` | Nonblank printable ASCII, up to 80 bytes. No double quote or backslash |
| `transport` | `virtual`, `usb`, `ble`, `serial` or `network`. A label alone grants no transport access |
| `actions` | 1–64 records with unique IDs. Each contains exactly `id`, `op` and `value` |

Each action ID follows the adapter grammar and also permits dots and underscores after its initial letter. Values are strings up to 1,024 UTF-8 bytes. The entire manifest is limited to 16 KiB.

- `number.scale` divides a finite numeric input by a positive decimal integer from 1 to 1,000,000,000. The evaluator uses floating point. Use the returned string when checking exact precision.
- `text.prefix` joins the configured prefix and the input.
- `literal` returns the configured value without using the input.

Keep expected outputs free of the reserved `Error:` prefix. Virtual evaluation accepts inputs up to 4,096 bytes. Expressions requiring code execution or raw hardware operations need a separate reviewed implementation.

## Serial and network operations

Use transport `serial` or `network` for these operations. Only `bridge.call` accepts agent input. Line fixtures supply complete replies with LF or CRLF terminators. The decoder accepts up to 4096 bytes including terminators.

- [`line.read`](examples/serial) has an empty value and receives one line.
- [`line.request`](examples/instrument) sends the exact configured value and LF. Use 1–128 printable ASCII bytes with at least one non-space. Agent input is forbidden.
- [`binary.request`](examples/protocol) sends 1–256 fixed bytes. Enter hexadecimal pairs, a colon and the exact reply length in bytes. For `a500ff:4` a valid fixture has eight hex digits as input. The decoder emits lowercase hex.
- [`binary.read`](examples/protocol) reads the exact number of bytes in `value` without sending a command. Both binary operations accept reply lengths of 1–2048 bytes.
- [`line.stream`](examples/protocol) collects 1–16 complete lines within 4096 bytes and returns them as a JSON array. The fixture's `expected` field contains the compact array encoded as a string.
- [`bridge.call`](examples/bridge) has an empty value. The runtime sends JSON containing `capability` and `input` strings. The response must contain a single `value` string.

Use `./bloodlink-sdk encode ID ACTION [INPUT]` to preview outgoing bytes. Offline fixtures check decoding. The [runtime session](https://github.com/mrdulasolutions/bloodlink/blob/main/docs/protocols.md) can combine up to 16 authorized actions on one connection. Review every fixed command and the bridge's input validation before granting access.

## USB descriptor fields

Use transport `usb` and operation `usb.field` to select one kernel-provided property by name. The supported values are `vendor_id`, `product_id`, `product` and `interfaces`. The first two are four hex digits, the third is a product label, and the last returns a JSON array of two-digit interface classes. See the [USB adapter](examples/usb/manifest.json) and [synthetic cases](examples/usb/fixtures.json).

The SDK expects its input string to contain a JSON object with all four fields. It never contacts a physical device. In the runtime an owner must approve a matching hardware selector before a live device read. Do not use synthetic output to infer a physical connection. Serial numbers, endpoints, arbitrary paths and raw writes are outside this operation.

## Fixtures

Each [fixture file](examples/temperature/fixtures.json) contains an array of 1–256 cases within 64 KiB. Each case contains exactly three strings, `action`, `input` and `expected`. Every declared action must have coverage. Comparisons use exact output text. The suite stops at the first invalid result.

## Distribution

Review the manifest in the [runtime](https://github.com/mrdulasolutions/bloodlink) and run offline and authorized live checks separately. For a pull request to the [community registry](https://github.com/mrdulasolutions/bloodlink-registry), include the reviewed public manifest, updated index and sanitized test evidence. Keep workspace notes and local proof files private. A review statement never enables new hardware operations. For updates, increment the numeric version and retain the same ID and transport. Users [review the exact candidate digest](https://github.com/mrdulasolutions/bloodlink-registry#review-an-upgrade) before upgrading and reauthorizing any named connection.
