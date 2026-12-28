# BloodLink SDK

Build and test adapter drafts for the [BloodLink runtime](https://github.com/mrdulasolutions/bloodlink). This standalone toolkit uses Python 3.11+ on Linux. It runs offline without glasses or a Blood compiler.

## Try it

```sh
python3 -m unittest
python3 -m unittest discover -s examples/mentra-events
python3 workflow.py scaffold demo-sensor --transport ble
python3 -m unittest discover -s .local/sdk/demo-sensor
```

The scaffold creates a manifest, decoder and contract test under `.local/sdk/`. Choose a new ID for each draft. The [Mentra example](examples/mentra-events) demonstrates button-event decoding with synthetic inputs.

Read the [development workflow](WORKFLOW.md) for research, offline tests and review. Use `python3` here in place of the runtime's `.venv/bin/python`. Run the live commands in the runtime checkout. Each checkout has its own private workspace.

Submit reviewed public manifest metadata to the [community registry](https://github.com/mrdulasolutions/bloodlink-registry). Driver integration belongs in a separate runtime pull request. Keep real device identifiers, credentials, recordings and private test logs out of commits.
