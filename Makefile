.PHONY: help dev test docker-build docker-up docker-down docker-logs seed k8s-validate k8s-apply k8s-delete

PYTHON := Backend/venv/bin/python
APP_NS := job-rec-system

help: ## Show available DevOps commands
	@grep -E '^[a-zA-Z0-9_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

dev: ## Run Flask backend locally
	cd Backend && MPLBACKEND=Agg ../$(PYTHON) -u app.py

test: ## Run backend unit & smoke tests
	cd Backend && MPLBACKEND=Agg ../$(PYTHON) -m unittest discover -s tests -v

docker-build: ## Build backend and frontend Docker images
	docker compose build

docker-up: ## Start MongoDB, Backend, and Frontend with Docker Compose
	docker compose up -d --build

docker-down: ## Stop and remove Docker Compose containers
	docker compose down

docker-logs: ## Tail Docker Compose logs
	docker compose logs -f

seed: ## Seed MongoDB job listings via backend /seed endpoint
	curl -f http://localhost:5002/seed

k8s-validate: ## Render and validate Kustomize Kubernetes manifests
	kubectl kustomize k8s/ > /dev/null && echo "Kubernetes manifests rendered successfully"

k8s-apply: ## Deploy stack to Kubernetes cluster
	kubectl apply -k k8s/

k8s-delete: ## Delete stack from Kubernetes cluster
	kubectl delete -k k8s/
