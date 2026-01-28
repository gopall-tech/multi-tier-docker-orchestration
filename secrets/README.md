# Secrets Management

This directory contains Docker secrets for production deployment.

## Setup Instructions

1. Copy the example files and remove the .example extension:
   ```bash
   cp db_user.txt.example db_user.txt
   cp db_password.txt.example db_password.txt
   ```

2. Edit each file and replace with actual production values:
   - `db_user.txt`: PostgreSQL username
   - `db_password.txt`: PostgreSQL password (use a strong password!)

3. Set proper file permissions (Linux/Mac):
   ```bash
   chmod 600 *.txt
   ```

## Important Security Notes

- Never commit actual secret files to version control
- The .gitignore is configured to ignore *.txt files in this directory
- Only .example files should be committed
- Use strong, randomly generated passwords in production
- Rotate secrets regularly
- Consider using external secret management (HashiCorp Vault, AWS Secrets Manager, etc.)

## Usage

Secrets are automatically mounted into containers via docker-compose.prod.yml:
- Backend service reads secrets to connect to database
- Database service uses secrets for initialization

## Alternative: Docker Swarm Secrets

For Docker Swarm deployments, use native Docker secrets:
```bash
echo "mypassword" | docker secret create db_password -
```
