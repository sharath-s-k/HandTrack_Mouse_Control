# Deployment Guide

Complete deployment guide for Virtual Mouse Hand Gesture Recognition system.

## Table of Contents

- [Local Deployment](#local-deployment)
- [Docker Deployment](#docker-deployment)
- [Cloud Deployment](#cloud-deployment)
- [Monitoring](#monitoring)
- [Scaling](#scaling)
- [Troubleshooting](#troubleshooting)

## Local Deployment

### Prerequisites

- Python 3.11+
- Node.js 18+
- MongoDB 7+
- Docker & Docker Compose (optional)

### Quick Start

1. **Clone repository**
   ```bash
   git clone <repository-url>
   cd virtual-mouse
   ```

2. **Setup environment**
   ```bash
   cp deployment/.env.example .env
   # Edit .env with your configuration
   ```

3. **Install dependencies**
   ```bash
   # Backend
   cd backend
   pip install -r requirements.txt
   
   # Frontend
   cd ../frontend
   npm install
   ```

4. **Start services**
   ```bash
   # Terminal 1: AI Service
   cd ai_service
   python api_server.py
   
   # Terminal 2: Backend
   cd backend
   python run.py
   
   # Terminal 3: Frontend
   cd frontend
   npm run dev
   ```

## Docker Deployment

### Using Docker Compose

1. **Setup environment**
   ```bash
   cp deployment/.env.example .env
   # Edit .env with your configuration
   ```

2. **Deploy**
   ```bash
   chmod +x deployment/scripts/deploy.sh
   ./deployment/scripts/deploy.sh
   ```

   Or manually:
   ```bash
   docker-compose up -d
   ```

3. **Verify services**
   ```bash
   docker-compose ps
   curl http://localhost:8000/health
   ```

4. **View logs**
   ```bash
   docker-compose logs -f
   ```

5. **Stop services**
   ```bash
   docker-compose down
   ```

### Individual Services

#### AI Service
```bash
cd ai_service
docker build -t virtual-mouse-ai .
docker run -p 8001:8001 -v $(pwd)/../models:/app/models virtual-mouse-ai
```

#### Backend
```bash
cd backend
docker build -t virtual-mouse-backend .
docker run -p 8000:8000 --env-file .env virtual-mouse-backend
```

#### Frontend
```bash
cd frontend
docker build -t virtual-mouse-frontend .
docker run -p 3000:80 virtual-mouse-frontend
```

## Cloud Deployment

### AWS Deployment

#### Using ECS (Elastic Container Service)

1. **Build and push images to ECR**
   ```bash
   # Login to ECR
   aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com
   
   # Build and push
   docker build -t ai-service ./ai_service
   docker tag ai-service:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/virtual-mouse-ai:latest
   docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/virtual-mouse-ai:latest
   ```

2. **Deploy using CloudFormation**
   ```bash
   aws cloudformation create-stack \
     --stack-name virtual-mouse \
     --template-body file://deployment/aws/cloudformation-template.yml \
     --parameters ParameterKey=Environment,ParameterValue=production
   ```

3. **Deploy using ECS CLI**
   ```bash
   ecs-cli compose --file docker-compose.yml up
   ```

#### Using EC2

1. **Launch EC2 instance**
   - AMI: Ubuntu 22.04
   - Instance type: t3.medium or larger
   - Security groups: Allow ports 22, 80, 443, 8000, 8001

2. **Install Docker**
   ```bash
   curl -fsSL https://get.docker.com -o get-docker.sh
   sh get-docker.sh
   ```

3. **Deploy**
   ```bash
   git clone <repository-url>
   cd virtual-mouse
   ./deployment/scripts/deploy.sh
   ```

### Vercel Deployment (Frontend)

1. **Install Vercel CLI**
   ```bash
   npm i -g vercel
   ```

2. **Deploy**
   ```bash
   cd frontend
   vercel --prod
   ```

3. **Configure environment variables**
   - Go to Vercel dashboard
   - Add `VITE_API_URL` environment variable

### Railway Deployment

1. **Install Railway CLI**
   ```bash
   npm i -g @railway/cli
   ```

2. **Login and deploy**
   ```bash
   railway login
   railway init
   railway up
   ```

## Monitoring

### Prometheus & Grafana

Monitoring is included in Docker Compose setup.

1. **Access Prometheus**
   - URL: http://localhost:9090

2. **Access Grafana**
   - URL: http://localhost:3001
   - Default credentials: admin/admin

3. **View dashboards**
   - Navigate to Dashboards
   - Import Virtual Mouse dashboard

### Health Checks

```bash
# AI Service
curl http://localhost:8001/health

# Backend
curl http://localhost:8000/health

# Frontend
curl http://localhost:3000
```

### Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend

# Last 100 lines
docker-compose logs --tail=100 backend
```

## Scaling

### Horizontal Scaling

```bash
# Scale backend to 3 replicas
./deployment/scripts/scale.sh backend 3

# Scale AI service to 2 replicas
./deployment/scripts/scale.sh ai_service 2
```

### Load Balancing

For production, use a load balancer:

- **AWS**: Application Load Balancer
- **Nginx**: Reverse proxy configuration
- **Traefik**: Automatic service discovery

### Auto-scaling

Configure auto-scaling based on:
- CPU utilization
- Memory usage
- Request rate
- Queue depth

## Environment Variables

### Required Variables

```bash
# MongoDB
MONGODB_URL=mongodb://localhost:27017
MONGODB_DB_NAME=virtual_mouse_db

# Security
SECRET_KEY=your-secret-key

# Services
AI_SERVICE_URL=http://localhost:8001
VITE_API_URL=http://localhost:8000
```

### Production Variables

```bash
# Set in production
DEBUG=False
LOG_LEVEL=INFO
ENVIRONMENT=production

# Use strong secrets
SECRET_KEY=<generate-strong-secret>
MONGODB_PASSWORD=<strong-password>
```

## Backup & Recovery

### Backup

```bash
# Run backup script
./deployment/scripts/backup.sh
```

Backups include:
- MongoDB database
- Model files
- Configuration files

### Recovery

```bash
# Restore MongoDB
docker-compose exec -T mongodb mongorestore --archive < backup_file.archive

# Restore models
tar -xzf backups/models_*.tar.gz
```

## Security

### Production Checklist

- [ ] Change all default passwords
- [ ] Use strong SECRET_KEY
- [ ] Enable HTTPS
- [ ] Configure CORS properly
- [ ] Set up firewall rules
- [ ] Enable authentication
- [ ] Regular security updates
- [ ] Monitor for vulnerabilities

### SSL/TLS

Use Let's Encrypt or AWS Certificate Manager:

```bash
# Using Certbot
certbot --nginx -d yourdomain.com
```

## Performance Tuning

### Database

- Enable indexing
- Configure connection pooling
- Set appropriate timeouts

### Application

- Enable caching
- Optimize queries
- Use connection pooling
- Configure worker processes

### Infrastructure

- Use CDN for static assets
- Enable compression
- Configure caching headers
- Use load balancer

## Troubleshooting

### Services not starting

1. Check logs: `docker-compose logs`
2. Verify environment variables
3. Check port availability
4. Verify model files exist

### High latency

1. Check AI service response time
2. Monitor database queries
3. Check network latency
4. Review application logs

### Memory issues

1. Increase container memory limits
2. Optimize model loading
3. Check for memory leaks
4. Monitor resource usage

## Support

For issues:
1. Check logs
2. Review documentation
3. Check GitHub issues
4. Contact support

