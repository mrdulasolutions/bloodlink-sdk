# BloodLink SDK

Build a device adapter from a protocol reference and a handful of test messages. The SDK keeps research, decoder code and test evidence together so reviewers can see exactly what a draft supports.

[![Checks](https://github.com/mrdulasolutions/bloodlink-sdk/actions/workflows/checks.yml/badge.svg)](https://github.com/mrdulasolutions/bloodlink-sdk/actions/workflows/checks.yml)
[Runtime](https://github.com/mrdulasolutions/bloodlink) · [Registry](https://github.com/mrdulasolutions/bloodlink-registry) · [Workflow](WORKFLOW.md) · [Example](examples/mentra-events) · [Contribute](CONTRIBUTING.md)

## Choose your entry point

| If you have… | Run |
|---|---|
| A built [BloodLink checkout](https://github.com/mrdulasolutions/bloodlink#quickstart) | `./bloodlink sdk --help` there. All SDK subcommands below use the same arguments |
| Python 3.11+ on Linux | Use the standalone commands below. No glasses, Bluetooth service or Blood compiler required |

Each checkout keeps its own private `.local/sdk/` workspace. Choose one for a given draft.

## Try a decoder

```sh
git clone https://github.com/mrdulasolutions/bloodlink-sdk.git
cd bloodlink-sdk
python3 -m unittest
python3 -m unittest discover -s examples/mentra-events
PYTHONPATH=examples/mentra-events python3 - <<'PY'
from driver import decode
print(decode("button.events", b'{"type":"button_press","buttonId":"primary","pressType":"long"}'))
PY
```

Expected output

```text
{'buttonId': 'primary', 'pressType': 'long'}
```

The [example driver](examples/mentra-events/driver.py) accepts synthetic JSON event bytes. Its [fixtures](examples/mentra-events/test_button_events.py) exercise malformed payloads, size limits and defaults. The example makes no connection to a live device.

## Start your own adapter

```sh
python3 workflow.py scaffold demo-sensor --transport ble
python3 -m unittest discover -s .local/sdk/demo-sensor
```

A new ID creates three files. Existing drafts are preserved. Choose `ble`, `usb`, `serial` or `network` to describe the intended transport. Only Mentra Live over BLE has a bundled live runtime handler today.

| File | What to review |
|---|---|
| `manifest.json` | Public ID, name, version, transport and supported operations |
| `driver.py` | Pure byte decoders registered in `DECODERS`. Return a nonempty JSON-compatible object |
| `test_driver.py` | Contract test for unknown operations. Add a separate capability fixture before claiming support |

## Develop and verify

1. **Research.** Record a manufacturer reference and a precise finding with `record`. Keep serial numbers and recordings out of notes.
2. **Implement.** Add a decoder and a test named for the capability. For `temperature.read`, use `test_temperature_read.py`. Test valid, truncated and unexpected data.
3. **Test.** Run the draft suite. Use `attest` to record the result after reviewing it. Editing the driver, fixture or source note invalidates that attestation.
4. **Review.** Use `plan` with a saved profile to identify the next task. A passing offline fixture leaves hardware behavior unverified.
5. **Contribute.** Submit public metadata to the [registry](https://github.com/mrdulasolutions/bloodlink-registry#submit-an-adapter). Submit reviewed device integration separately to the [runtime](https://github.com/mrdulasolutions/bloodlink/blob/main/CONTRIBUTING.md).

| Command after `python3 workflow.py` | Inputs |
|---|---|
| `scaffold` | `ID --transport ble` |
| `record` | `ID CAPABILITY HTTPS_SOURCE "finding"` |
| `attest` | `ID CAPABILITY "offline test summary"` |
| `plan` | `PROFILE.json` |

See [the walkthrough](WORKFLOW.md) for command examples and the profile format. If a task stays in review, check whether any attested files changed. If the planner asks for research, confirm the adapter ID and workspace match. Read [security guidance](SECURITY.md) before running third-party drafts.
