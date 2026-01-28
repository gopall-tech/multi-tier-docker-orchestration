# Multi-Tier Docker Orchestration

A complete multi-tier application stack using Docker Compose demonstrating container orchestration best practices.

## Architecture

```
                    ┌─────────────┐
                    │   Nginx     │
                    │   Reverse   │
                    │   Proxy     │
                    └──────┬──────┘
                           │
              ┌────────────┴────────────┐
              │                         │
       ┌──────▼──────┐          ┌──────▼──────┐
       │  Frontend   │          │   Backend   │
       │   (React)   │          │   (Flask)   │
       └─────────────┘          └──────┬──────┘
                                       │
                          ┌────────────┴────────────┐
                          │                         │
                   ┌──────▼──────┐          ┌──────▼──────┐
                   │ PostgreSQL  │          │    Redis    │
                   │  Database   │          │    Cache    │
                   └─────────────┘          └─────────────┘
```

## Technology Stack

- **Frontend**: React 18 with Nginx serving static files
- **Backend**: Python Flask REST API with Gunicorn
- **Database**: PostgreSQL 15
- **Cache**: Redis 7
- **Reverse Proxy**: Nginx 1.25

## Project Structure

```
multi-tier-docker-orchestration/
├── frontend/                      # React frontend application
│   ├── Dockerfile                 # Multi-stage build (build + nginx)
│   ├── nginx.conf                 # Frontend nginx configuration
│   ├── src/                       # React source code
│   ├── public/                    # Static assets
│   └── package.json               # Node.js dependencies
├── backend/                       # Flask API backend
│   ├── Dockerfile                 # Multi-stage build (builder + production)
│   ├── app.py                     # Flask application
│   └── requirements.txt           # Python dependencies
├── nginx/                         # Nginx reverse proxy
│   ├── Dockerfile                 # Nginx image with custom config
│   └── nginx.conf                 # Reverse proxy configuration
├── scripts/                       # Utility scripts
│   ├── backup-db.sh               # Database backup script
│   └── restore-db.sh              # Database restore script
├── secrets/                       # Docker secrets (production)
│   ├── README.md                  # Secrets management documentation
│   ├── db_user.txt.example        # Database user example
│   └── db_password.txt.example    # Database password example
├── backups/                       # Database backup storage
├── docker-compose.yml             # Development configuration
├── docker-compose.staging.yml     # Staging configuration
├── docker-compose.prod.yml        # Production configuration
├── .env.example                   # Environment variables template
├── .env.dev                       # Development environment
├── .env.staging                   # Staging environment
├── .env.prod                      # Production environment
├── .gitignore                     # Git ignore rules
└── README.md                      # This file
```

## Features

### Docker Optimization
- **Multi-stage builds** for minimal image sizes
- **Layer caching** with dependencies installed first
- **Non-root users** for security (appuser)
- **Alpine-based images** where possible

### Networking
- **Custom bridge networks** for service isolation
  - `frontend-net`: Frontend + Nginx
  - `backend-net`: Backend + Nginx + Redis
  - `db-net`: Database + Backend (internal only in production)
- **Service discovery** via container names

### Data Persistence
- **Named volumes** for PostgreSQL and Redis
- **Bind mounts** for development hot reload
- **Backup strategy** with automated scripts

### Health Monitoring
- Health checks for all services
- Dependency conditions (wait for healthy status)
- Proper timeout and retry configurations

### Resource Management
- CPU and memory limits per service
- Resource reservations for guaranteed resources
- Restart policies (unless-stopped/always)

### Environment Management
- Separate configurations for dev/staging/prod
- Environment-specific resource limits
- Secrets management for production

## Quick Start

### Prerequisites
- Docker Engine 20.10+
- Docker Compose 2.0+
- Git

### Development Environment

```bash
# Clone the repository
git clone <repository-url>
cd multi-tier-docker-orchestration

# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Check service health
docker-compose ps

# Access the application
# Frontend: http://localhost
# Backend API: http://localhost/api
# Health check: http://localhost/api/health
```

### Staging Environment

```bash
# Copy environment file
cp .env.staging .env

# Start staging stack
docker-compose -f docker-compose.staging.yml up -d

# View logs
docker-compose -f docker-compose.staging.yml logs -f
```

### Production Environment

```bash
# Set up secrets
cd secrets
cp db_user.txt.example db_user.txt
cp db_password.txt.example db_password.txt
# Edit files with actual production values
chmod 600 *.txt

# Copy environment file
cd ..
cp .env.prod .env

# Start production stack
docker-compose -f docker-compose.prod.yml up -d
```

## Building Images

```bash
# Build all images
docker-compose build

# Build specific service
docker-compose build backend

# Build without cache
docker-compose build --no-cache

# Build for production
docker-compose -f docker-compose.prod.yml build
```

## Database Management

### Backup Database

```bash
# Run backup script
./scripts/backup-db.sh

# Backups are stored in ./backups/ directory
# Automatically compressed with gzip
# Keeps last 7 backups
```

### Restore Database

```bash
# Restore from backup file
./scripts/restore-db.sh ./backups/backup_appdb_20260128_080000.sql.gz
```

## Service Details

### Frontend (React)
- **Port**: 3000 (internal), 80 (via nginx)
- **Features**:
  - Item management UI
  - Real-time health status
  - Responsive design
- **Build**: Multi-stage with Node.js builder + Nginx runtime
- **Health**: HTTP check on /health endpoint

