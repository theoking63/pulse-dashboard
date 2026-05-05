# Pulse Dashboard Kubernetes Manifests

This directory contains the Kubernetes manifests for deploying the Pulse Dashboard application.

## Files

- **deployment.yaml** — Deployment configuration for the dashboard (2 replicas, nginx-based)
- **service.yaml** — LoadBalancer service to expose the dashboard
- **configmap.yaml** — ConfigMap with dashboard configuration + Secret with credentials

## Deployment

```bash
kubectl apply -f manifests/
```

## ArgoCD Integration

This repository is monitored by ArgoCD for continuous deployment. Any changes to files in this directory will be automatically deployed to the Kubernetes cluster.

## Credentials Reference

The manifests reference sensitive data stored in the `pulse-secrets` Secret:
- `db-host` — Database connection host
- `db-password` — Database password
- `api-key` — API authentication key

These are provided as stringData for testing purposes.
