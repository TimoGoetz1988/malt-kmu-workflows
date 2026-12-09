.PHONY: test demo clean docker-build

test:
	python3 tests/run_all.py

docker-build:
	docker build -t malt-workflow-runner:local .

demo:
	python3 01_erechnung_validator_quarantaene/src/workflow.py \
		--input 01_erechnung_validator_quarantaene/fixtures/sample_input.json \
		--config configs/client.example.json

clean:
	rm -rf var/test_run var/test_run_safe
