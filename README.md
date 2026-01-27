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

- **Frontend**: React with Nginx serving static files
- **Backend**: Python Flask REST API
- **Database**: PostgreSQL
- **Cache**: Redis
- **Reverse Proxy**: Nginx

## Project Structure

```
multi-tier-docker-orchestration/
├── frontend/           # React frontend application
├── backend/            # Flask API backend
├── nginx/              # Nginx reverse proxy configuration
├── scripts/            # Utility scripts (backup, restore)
├── docker-compose.yml  # Development configuration
├── docker-compose.staging.yml
├── docker-compose.prod.yml
└── README.md
```

## Quick Start

```bash
# Development
docker-compose up -d

# Staging
docker-compose -f docker-compose.staging.yml up -d

# Production
docker-compose -f docker-compose.prod.yml up -d
```

## Features

- Multi-stage Docker builds for optimized images
- Custom bridge networks for service isolation
- Named volumes for data persistence
- Health checks for all services
- Resource limits and restart policies
- Environment-specific configurations
- Database backup and restore scripts
