.PHONY: build
build:
	docker-compose -f docker-compose.yml build

.PHONY: up
up:
	docker-compose -f docker-compose.yml up

.PHONY: stop
stop:
	docker-compose stop

.PHONY: api-bash
api-bash:
	docker exec -it snkpkapi /bin/bash

.PHONY: db-psql
db-psql:
	docker exec -it snkpkdb psql -U snkpk -d snkpkdb
