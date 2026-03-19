# Deployment Guide

Production deployment strategies for the ML Inference API.

## Table of Contents

1. [Cloud Platforms](#cloud-platforms)
2. [Docker Deployment](#docker-deployment)
3. [Kubernetes Deployment](#kubernetes-deployment)
4. [CI/CD Pipeline](#cicd-pipeline)
5. [Environment Configuration](#environment-configuration)
6. [Security Best Practices](#security-best-practices)
7. [Monitoring & Logging](#monitoring--logging)

## Cloud Platforms

### AWS Deployment

#### Option 1: AWS ECS (Elastic Container Service)

```bash
# 1. Push images to ECR
aws ecr create-repository --repository-name ml-api-backend
aws ecr create-repository --repository-name ml-api-frontend

# 2. Build and tag images
docker build -t ml-api-backend:latest ./backend
docker build -t ml-api-frontend:latest ./frontend

# 3. Tag for ECR
docker tag ml-api-backend:latest <account-id>.dkr.ecr.<region>.amazonaws.com/ml-api-backend:latest
docker tag ml-api-frontend:latest <account-id>.dkr.ecr.<region>.amazonaws.com/ml-api-frontend:latest

# 4. Push to ECR
aws ecr get-login-password --region <region> | docker login --username AWS --password-stdin <account-id>.dkr.ecr.<region>.amazonaws.com
docker push <account-id>.dkr.ecr.<region>.amazonaws.com/ml-api-backend:latest
docker push <account-id>.dkr.ecr.<region>.amazonaws.com/ml-api-frontend:latest

# 5. Create ECS task definitions and services (use AWS Console or CLI)
```

#### Option 2: AWS Elastic Beanstalk

```bash
# Initialize EB application
eb init -p docker ml-api

# Create environment
eb create ml-api-prod

# Deploy
eb deploy
```

#### Option 3: AWS Lambda + API Gateway (Serverless)

For the backend only, using Mangum adapter:

```python
# backend/app/main.py
from mangum import Mangum
from app.main import app

handler = Mangum(app)
```

Deploy with AWS SAM or Serverless Framework.

### Google Cloud Platform

#### Google Cloud Run

```bash
# 1. Build and push to GCR
gcloud builds submit --tag gcr.io/<project-id>/ml-api-backend ./backend
gcloud builds submit --tag gcr.io/<project-id>/ml-api-frontend ./frontend

# 2. Deploy to Cloud Run
gcloud run deploy ml-api-backend \
  --image gcr.io/<project-id>/ml-api-backend \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated

gcloud run deploy ml-api-frontend \
  --image gcr.io/<project-id>/ml-api-frontend \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```

### Microsoft Azure

#### Azure Container Instances

```bash
# Create resource group
az group create --name ml-api-rg --location eastus

# Create container registry
az acr create --resource-group ml-api-rg --name mlapiregistry --sku Basic

# Build and push
az acr build --registry mlapiregistry --image ml-api-backend:latest ./backend
az acr build --registry mlapiregistry --image ml-api-frontend:latest ./frontend

# Deploy
az container create \
  --resource-group ml-api-rg \
  --name ml-api-backend \
  --image mlapiregistry.azurecr.io/ml-api-backend:latest \
  --cpu 2 --memory 4 \
  --registry-login-server mlapiregistry.azurecr.io \
  --registry-username <username> \
  --registry-password <password> \
  --dns-name-label ml-api-backend \
  --ports 8000
```

## Docker Deployment

### Single VPS/Server

```bash
# 1. SSH into server
ssh user@your-server.com

# 2. Install Docker and Docker Compose
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# 3. Clone repository
git clone <your-repo-url>
cd ml-api

# 4. Configure environment
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env.local
# Edit .env files

# 5. Deploy
docker-compose up -d

# 6. Setup Nginx reverse proxy
sudo apt install nginx
sudo nano /etc/nginx/sites-available/ml-api
```

Nginx configuration:

```nginx
server {
    listen 80;
    server_name your-domain.com;

    # Frontend
    location / {
        proxy_pass http://localhost:3000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }

    # Backend API
    location /api/ {
        proxy_pass http://localhost:8000/api/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }

    # Health check
    location /health {
        proxy_pass http://localhost:8000/health;
    }
}
```

Enable and restart:

```bash
sudo ln -s /etc/nginx/sites-available/ml-api /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### SSL/TLS with Let's Encrypt

```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

## Kubernetes Deployment

### Deployment Manifests

**backend-deployment.yaml:**

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ml-api-backend
  labels:
    app: ml-api-backend
spec:
  replicas: 3
  selector:
    matchLabels:
      app: ml-api-backend
  template:
    metadata:
      labels:
        app: ml-api-backend
    spec:
      containers:
        - name: backend
          image: your-registry/ml-api-backend:latest
          ports:
            - containerPort: 8000
          env:
            - name: ENVIRONMENT
              value: "production"
            - name: MODEL_PATH
              value: "/models/lightgcn_model.pth"
            - name: DEVICE
              value: "cpu"
          volumeMounts:
            - name: model-storage
              mountPath: /models
              readOnly: true
          resources:
            requests:
              memory: "2Gi"
              cpu: "1000m"
            limits:
              memory: "4Gi"
              cpu: "2000m"
          livenessProbe:
            httpGet:
              path: /liveness
              port: 8000
            initialDelaySeconds: 30
            periodSeconds: 10
          readinessProbe:
            httpGet:
              path: /ready
              port: 8000
            initialDelaySeconds: 10
            periodSeconds: 5
      volumes:
        - name: model-storage
          persistentVolumeClaim:
            claimName: model-pvc
---
apiVersion: v1
kind: Service
metadata:
  name: ml-api-backend-service
spec:
  selector:
    app: ml-api-backend
  ports:
    - protocol: TCP
      port: 80
      targetPort: 8000
  type: LoadBalancer
```

**frontend-deployment.yaml:**

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ml-api-frontend
  labels:
    app: ml-api-frontend
spec:
  replicas: 2
  selector:
    matchLabels:
      app: ml-api-frontend
  template:
    metadata:
      labels:
        app: ml-api-frontend
    spec:
      containers:
        - name: frontend
          image: your-registry/ml-api-frontend:latest
          ports:
            - containerPort: 3000
          env:
            - name: NEXT_PUBLIC_API_URL
              value: "http://ml-api-backend-service"
          resources:
            requests:
              memory: "512Mi"
              cpu: "250m"
            limits:
              memory: "1Gi"
              cpu: "500m"
---
apiVersion: v1
kind: Service
metadata:
  name: ml-api-frontend-service
spec:
  selector:
    app: ml-api-frontend
  ports:
    - protocol: TCP
      port: 80
      targetPort: 3000
  type: LoadBalancer
```

**Persistent Volume for Models:**

```yaml
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: model-pvc
spec:
  accessModes:
    - ReadOnlyMany
  resources:
    requests:
      storage: 5Gi
```

Deploy to Kubernetes:

```bash
kubectl apply -f backend-deployment.yaml
kubectl apply -f frontend-deployment.yaml
kubectl apply -f model-pvc.yaml

# Check status
kubectl get pods
kubectl get services

# View logs
kubectl logs -f deployment/ml-api-backend
```

## CI/CD Pipeline

### GitHub Actions

**.github/workflows/deploy.yml:**

```yaml
name: Build and Deploy

on:
  push:
    branches: [main]

jobs:
  build-and-deploy:
    runs-on: ubuntu-latest

    steps:
      - uses: actions/checkout@v3

      - name: Set up Docker Buildx
        uses: docker/setup-buildx-action@v2

      - name: Log in to Docker Hub
        uses: docker/login-action@v2
        with:
          username: ${{ secrets.DOCKER_USERNAME }}
          password: ${{ secrets.DOCKER_PASSWORD }}

      - name: Build and push backend
        uses: docker/build-push-action@v4
        with:
          context: ./backend
          push: true
          tags: your-username/ml-api-backend:latest

      - name: Build and push frontend
        uses: docker/build-push-action@v4
        with:
          context: ./frontend
          push: true
          tags: your-username/ml-api-frontend:latest

      - name: Deploy to production
        run: |
          # SSH into server and pull new images
          ssh user@your-server "cd ml-api && docker-compose pull && docker-compose up -d"
```

## Environment Configuration

### Production Environment Variables

**Backend (.env):**

```bash
APP_NAME="ML Inference API"
VERSION="1.0.0"
ENVIRONMENT="production"
DEBUG=false

# Security
SECRET_KEY="your-secret-key-change-this"
ALLOWED_HOSTS=["your-domain.com"]

# Model
MODEL_PATH="/app/models/lightgcn_model.pth"
DEVICE="cuda"  # or "cpu"

# CORS
CORS_ORIGINS=["https://your-domain.com"]

# Logging
LOG_LEVEL="INFO"
LOG_FORMAT="json"

# Performance
WORKERS=4
```

**Frontend (.env.local):**

```bash
NEXT_PUBLIC_API_URL=https://api.your-domain.com
NODE_ENV=production
```

## Security Best Practices

1. **Use HTTPS** - Always use SSL/TLS in production
2. **Environment Variables** - Never commit `.env` files
3. **API Keys** - Rotate regularly, use secrets management
4. **CORS** - Restrict to specific origins
5. **Rate Limiting** - Implement request throttling
6. **Input Validation** - Validate all user inputs
7. **Dependency Scanning** - Use tools like Dependabot
8. **Container Scanning** - Scan Docker images for vulnerabilities

## Monitoring & Logging

### Logging Solutions

- **ELK Stack**: Elasticsearch + Logstash + Kibana
- **Grafana Loki**: Lightweight log aggregation
- **CloudWatch**: AWS native logging
- **Stackdriver**: GCP native logging

### Metrics & Monitoring

- **Prometheus + Grafana**: Metrics collection and visualization
- **Datadog**: All-in-one monitoring
- **New Relic**: APM and infrastructure monitoring

### Application Metrics to Track

- Request rate
- Error rate
- Latency (p50, p95, p99)
- Model inference time
- Memory usage
- CPU usage

## Cost Optimization

1. **Auto-scaling**: Scale based on load
2. **Spot instances**: Use for non-critical workloads
3. **Resource limits**: Set appropriate CPU/memory limits
4. **Caching**: Implement caching for repeated requests
5. **CDN**: Use CDN for frontend assets

## Backup & Disaster Recovery

1. **Model Versioning**: Keep multiple model versions
2. **Database Backups**: Regular automated backups
3. **Configuration Backups**: Version control all configs
4. **Disaster Recovery Plan**: Document recovery procedures

## Summary

Choose deployment strategy based on:

- **Small scale**: Single VPS with Docker Compose
- **Medium scale**: Kubernetes on managed service (EKS, GKE, AKS)
- **Large scale**: Multi-region Kubernetes with auto-scaling
- **Serverless**: AWS Lambda/Cloud Run for variable workloads
