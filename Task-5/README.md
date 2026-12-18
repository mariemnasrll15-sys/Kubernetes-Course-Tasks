# Task 5 - Kubernetes GitOps and Zero-Downtime Deployment

## Overview

This task implements a GitOps-based deployment workflow using Helm and Argo CD.
The Webapp is managed through a separate GitOps repository, while the existing
MySQL StatefulSets remain managed separately.

## Repositories

- Main repository: https://github.com/mariemnasrll15-sys/Kubernetes-Course-Tasks
- GitOps repository: https://github.com/mariemnasrll15-sys/webapp-gitops

## Application Changes

The FastAPI application includes:

- `/health` endpoint for startup and liveness probes.
- `/ready` endpoint for readiness checks.
- Database connectivity checks during startup.
- Graceful termination using a `preStop` hook.

## Kubernetes Deployment

The Webapp Helm chart configures:

- Two application replicas.
- Startup, liveness, and readiness probes.
- RollingUpdate strategy:
  - `maxSurge: 1`
  - `maxUnavailable: 0`
- Graceful termination period.
- PodDisruptionBudget with `minAvailable: 1`.

## GitOps Workflow

Argo CD Application:

- Name: `webapp-stack`
- Namespace: `argocd`
- Repository: `webapp-gitops`
- Path: `webapp-stack`
- Target revision: `main`

Automated self-healing is enabled and pruning is disabled.

The GitOps chart manages only the Webapp resources. MySQL StatefulSets and
their persistent volumes are kept outside Argo CD management.

## Verification Results

### 1. Application Health

The application health endpoint returned HTTP 200.

### 2. Argo CD Synchronization

The Argo CD Application reached:

- Sync Status: `Synced`
- Health Status: `Healthy`

### 3. Self-Healing

A manual scaling change was made to the Webapp Deployment.
Argo CD automatically restored the replica count defined in Git.

### 4. Git-Driven Rolling Release

A Git commit triggered a Deployment update.
The new ReplicaSet became ready with two available replicas.

A continuous HTTP request loop was running during the rollout.
The observed requests returned `SUCCESS`, with no observed `FAILED` responses
in the captured output.

### 5. Git-Based Rollback

The release commit was reverted using `git revert`.

- Release commit: `0f77d5b`
- Revert commit: `2d475ff`

The revert was pushed to GitHub.
Argo CD synchronized the change, and the Deployment rollout completed
successfully.

### 6. Node Drain

The full node-drain test has not been performed.

The MySQL StatefulSets use persistent volumes backed by node-local
HostPath storage. Draining the nodes hosting MySQL without a storage migration
or backup plan could risk database availability or data.

The control-plane node also hosts essential cluster services, so it was not
drained during this test.

## Screenshots

Add the following evidence to the `screenshots/` directory:

1. Argo CD Application showing `Synced` and `Healthy`.
2. Continuous HTTP request loop during the rolling release.
3. Argo CD self-healing after the manual scaling test.
4. Git-driven rollback and successful rollout.
5. Node-drain test, if safely completed later.

