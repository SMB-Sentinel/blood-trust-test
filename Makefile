.PHONY: all build check test demo bench model independent
all: test

build:
	mkdir -p build
	blood build runner.main --release -o build/trust
	blood build mock.main --release -o build/mock

check:
	blood check
	blood lint
	blood test --engine native
	blood test trust/check_tests.blood --engine vm
	blood test trust/check_tests.blood --engine vm --seeds 0:64

test: check build
	python3 mock/test_contention.py -v
	python3 tests/integration.py -v

demo: build
	python3 scripts/demo.py

bench: build
	python3 scripts/demo.py --repeat 5

model:
	cd model && blood pkg fetch && blood check --frozen && blood test --frozen --engine vm && blood test --frozen --engine native

independent: build
	python3 tests/independent/replay.py
