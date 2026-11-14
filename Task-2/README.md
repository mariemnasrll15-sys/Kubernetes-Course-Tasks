FastAPI Guestbook on Kubernetes

A multi-tier Guestbook application deployed on Kubernetes using Minikube, featuring FastAPI, MySQL, Docker, Persistent Storage, ConfigMaps, Secrets, and NGINX Ingress.

Project Overview

This project demonstrates how to deploy a containerized backend application connected to a MySQL database in a Kubernetes environment.

The application provides RESTful API endpoints for creating and retrieving guestbook messages.

Key Features

- FastAPI backend with RESTful API endpoints.
- MySQL 8.0 database.
- Two replicas of the FastAPI application.
- Persistent database storage using PersistentVolume and PersistentVolumeClaim.
- ConfigMap for non-sensitive application configuration.
- Secret for database credentials.
- ClusterIP Services for internal communication.
- NGINX Ingress for external HTTP access.
- Data persistence verification after MySQL Pod deletion and recreation.

Architecture

                 External Client
                       |
                       v
                 NGINX Ingress
                       |
                       v
               webapp-api Service
                       |
                +------+------+
                |             |
                v             v
           FastAPI Pod 1  FastAPI Pod 2
                |             |
                +------+------+
                       |
                       v
                 mysql Service
                       |
                       v
                   MySQL Pod
                       |
                       v
                      PVC
                       |
                       v
                      PV
                       |
                       v
                 HostPath Storage

Technologies Used

Technology| Purpose
Python 3.11| Application development
FastAPI| REST API framework
MySQL 8.0| Relational database
Docker| Containerization
Kubernetes| Container orchestration
Minikube| Local Kubernetes cluster
NGINX Ingress| External HTTP routing
YAML| Kubernetes configuration
Linux / WSL| Development environment

Project Structure

Task-2/
│
├── app/
│   ├── main.py
│   ├── Dockerfile
│   └── requirements.txt
│
├── manifests/
│   ├── pv.yaml
│   ├── pvc.yaml
│   ├── mysql-secret.yaml
│   ├── webapp-config.yaml
│   ├── mysql-deployment.yaml
│   ├── mysql-service.yaml
│   ├── webapp-deployment.yaml
│   ├── webapp-service.yaml
│   └── ingress.yaml
│
├── screenshots/
│   ├── pv-pvc-bound.png
│   ├── api-messages.png
│   ├── ingress-api-info.png
│   └── mysql-persistence.png
│
└── README.md

Kubernetes Configuration

1. Persistent Storage

A 2Gi PersistentVolume was configured using HostPath storage.

The volume uses node affinity to ensure it is located on "minikube-m02".

A PersistentVolumeClaim requests the same storage capacity and uses the "manual" StorageClass.

2. Database Configuration

MySQL 8.0 is deployed with one replica.

Database credentials and initialization settings are provided through a Kubernetes Secret.

The MySQL data directory "/var/lib/mysql" is mounted using the PersistentVolumeClaim.

3. Application Configuration

A ConfigMap named "webapp-config" provides:

- "APP_TITLE"
- "MYSQL_HOST"

A Secret named "mysql-secret" provides the database environment variables required by the application.

4. FastAPI Deployment

The FastAPI application is containerized using Docker.

The image is built locally and loaded into Minikube.

The Kubernetes Deployment runs two replicas of the application.

Both replicas receive their configuration from the ConfigMap and Secret.

5. Networking

Two ClusterIP Services provide internal communication:

- "mysql": Allows the FastAPI application to communicate with MySQL.
- "webapp-api": Exposes the FastAPI Pods internally.

An NGINX Ingress resource routes external HTTP requests to the "webapp-api" Service through path "/".

API Endpoints

Method| Endpoint| Description
GET| "/api/info"| Returns application information and status
GET| "/api/messages"| Retrieves all guestbook messages
POST| "/api/messages"| Creates a new guestbook message

Example POST Request

{
  "name": "Mariem",
  "message": "My first Kubernetes message"
}

Example Response

{
  "id": 1,
  "name": "Mariem",
  "message": "My first Kubernetes message"
}

Deployment and Verification

The following steps were used to deploy and verify the application.

1. Build the Docker Image

docker build -t guestbook-api:v1 ./app

2. Load the Image into Minikube

minikube image load guestbook-api:v1

3. Apply Kubernetes Manifests

kubectl apply -f manifests/

4. Enable NGINX Ingress

minikube addons enable ingress

5. Verify Kubernetes Resources

kubectl get pods
kubectl get deployments
kubectl get services
kubectl get ingress
kubectl get pv,pvc

Testing and Persistence Verification

The application was tested through the NGINX Ingress endpoint.

API Information

curl http://MINIKUBE_IP/api/info

Create a Guestbook Message

curl -X POST http://MINIKUBE_IP/api/messages \
-H "Content-Type: application/json" \
-d '{"name":"Mariem","message":"My first Kubernetes message"}'

Retrieve Messages

curl http://MINIKUBE_IP/api/messages

Persistent Storage Test

To verify database persistence:

1. Create a guestbook message.
2. Delete the MySQL Pod.
3. Wait for the MySQL Deployment to create a replacement Pod.
4. Retrieve the guestbook messages again.
5. Verify that the previously stored message is still available.

The test was successful: the original message remained available after the MySQL Pod was deleted and recreated.

Both the PersistentVolume and PersistentVolumeClaim reached the "Bound" status.

Screenshots

The "screenshots/" directory contains evidence of the following tests:

Screenshot| Description
"pv-pvc-bound.png"| PersistentVolume and PersistentVolumeClaim bound successfully
"api-messages.png"| Guestbook message creation and retrieval
"ingress-api-info.png"| Successful API access through NGINX Ingress
"mysql-persistence.png"| Data preserved after MySQL Pod recreation

Learning Outcomes

Through this project, I practiced:

- Deploying containerized applications on Kubernetes.
- Managing application configuration using ConfigMaps and Secrets.
- Configuring PersistentVolumes and PersistentVolumeClaims.
- Connecting multiple application components using Kubernetes Services.
- Exposing applications through NGINX Ingress.
- Managing multiple replicas using Deployments.
- Verifying persistent database storage after Pod recreation.

---

Project: Task Session 2 – FastAPI + MySQL with ConfigMap, Secret & Ingress
Environment: Minikube / Kubernetes
Status: Successfully deployed and tested