.PHONY: help manifest bindings smoke test
help: ## List targets
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN{FS=":.*?## "}{printf "  %-10s %s\n",$$1,$$2}'
manifest: ## Print the connector manifest
	urirun-connector-email manifest
bindings: ## Print urirun bindings
	urirun-connector-email bindings
smoke: ## bindings -> urirun connectors smoke (doctor, no server needed)
	urirun-connector-email bindings | python3 -m urirun.v2 connectors smoke - \
	  --run 'email://host/doctor/query/report' --payload '{}' \
	  --allow 'email://*' --name email
test: ## Install editable + smoke
	pip install -e . && python3 -m pytest -q && $(MAKE) smoke
