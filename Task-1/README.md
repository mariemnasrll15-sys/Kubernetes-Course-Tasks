Task 1: Multi-Container Pods (Init Container & Sidecar)

Overview

This task demonstrates how to run multiple containers inside Kubernetes Pods using Init Containers and Sidecar Containers.

The application deploys an Nginx Hello page that displays the current timestamp and automatically updates it every 5 seconds.

Cluster Architecture

- Kubernetes Cluster: 3 Nodes (Minikube)
- Main Container: Nginx
- Sidecar Container: Time Updater
- Init Container: init-done
- Port: 80
- "shareProcessNamespace: true"
- No volumes are used.

Container Responsibilities

1. Init Container (init-done)

- Prints "done" and exits successfully.
- Runs before the application containers.
- The remaining containers start only after successful completion.

2. Main Container (nginx)

- Runs the Nginx web server.
- Creates the initial "index.html".
- Displays the current timestamp.
- Serves the page on port 80.

3. Sidecar Container (time-updater)

- Updates the HTML page every 5 seconds.
- Uses "/proc/<pid>/root" to access the Nginx container's filesystem.
- Keeps the displayed timestamp up to date.

Deployment

First, create a 3-node Minikube cluster.

Check the cluster nodes:

kubectl get nodes

Apply the Kubernetes manifest:

kubectl apply -f pod.yaml

Check the running Pods:

kubectl get pods -o wide

Accessing the Nginx Application

Forward the application port:

kubectl port-forward deployment/hello-deployment 8080:80

Open the following URL in your browser:

http://localhost:8080

Expected output:

hello in MLOPS MENA COMMUNITY : YYYY-MM-DD HH:MM:SS

The timestamp updates automatically every 5 seconds.

Failure Testing

To test Kubernetes Init Container behavior, the Init Container command was intentionally changed to:

command: ["sh", "-c", "echo failed; exit 1"]

After applying the updated manifest, the newly created Pod entered:

- "Init:Error"
- "Init:CrashLoopBackOff"

The Init Container repeatedly failed, preventing the application containers in that Pod from starting.

The existing running Pods continued serving the application.

Recovery

The Init Container command was restored to its original successful command.

The manifest was applied again:

kubectl apply -f pod.yaml

The failed Pod was replaced, and the Deployment returned to its healthy state.

Final verification:

kubectl get pods
kubectl get nodes
kubectl get deployment

All three application Pods returned to "Running" with "2/2 Ready".

Screenshots

The following screenshots document the implementation and verification:

1. Three-node Minikube cluster.
2. Three running Pods distributed across the cluster nodes.
3. Nginx Hello page.
4. Automatic timestamp updates.
5. Init Container failure and CrashLoopBackOff.
6. Recovery and successful Pod startup.

Technologies Used

- Kubernetes
- Minikube
- Docker
- Nginx
- YAML
- Linux / Ubuntu

---

Project: MLOps MENA Community – Kubernetes Course
Task: Session 1 – Multi-Container Pods (Init Container & Sidecar)