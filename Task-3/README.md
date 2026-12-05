# Guestbook API – MySQL Replication on Kubernetes

A multi-tier Guestbook application deployed on Kubernetes using Minikube and Helm. The project demonstrates MySQL primary-replica replication, Kubernetes RBAC, NetworkPolicies, persistent storage, and application deployment.

## Project Overview

The application is built with FastAPI and MySQL 8.0. It uses one MySQL Writer instance and two MySQL Read Replicas.

- **Writes:** FastAPI sends write operations to the MySQL Writer.
- **Reads:** FastAPI retrieves messages through the MySQL Read Service.
- **Replication:** Both read replicas continuously replicate data from the writer using MySQL GTID-based replication.

All Kubernetes resources are packaged and deployed using a Helm chart.

## Key Features

- FastAPI backend with REST API endpoints.
- MySQL 8.0 Writer with two Read Replicas.
- GTID-based MySQL replication.
- Two FastAPI application replicas.
- Persistent storage for MySQL using StatefulSets and PVCs.
- Kubernetes ConfigMaps and Secrets.
- ClusterIP Services for internal communication.
- NGINX Ingress for external HTTP access.
- RBAC user named `dev-user`, restricted to the `webapp-stack` namespace.
- NetworkPolicies restricting access to MySQL.
- Helm chart for managing the application resources.

## Architecture

```text
                    External Client
                          |
                          v
                     NGINX Ingress
                          |
                          v
                    Webapp Service
                          |
                  +-------+-------+
                  |               |
                  v               v
             FastAPI Pod 1   FastAPI Pod 2
                  |               |
                  +-------+-------+
                          |
             +------------+------------+
             |                         |
        Write Operations          Read Operations
             |                         |
             v                         v
        MySQL Writer              MySQL Read Service
          (1 Pod)                       |
             |                    +-----+-----+
             |                    |           |
             v                    v           v
        Binary Log             Replica 0   Replica 1
             |                    ^           ^
             +--------------------+-----------+
                    MySQL Replication
```

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Application development |
| FastAPI | REST API framework |
| MySQL 8.0 | Relational database |
| Docker | Containerization |
| Kubernetes | Container orchestration |
| Minikube | Local Kubernetes cluster |
| Helm | Kubernetes package management |
| NGINX Ingress | HTTP routing |
| RBAC | Access control |
| NetworkPolicy | Network traffic restrictions |
| YAML | Kubernetes configuration |
| Linux / WSL | Development environment |

## Project Structure

```text
Task-3/
├── app/
│   ├── Dockerfile
│   ├── main.py
│   └── requirements.txt
│
├── helm/
│   └── webapp-stack/
│       ├── Chart.yaml
│       ├── values.yaml
│       ├── mysql/
│       │   └── init/
│       │       ├── 01-replication-user.sql
│       │       ├── replica-entrypoint.sh
│       │       └── replica-setup.sh
│       └── templates/
│           ├── dev-user-role.yaml
│           ├── dev-user-rolebinding.yaml
│           ├── ingress.yaml
│           ├── mysql-init-configmap.yaml
│           ├── mysql-network-policy.yaml
│           ├── mysql-read-config.yaml
│           ├── mysql-read-headless-service.yaml
│           ├── mysql-read-service.yaml
│           ├── mysql-read-statefulset.yaml
│           ├── mysql-replica-script-configmap.yaml
│           ├── mysql-replica-setup-configmap.yaml
│           ├── mysql-secret.yaml
│           ├── mysql-write-service.yaml
│           ├── mysql-writer-config.yaml
│           ├── mysql-writer-statefulset.yaml
│           ├── webapp-config.yaml
│           ├── webapp-deployment.yaml
│           └── webapp-service.yaml
│
├── manifests/
├── screenshots/
└── README.md
```

## MySQL Replication

The database architecture contains:

- One MySQL Writer StatefulSet.
- Two MySQL Read Replica StatefulSet Pods.
- A Writer Service named `mysql-write`.
- A Read Service named `mysql-read`.
- A headless Service for the read replicas.

The writer uses binary logging and GTID-based replication. Each replica connects to `mysql-write` using a dedicated replication account.

