# BloodLink SDK

[![Language Blood](https://img.shields.io/badge/language-Blood-b4233b)](https://github.com/anomalyco/blood)
[![Checks](https://github.com/mrdulasolutions/bloodlink-sdk/actions/workflows/checks.yml/badge.svg)](https://github.com/mrdulasolutions/bloodlink-sdk/actions/workflows/checks.yml)

**Describe your hardware's capabilities and test what goes over the wire.** The SDK uses Blood to validate manifests, preview outbound bytes, decode synthetic replies and track evidence for review. It runs offline without opening a device. The [BloodLink runtime](https://github.com/mrdulasolutions/bloodlink) handles live connections and access grants.

[Quickstart](#quickstart) · [Manifest contract](REGISTRY.md) · [Agent workflow](WORKFLOW.md) · [Adapter skill](skills/bloodlink-adapter/SKILL.md) · [Registry](https://github.com/mrdulasolutions/bloodlink-registry) · [Releases](https://github.com/mrdulasolutions/bloodlink-sdk/releases)

## Quickstart

Run `./bloodlink-sdk research "Acme Meter 42"` to prepare searches for a public product name. The SDK stays offline. Your agent uses its web tools to read vendor documentation, GitHub projects and PDF manuals. Check firmware, host compatibility, framing, units and side effects before writing fixtures. Record a source and finding for each operation with `record`.

Already have BloodLink? Run `./bloodlink sdk` in the runtime directory in place of `./bloodlink-sdk`. Keep each draft in one workspace.

For a standalone build use macOS or Linux, Git, Clang 16+ and [Blood 0.0.26](https://github.com/anomalyco/blood/releases/tag/v0.0.26).

```sh
git clone https://github.com/mrdulasolutions/bloodlink-sdk.git
cd bloodlink-sdk
blood check
blood test
blood build --opt 1 -o bloodlink-sdk
./bloodlink-sdk test-file examples/protocol/manifest.json examples/protocol/fixtures.json
```

The synthetic probe has four actions and four fixtures. It tests a fixed binary request, a three-line stream, a two-byte counter and a final line command. A passing fixture tells you that the decoder returned the expected value for the supplied bytes.

## Investigate an operation that failed

For a live failure, start with [BloodLink Doctor](https://github.com/mrdulasolutions/bloodlink/blob/main/docs/doctor.md) in the runtime. The agent can compare public sources, create a synthetic failure case here and test the correction offline. Check the proposed effects with the owner before any new hardware operation. Never put recordings or private identifiers into a draft. See the [Mentra Live media example](https://github.com/mrdulasolutions/bloodlink-registry/tree/main/packages/mentra-live-sample) for an end-to-end package. With the registry cloned next to this checkout, run the following offline test on macOS or Linux. Expect three actions and three fixtures to pass. Use a new ID for your own draft.

```sh
./bloodlink-sdk test-file ../bloodlink-registry/catalog/mentra-live-sample.json ../bloodlink-registry/packages/mentra-live-sample/fixtures.json
```

## Build a draft for your device

Choose an unused ID. Start with a passive serial or TCP reader, then edit `.local/sdk/my-device/manifest.json` and `fixtures.json` to match your documented protocol.

```sh
./bloodlink-sdk scaffold my-device --transport serial
./bloodlink-sdk check .local/sdk/my-device/manifest.json
./bloodlink-sdk test my-device
./bloodlink-sdk encode my-device sample.read
./bloodlink-sdk plan my-device
```

The initial reader sends zero bytes. To review an example of a fixed command, copy the synthetic probe into a second draft in a fresh workspace.

```sh
./bloodlink-sdk scaffold framed-probe --transport network &&
  cp examples/protocol/manifest.json examples/protocol/fixtures.json .local/sdk/framed-probe/
./bloodlink-sdk test framed-probe
./bloodlink-sdk encode framed-probe probe.start
./bloodlink-sdk run framed-probe probe.start FF000A80
```

The encoder returns `"request_hex":"a500ff"` and `"bytes":3`. The decoder normalizes the four-byte response to `"ff000a80"`. Only use commands that the device owner has reviewed against the actual protocol.

| Example | Operation | What the fixture supplies |
|---|---|---|
| [Serial reader](examples/serial) | `line.read` | A complete text line |
| [Instrument](examples/instrument) | `line.request` | A reply to a fixed text command |
| [Framed probe](examples/protocol) | `binary.request`, `binary.read`, `line.stream` | Hexadecimal bytes or multiple terminated lines |
| [Bridge](examples/bridge) | `bridge.call` | A JSON response from a custom driver |
| [USB inventory](examples/usb) | `usb.field` | Synthetic kernel descriptor JSON |
| [Temperature](examples/temperature) and [label](examples/labels) | `number.scale`, `literal`, `text.prefix` | Offline values for pure transformations |

Serial and TCP adapters can combine multiple declared actions in one [bounded runtime session](https://github.com/mrdulasolutions/bloodlink/blob/main/docs/protocols.md). A user-supplied bridge can handle additional protocols and maintain device state between calls.

## Hand off to the owner

Run the following in a built [runtime](https://github.com/mrdulasolutions/bloodlink) checkout after reviewing your draft. Adjust the paths if the checkouts live elsewhere.

```sh
./bloodlink registry inspect ../bloodlink-sdk/.local/sdk/my-device/manifest.json
./bloodlink install ../bloodlink-sdk/.local/sdk/my-device/manifest.json
./bloodlink capabilities my-device
```

The owner chooses an [endpoint, allowed capabilities and agent scope](https://github.com/mrdulasolutions/bloodlink/blob/main/docs/connections.md). Keep addresses, secrets, local grants and raw readings out of the public manifest. For distribution and version upgrades, see the [registry review process](https://github.com/mrdulasolutions/bloodlink-registry#review-an-upgrade).

## Test a contributed package

The runtime's [task workflow](https://github.com/mrdulasolutions/bloodlink/blob/main/docs/goals.md) lets an agent map a user's desired outcome to actions and find an existing adapter or build missing support. The owner reviews new permissions and confirms the outcome before the agent offers a contribution. Keep a draft intended for automatic packaging in the runtime workspace so it can verify the offline evidence and the installed manifest.

To replay a proposed package offline from a registry checkout, substitute the adapter ID below.

```sh
../bloodlink-sdk/bloodlink-sdk test-file catalog/ID.json packages/ID/fixtures.json
```

The synthetic fixtures test the adapter's transformations. Each new owner must separately authorize and verify operations on their device.

## Command reference

| After `./bloodlink-sdk` | Purpose |
|---|---|
| `scaffold ID [--transport TYPE]` | Create a new private draft. Serial and network drafts begin with one passive reader |
| `check FILE` | Validate a schema 2 manifest |
| `test ID` | Check at least one passing fixture per declared action |
| `test-file MANIFEST FIXTURES` | Check a portable pair without creating a workspace |
| `encode ID ACTION [INPUT]` | Preview the exact outbound stream bytes in hex |
| `run ID ACTION INPUT` | Evaluate a transformation or decode a synthetic response |
| `record ID ACTION HTTPS_URL FINDING` | Keep a source note locally |
| `attest ID ACTION SUMMARY` | Rerun fixtures and save an offline review statement |
| `plan ID` | Identify the next development task |

Commands produce JSON on success. Help is plain text. Rejections return a nonzero exit code and a diagnostic on stderr.

The [evaluator](sdk.blood), [validator](registry.blood) and [tests](sdk_tests.blood) are shared with the runtime. See [editor schemas](schemas), [contribution guide](CONTRIBUTING.md), [security notes](SECURITY.md) and [changelog](CHANGELOG.md).
