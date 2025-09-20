.PHONY: build train retrain serve stop

# Variables
IMAGE_NAME = benchmatch
CONTAINER_NAME = benchmatch-container

# Commands
build:
	@docker build -t $(IMAGE_NAME) .

train:
	@docker run --rm -v $(pwd)/data:/app/data -v $(pwd)/models:/app/models $(IMAGE_NAME) python -m src.main

retrain:
	@docker run --rm -v $(pwd)/data:/app/data -v $(pwd)/models:/app/models $(IMAGE_NAME) python -m src.main --retrain

serve:
	@docker run -d --name $(CONTAINER_NAME) -p 8000:8000 -v $(pwd)/data:/app/data -v $(pwd)/models:/app/models $(IMAGE_NAME)

stop:
	@docker stop $(CONTAINER_NAME)