The replicas are configured as read-only using:

```sql
SET GLOBAL read_only = ON;
SET GLOBAL super_read_only = ON;
```

Replication was verified on both replicas using:

```sql
SHOW REPLICA STATUS\G
```

The following results were confirmed on both replicas:

- `Replica_IO_Running: Yes`
- `Replica_SQL_Running: Yes`
- `Seconds_Behind_Source: 0`
- No replication errors.

## Application Configuration

The FastAPI application uses:

- `mysql-write` for write operations.
- `mysql-read` for read operations.

The application was tested by creating a guestbook message through the API and retrieving it through the read service. The message was returned successfully.

## RBAC

A Kubernetes user named `dev-user` was configured using a client certificate.

A Role and RoleBinding grant the user permissions within the `webapp-stack` namespace only.

Authorization was tested:

| Test | Expected | Result |
|---|---|---|
| Get Pods in `webapp-stack` | Yes | Yes |
| Delete Pods in `webapp-stack` | No | No |
| Get Pods in `default` | No | No |

## NetworkPolicies

NetworkPolicies restrict incoming traffic to the MySQL Pods:

- The Writer allows traffic from the FastAPI application and MySQL read replicas.
- The Read Replicas allow traffic from the FastAPI application.
- Unauthorized Pods are not allowed to connect to MySQL on TCP port 3306.

A temporary unauthorized Pod was created for testing. DNS resolution for `mysql-write` succeeded, but the connection to MySQL timed out, as expected. The temporary Pod was deleted after the test.

## Deployment Using Helm

Build the FastAPI Docker image:

```bash
docker build -t guestbook-api:task3 ./app
```

Load the image into Minikube:

```bash
minikube -p task3 image load guestbook-api:task3
```

Install the Helm release:

```bash
cd helm/webapp-stack

helm install webapp-stack . \
  --namespace webapp-stack \
  --create-namespace
```

For subsequent chart updates:

```bash
helm upgrade webapp-stack . --namespace webapp-stack
```

Check the release:

```bash
helm status webapp-stack -n webapp-stack
helm list -n webapp-stack
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/info` | Returns application information and status |
| GET | `/api/messages` | Retrieves guestbook messages from the read service |
| POST | `/api/messages` | Creates a message through the writer |

Example POST request:

```bash
curl -X POST http://127.0.0.1:8001/api/messages \
-H "Content-Type: application/json" \
-d '{"name":"Mariem","message":"Testing MySQL Replication"}'
```

Retrieve messages:

```bash
curl http://127.0.0.1:8001/api/messages
```

## Verification

The following checks were completed:

1. All MySQL Writer, Read Replica, and FastAPI Pods reached `Running`.
2. Both MySQL replicas reported successful IO and SQL replication threads.
3. A message was inserted through the FastAPI API.
4. The inserted message was retrieved through the read service.
5. RBAC permissions were tested using the `dev-user-context`.
6. NetworkPolicy behavior was tested using an unauthorized temporary Pod.
7. The Helm release was successfully installed and upgraded.

## Screenshots

The `screenshots/` directory contains evidence of deployment and testing:

- `pods-running.png` – All application and database Pods running.
- `mysql-replication-0.png` – MySQL Read Replica 0 replication status.
- `mysql-replication-1.png` – MySQL Read Replica 1 replication status.
- `api-test.png` – Successful API message creation and retrieval.
- `rbac-test.png` – RBAC authorization checks for dev-user.
- `network-policy-test.png` – NetworkPolicy blocking unauthorized MySQL access.

## Learning Outcomes

Through this project, I practiced:

- Deploying applications with Helm.
- Managing stateful workloads using StatefulSets.
- Configuring MySQL primary-replica replication.
- Managing persistent database storage.
- Controlling access with Kubernetes RBAC.
- Restricting network traffic with NetworkPolicies.
- Connecting FastAPI applications to separate read and write database services.
- Testing Kubernetes resources and application behavior.

**Project:** Task Session 3 & 4 – MySQL Read Replicas, RBAC, NetworkPolicy & Helm
**Environment:** Minikube / Kubernetes
**Application:** FastAPI + MySQL 8.0
**Deployment:** Helm