SHELL := /usr/bin/env bash

WIDGET ?=
PURGE ?= 0
FORCE ?= 0
DRY_RUN ?= 0

.PHONY: install remove verify list-widgets build sync

install:
	@if [ -z "$(WIDGET)" ]; then echo "usage: make install WIDGET=/path/to/widget"; exit 1; fi
	@./scripts/widgets.sh add "$(WIDGET)"
	@echo "Reload the shell: killall qs quickshell; qs -c Aphrodite &"

remove:
	@if [ -z "$(WIDGET)" ]; then echo "usage: make remove WIDGET=<key> [PURGE=1] [FORCE=1] [DRY_RUN=1]"; exit 1; fi
	@ARGS=""; \
	if [ "$(PURGE)" = "1" ]; then ARGS="$$ARGS --purge"; fi; \
	if [ "$(FORCE)" = "1" ]; then ARGS="$$ARGS --force"; fi; \
	if [ "$(DRY_RUN)" = "1" ]; then ARGS="$$ARGS --dry-run"; fi; \
	./scripts/widgets.sh remove "$(WIDGET)" $$ARGS
	@echo "Reload the shell if running: killall qs quickshell; qs -c Aphrodite &"

verify:
	@if [ -z "$(WIDGET)" ]; then echo "usage: make verify WIDGET=/path/or/key"; exit 1; fi
	@./scripts/widgets.sh verify-compatibility "$(WIDGET)"

list-widgets:
	@./scripts/widgets.sh list

build:
	@if [ -z "$(WIDGET)" ]; then echo "usage: make build WIDGET=/path/or/key"; exit 1; fi
	@./scripts/widgets.sh build "$(WIDGET)"

sync:
	@./scripts/widgets.sh sync