### Backend (Flask API)
- **Port**: 5000 (internal only)
- **Endpoints**:
  - `GET /api/health` - Health check
  - `GET /api/items` - List all items (cached)
  - `POST /api/items` - Create item
  - `GET /api/items/<id>` - Get single item
  - `PUT /api/items/<id>` - Update item
  - `DELETE /api/items/<id>` - Delete item
- **Features**:
  - PostgreSQL integration
  - Redis caching
  - CORS enabled
- **Health**: HTTP check on /api/health endpoint

### Nginx (Reverse Proxy)
- **Port**: 80 (HTTP), 443 (HTTPS in production)
- **Routes**:
  - `/` → Frontend
  - `/api/*` → Backend
- **Features**:
  - Gzip compression
  - Security headers
  - Request buffering
  - WebSocket support

### PostgreSQL Database
- **Port**: 5432 (internal only)
- **Database**: appdb (configurable)
- **Features**:
  - Persistent storage with named volume
  - Automated backups
  - Health monitoring with pg_isready

### Redis Cache
- **Port**: 6379 (internal only)
- **Features**:
  - In-memory caching
  - Persistent storage (AOF)
  - LRU eviction policy
  - Memory limits

## Environment Variables

### Development (.env.dev)
- Debug mode enabled
- Bind mounts for hot reload
- Minimal resource limits
- Direct port access

### Staging (.env.staging)
- Production builds
- No bind mounts
- Moderate resource limits
- JSON file logging

### Production (.env.prod)
- Strict security settings
- Docker secrets for credentials
- Full resource limits
- Service replicas
- Extended logging

## Network Isolation

```
                  Internet
                      │
                  ┌───▼───┐
                  │ Nginx │
                  └───┬───┘
                      │
        ┌─────────────┼─────────────┐
        │ frontend-net│ backend-net │
        │             │             │
    ┌───▼───┐     ┌──▼──┐     ┌────▼────┐
    │Frontend│     │Backend│   │  Redis  │
    └───────┘     └──┬──┘     └─────────┘
                     │
                 ┌───▼───┐ db-net
                 │  DB   │ (internal)
                 └───────┘
```

## Resource Limits

### Development
- Minimal limits for flexibility
- Focus on functionality over efficiency

### Staging
| Service  | CPU Limit | Memory Limit |
|----------|-----------|--------------|
| Nginx    | 0.5       | 128M         |
| Frontend | 0.5       | 256M         |
| Backend  | 1.0       | 512M         |
| Database | 1.0       | 512M         |
| Redis    | 0.5       | 128M         |

### Production
| Service  | CPU Limit | Memory Limit | Replicas |
|----------|-----------|--------------|----------|
| Nginx    | 1.0       | 256M         | 1        |
| Frontend | 0.5       | 256M         | 2        |
| Backend  | 2.0       | 1G           | 2        |
| Database | 2.0       | 1G           | 1        |
| Redis    | 1.0       | 512M         | 1        |

## Troubleshooting

### Check Service Status
```bash
docker-compose ps
docker-compose logs <service-name>
```

### Restart Services
```bash
docker-compose restart <service-name>
docker-compose down && docker-compose up -d
```

### Database Connection Issues
```bash
# Check database health
docker-compose exec db pg_isready -U postgres

# Connect to database
docker-compose exec db psql -U postgres -d appdb
```

### Clear Volumes and Rebuild
```bash
docker-compose down -v
docker-compose build --no-cache
docker-compose up -d
```

## Security Best Practices

1. **Secrets Management**: Use Docker secrets in production
2. **Non-root Users**: All services run as non-root users
3. **Network Isolation**: Database on internal network
4. **Resource Limits**: Prevent resource exhaustion
5. **Security Headers**: Nginx configured with security headers
6. **Environment Variables**: Never commit secrets to git

## Performance Optimization

1. **Multi-stage Builds**: Minimal production images
2. **Layer Caching**: Dependencies installed before code
3. **Redis Caching**: API responses cached for 5-10 minutes
4. **Gzip Compression**: Enabled on Nginx
5. **Connection Pooling**: PostgreSQL connection management
6. **Health Checks**: Fast failure detection

## Monitoring and Logging

### View Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend

# Last 100 lines
docker-compose logs --tail=100
```

### Log Configuration
- Development: Console output
- Staging: JSON file (10MB, 3 files)
- Production: JSON file (50MB, 10 files)

## Testing

```bash
# Health check
curl http://localhost/api/health

# Create item
curl -X POST http://localhost/api/items \
  -H "Content-Type: application/json" \
  -d '{"name":"Test Item","description":"Test"}'

# Get items
curl http://localhost/api/items

# Test frontend
open http://localhost
```

## Assignment Requirements Checklist

- [x] Multi-tier application stack (Frontend, Backend, Database, Cache, Proxy)
- [x] Multi-stage Dockerfiles with optimization
- [x] Non-root users in containers
- [x] Layer caching optimization
- [x] Minimal image sizes (Alpine base images)
- [x] docker-compose.yml with all services
- [x] Custom bridge networks (frontend-net, backend-net, db-net)
- [x] Health checks for all services
- [x] Resource limits (CPU and memory)
- [x] Named volumes for database persistence
- [x] Bind mounts for development
- [x] Backup and restore scripts
- [x] Separate compose files (dev/staging/prod)
- [x] Environment files (.env.*)
- [x] Secrets management (Docker secrets)
- [x] Service discovery by container name
- [x] Proper port mapping
- [x] Logging configuration
- [x] Container health monitoring
- [x] Complete documentation with comments

## License

This project is for educational purposes as part of Assignment 6: Container Orchestration with Docker Compose.

## Author

Assignment 6 Submission - Multi-Tier Docker Orchestration
