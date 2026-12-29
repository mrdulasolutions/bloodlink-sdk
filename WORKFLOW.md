# Develop an adapter with an agent

The [SDK](README.md) supplies the evaluator, tests and next-step planner. Your coding agent supplies source research and file edits. The [runtime](https://github.com/mrdulasolutions/bloodlink) owns device access. Read the [agent skill](skills/bloodlink-adapter/SKILL.md) for a reusable operating procedure.

## Iterate from evidence

```mermaid
flowchart LR
    A[Identify model] --> B[Scaffold]
    B --> C[Define actions and fixtures]
    C --> D[Test]
    D -->|Failure| C
    D -->|Pass| E[Record sources]
    E --> F[Attest offline checks]
    F --> G[Review]
    G -->|Inputs changed| C
    G --> H[Runtime install and verification]
```

1. Identify public model and protocol identifiers. Search the [registry](https://github.com/mrdulasolutions/bloodlink-registry) for an existing adapter before creating another. Avoid searching with a serial number, Bluetooth address or private recording.
2. Run `./bloodlink-sdk scaffold lab-sensor` once. Edit `.local/sdk/lab-sensor/manifest.json` and `fixtures.json` to describe the actual transformation. Remove every unsupported example action.
3. Use `./bloodlink-sdk test lab-sensor` to check the entire draft. Include at least one passing case per action. Check units, negative values and boundary inputs. Rejections belong in [Blood tests](sdk_tests.blood).
4. For serial and network actions, use `./bloodlink-sdk encode ID ACTION [INPUT]` to inspect the exact request bytes offline. Check framing, line terminators, reply sizes and command side effects against the source. Use the [synthetic probe](examples/protocol) to rehearse mixed binary and line replies.
5. Run `./bloodlink-sdk plan lab-sensor` after each change. The planner returns one stage, action and task. It never grants permission to use a physical device.

## Rehearse the review cycle

These commands use the unmodified virtual example. The reference describes the fixture, so this rehearsal makes no hardware compatibility claim. In a real submission use a versioned source from the manufacturer and a precise test summary.

```sh
ref=https://github.com/mrdulasolutions/bloodlink-sdk/blob/main/sdk.blood
./bloodlink-sdk record lab-sensor temperature.read "$ref" "Virtual input in tenths, divisor 10"
./bloodlink-sdk attest lab-sensor temperature.read "Offline readings 235 and -15 gave 23.5 and -1.5"
./bloodlink-sdk record lab-sensor identity.read "$ref" "Virtual label equals the adapter ID"
./bloodlink-sdk attest lab-sensor identity.read "Offline fixture returned lab-sensor"
./bloodlink-sdk plan lab-sensor
```

The last step returns `review`. The planner compares each proof against the exact current manifest, fixtures and capability note. Changing shared files invalidates all affected attestations, even a whitespace edit. Recording new evidence for one action makes only that action's proof stale. These are mutable local records. They provide no signatures or independent certification.

## When to stop

| Stage | Next action |
|---|---|
| `identify` | Choose a valid public adapter ID |
| `scaffold` | Create a fresh draft in this checkout |
| `repair` | Fix the manifest or its ID |
| `test` | Resolve an invalid fixture, missing coverage or unexpected result |
| `research` | Verify a source and record a concise finding |
| `attest` | Read the evidence and rerun fixtures before recording a summary |
| `review` | Inspect the manifest for unsupported claims and personal data. Proceed to the runtime only within authorized scope |

Stop if a transport is missing, a test repeats without progress, the requested step requires new permissions or a proprietary protocol remains undocumented. Report the missing evidence. See [the manifest contract](REGISTRY.md) before distribution.
