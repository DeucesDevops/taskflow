ENV ?= production

.PHONY: validate local-verify plan apply kubeconfig teardown

validate:
	./scripts/terraform-validate.sh

plan:
	./scripts/apply-environment.sh $(ENV) plan

apply:
	./scripts/apply-environment.sh $(ENV) apply

kubeconfig:
	./scripts/update-kubeconfig.sh $(ENV)

teardown:
	./scripts/teardown-environment.sh $(ENV)

# Runs the application on this Docker host. No Azure commands.
local-verify:
	./scripts/setup.sh
	docker compose up --build --wait --wait-timeout 300
	python3 scripts/smoke.py
	python3 scripts/milestone2_smoke.py
	docker compose exec -T auth-service node --input-type=module < scripts/check-isolation.mjs
	@state_dir=$$(mktemp -d); \
	trap 'rm -rf "$$state_dir"' EXIT; \
	python3 scripts/persistence_smoke.py seed "$$state_dir/state.json" && \
	docker compose down && \
	docker compose up --wait --wait-timeout 300 && \
	python3 scripts/persistence_smoke.py check "$$state_dir/state.json"
