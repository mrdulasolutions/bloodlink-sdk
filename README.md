# BloodLink SDK

[Linux downloads](https://github.com/mrdulasolutions/bloodlink-sdk/releases) · [Changelog](CHANGELOG.md)

Build a device adapter, test it against known inputs, and hand the same manifest to an AI agent. The SDK runs locally in Blood. You can complete the first experiment without hardware, a model account or a network connection after installation.

Run `./bloodlink-sdk research "Acme Meter 42"` to prepare searches for a public product name. The SDK stays offline. Your agent uses its web tools to read vendor documentation, GitHub projects and PDF manuals. Check firmware, host compatibility, framing, units and side effects before writing fixtures. Record a source and finding for each operation with `record`.

[![Checks](https://github.com/mrdulasolutions/bloodlink-sdk/actions/workflows/checks.yml/badge.svg)](https://github.com/mrdulasolutions/bloodlink-sdk/actions/workflows/checks.yml)
**0.4 preview** · [Runtime](https://github.com/mrdulasolutions/bloodlink) · [Registry](https://github.com/mrdulasolutions/bloodlink-registry) · [Manifest contract](REGISTRY.md) · [Agent guide](WORKFLOW.md) · [Skill](skills/bloodlink-adapter/SKILL.md)

```console
$ ./bloodlink-sdk run lab-sensor temperature.read 235
{"adapter":"lab-sensor","action":"temperature.read","mode":"offline","output":"23.5"}
```

The example uses a simulated sensor reporting tenths of a degree. The adapter declares the conversion. The SDK and runtime share the operation evaluator so the same input has the same meaning in both tools.

## Quickstart

Already using BloodLink? Run `./bloodlink sdk` in the runtime checkout in place of `./bloodlink-sdk` below. Each checkout has its own workspace. Choose one for each draft.

For the standalone SDK, use Linux, Git, Clang 16+ and [Blood 0.0.26](https://github.com/anomalyco/blood/releases/tag/v0.0.26).

```sh
git clone https://github.com/mrdulasolutions/bloodlink-sdk.git
cd bloodlink-sdk
blood check
blood test
blood build --opt 1 -o bloodlink-sdk

./bloodlink-sdk scaffold lab-sensor
./bloodlink-sdk check .local/sdk/lab-sensor/manifest.json
./bloodlink-sdk test lab-sensor
./bloodlink-sdk run lab-sensor temperature.read 235
./bloodlink-sdk plan lab-sensor
```

Expect two declared actions, three passing fixtures and a research task. If the ID already exists, run `test` against that draft or choose another ID. The SDK preserves existing files.

## From raw input to a callable action

A manifest describes the whole adapter. This one formats a shelf number.

```json
{
  "schema": 2,
  "id": "my-shelf",
  "version": "0.1.0",
  "name": "Shelf label",
  "transport": "virtual",
  "actions": [
    {"id": "label.format", "op": "text.prefix", "value": "Shelf "}
  ]
}
```

The caller uses `label.format`. The operation `text.prefix` defines how to compute its result. You can publish a new action using an existing operation without changing the runtime. A new wire protocol requires a reviewed transport implementation.

| Operation | Configuration | Example |
|---|---|---|
| `number.scale` | Positive integer divisor | `235` divided by `10` returns `23.5` |
| `text.prefix` | Text to prepend | `02` becomes `Shelf 02` |
| `literal` | Constant output | A unit query returns `Celsius` |

[Temperature](examples/temperature) and [label](examples/labels) fixtures exercise virtual operations. The [USB inventory example](examples/usb) uses a real device operation against a synthetic kernel descriptor. This lets you test a hardware adapter on a machine with no attached peripherals.

```sh
./bloodlink-sdk test-file examples/labels/manifest.json examples/labels/fixtures.json
./bloodlink-sdk test-file examples/usb/manifest.json examples/usb/fixtures.json
```

A passing fixture demonstrates an offline transformation. It cannot establish that a physical sensor emitted the input or that a command reached a peripheral.

## Hand off to the runtime

Run these in a built [runtime checkout](https://github.com/mrdulasolutions/bloodlink). Replace the example path if your draft is elsewhere.

```sh
./bloodlink install ../bloodlink-sdk/.local/sdk/lab-sensor/manifest.json
./bloodlink invoke lab-sensor temperature.read 235
./bloodlink verify lab-sensor temperature.read 235 23.5
```

The runtime can now expose the installed action through its agent interface. Review the [registry procedure](REGISTRY.md) before submitting a public manifest. Keep raw readings, hardware identifiers and private notes out of pull requests.

## Command reference

| After `./bloodlink-sdk` | Purpose |
|---|---|
| `scaffold ID [--transport TYPE]` | Create a new private draft with two example actions and fixtures |
| `check FILE` | Validate a schema 2 manifest |
| `test ID` | Compare every declared action to at least one expected output |
| `test-file MANIFEST FIXTURES` | Check a separate pair of files without creating a workspace |
| `run ID ACTION INPUT` | Evaluate a virtual operation or read a field from synthetic USB descriptor JSON |
| `record ID ACTION HTTPS_URL FINDING` | Save a research note locally |
| `attest ID ACTION SUMMARY` | Rerun all fixtures and record a review statement |
| `plan ID` | Identify the next task for a coding agent |

Commands produce JSON on success. Help is plain text. Invalid operations return a nonzero exit code and a diagnostic on stderr.

## Inside the project

| Path | Role |
|---|---|
| [sdk.blood](sdk.blood) | Operation evaluation, scaffolding, tests and planning |
| [registry.blood](registry.blood) | Shared manifest validation from the registry |
| [sdk_tests.blood](sdk_tests.blood) | In-memory tests for input rejection, coverage and evidence invalidation |
| [schemas](schemas) | Editor schemas for [manifests](schemas/manifest.schema.json) and [fixtures](schemas/fixtures.schema.json) |
| [WORKFLOW.md](WORKFLOW.md) | Agent integration and evidence lifecycle |

Moving from the earlier draft format? Preserve the old directory, start a new schema 2 draft and map each old label to a supported operation. Old source scripts are never imported. See [contributing](CONTRIBUTING.md) and [security](SECURITY.md).
