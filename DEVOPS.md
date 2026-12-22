# DevOps & Containerization Guide

This project is packaged with **Docker**, **Docker Compose**, **Kubernetes (Kustomize)**, **GitHub Actions CI/CD**, and a **Makefile**.

## Architecture

- **Backend (`Dockerfile`, port `5002`)**: Multi-stage Python 3.9 slim image running Gunicorn (`app:app`), with `en_core_web_sm` pre-installed, non-root `appuser`, `MPLBACKEND=Agg`, and `/api/health` healthcheck.
- **Frontend (`Frontend/Dockerfile`, port `8080` -> `3000`)**: Unprivileged Nginx Alpine image (`nginxinc/nginx-unprivileged`) serving static assets and reverse-proxying `/api/` to `backend-service:5002` ([Frontend/nginx.conf](Frontend/nginx.conf)).
- **Database (`mongo:7.0`)**: Local MongoDB container with persistent volume (`mongo-data` in Compose, `mongodb-pvc` in Kubernetes).

## Quick Start with Docker Compose

1. (Optional) Copy environment template:
   ```bash
   cp .env.example .env
   ```
2. Build and start the full stack:
   ```bash
   make docker-up
   ```
3. (Optional) Seed sample job listings into local MongoDB:
   ```bash
   make seed
   ```
4. Open the app:
   - Frontend: http://localhost:3000
   - Backend / Flask UI: http://localhost:5002
   - Health check: http://localhost:5002/api/health

## Kubernetes Deployment (`k8s/`)

Manifests are managed with Kustomize inside [k8s/](k8s/kustomization.yaml):
- `namespace.yaml` (`job-rec-system`)
- `configmap.yaml` & `secret.yaml`
- `mongodb-pvc.yaml`, `mongodb-deployment.yaml`, `mongodb-service.yaml`
- `backend-deployment.yaml`, `backend-service.yaml`, `backend-hpa.yaml` (autoscaling 2–6 replicas at 70% CPU)
- `frontend-deployment.yaml`, `frontend-service.yaml`
- `ingress.yaml` (`jobs.local`)

Validate and deploy:
```bash
make k8s-validate
make k8s-apply
```

To expose locally via port-forwarding:
```bash
kubectl -n job-rec-system port-forward svc/frontend-service 3000:8080
kubectl -n job-rec-system port-forward svc/backend-service 5002:5002
```

## CI/CD & Testing

- **Run tests locally:** `make test`
- **GitHub Actions ([.github/workflows/ci-cd.yml](.github/workflows/ci-cd.yml)):**
  1. `test-and-lint`: Installs Python 3.9 dependencies + `en_core_web_sm` and runs `Backend/tests/`.
  2. `validate-devops`: Validates `docker compose config -q`, renders `kubectl kustomize k8s/`, and checks schemas with `kubeconform`.
  3. `docker-build-and-scan`: Builds both images with Buildx and runs Trivy vulnerability scans.
