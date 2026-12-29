.PHONY: build test examples

build:
	blood check
	blood build --opt 1 -o bloodlink-sdk

test: build
	blood test
	$(MAKE) examples

examples:
	./bloodlink-sdk test-file examples/temperature/manifest.json examples/temperature/fixtures.json
	./bloodlink-sdk test-file examples/labels/manifest.json examples/labels/fixtures.json
	./bloodlink-sdk test-file examples/usb/manifest.json examples/usb/fixtures.json
