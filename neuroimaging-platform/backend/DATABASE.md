# Database Setup Guide

## Overview

This document provides instructions for setting up the PostgreSQL database for the NeuroImaging Platform.

## Prerequisites

- PostgreSQL 14 or higher
- Python 3.11+
- pip or conda

## Installation Steps

### 1. Install PostgreSQL

#### Windows
Download and install from: https://www.postgresql.org/download/windows/

#### Linux (Ubuntu/Debian)
```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

#### macOS
```bash
brew install postgresql
brew services start postgresql
```

### 2. Create Database and User

Connect to PostgreSQL as the default user:

```bash
sudo -u postgres psql
```

Create database and user:

```sql
CREATE DATABASE neuroimaging;
CREATE USER neuroimaging_user WITH PASSWORD 'your_secure_password';
GRANT ALL PRIVILEGES ON DATABASE neuroimaging TO neuroimaging_user;
\q
```

### 3. Configure Database Connection

Create a `.env` file in the backend directory:

```bash
cp .env.example .env
```

Edit the `.env` file with your database credentials:

```env
DATABASE_URL=postgresql+asyncpg://neuroimaging_user:your_secure_password@localhost:5432/neuroimaging
DATABASE_ASYNC_URL=postgresql+asyncpg://neuroimaging_user:your_secure_password@localhost:5432/neuroimaging
```

### 4. Run Migrations

Navigate to the backend directory:

```bash
cd backend
```

Create Alembic migration environment:

```bash
alembic init alembic
alembic revision --autogenerate -m "Initial migration"
alembic upgrade head
```

### 5. Verify Database Connection

Test the connection:

```bash
python -c "from app.database.engine import engine; from sqlalchemy import text; connection = engine.connect(); print('Connection successful!'); connection.close()"
```

## Database Schema

The database consists of the following tables:

### Users Table
- **id**: Primary key
- **username**: Unique username
- **email**: Unique email address
- **hashed_password**: Bcrypt hashed password
- **full_name**: User's full name
- **role**: User role (ADMIN, DOCTOR, TECHNICIAN)
- **is_active**: Account status
- **is_superuser**: Superuser flag

### Studies Table
- **id**: Primary key
- **name**: Study name
- **description**: Study description
- **status**: Study status (PLANNING, ACTIVE, COMPLETED, ARCHIVED)
- **user_id**: Foreign key to users table
- **created_at**: Creation timestamp
- **updated_at**: Last update timestamp

### Processing Jobs Table
- **id**: Primary key
- **study_id**: Foreign key to studies table
- **algorithm**: Processing algorithm (SEGMENTATION, NORMALIZATION, etc.)
- **status**: Job status (PENDING, RUNNING, COMPLETED, FAILED, CANCELLED)
- **input_file**: Input file path
- **output_file**: Output file path
- **parameters**: JSON parameters
- **result_url**: Result URL
- **error_message**: Error message if failed
- **timestamps**: Created, started, completed timestamps

### Audit Logs Table
- **id**: Primary key
- **user_id**: Foreign key to users table
- **action**: Action performed
- **entity_type**: Entity type affected
- **entity_id**: Entity ID affected
- **changes**: JSON changes made
- **ip_address**: IP address of the action
- **user_agent**: User agent string
- **created_at**: Timestamp

## Environment Variables

### Required Variables

| Variable | Description | Example |
|----------|-------------|---------|
| DATABASE_URL | Database connection URL | postgresql+asyncpg://user:pass@localhost:5432/db |
| DATABASE_ASYNC_URL | Async database connection URL | Same as DATABASE_URL |
| REDIS_URL | Redis connection URL | redis://localhost:6379/0 |
| SECRET_KEY | JWT secret key | YourSecureKey123 |
| DEBUG | Debug mode (true/false) | true |

### Optional Variables

| Variable | Description | Default |
|----------|-------------|---------|
| CORS_ORIGINS | Allowed CORS origins | http://localhost:3000 |
| ENVIRONMENT | Environment name | development |

## Security Considerations

1. **Change Default Password**: Always change the default password for the database user.
2. **Use Strong Passwords**: Use at least 12 characters with mixed case, numbers, and symbols.
3. **Environment Variables**: Never commit `.env` files to version control.
4. **Secret Key**: Use a strong, randomly generated secret key for JWT tokens.
5. **Database User**: Use a dedicated database user with minimal privileges.

## Troubleshooting

### Connection Refused
- Ensure PostgreSQL is running: `sudo systemctl status postgresql`
- Check if port 5432 is listening: `netstat -an | grep 5432`

### Permission Denied
- Grant privileges to the user: `GRANT ALL PRIVILEGES ON DATABASE neuroimaging TO neuroimaging_user;`

### Migration Errors
- Check Alembic configuration: `cat alembic.ini`
- Verify database connection: `alembic current`

### Memory Issues
- Increase PostgreSQL shared buffers in `postgresql.conf`
- Monitor memory usage: `pg_stat_activity`

## Backup and Restore

### Backup Database
```bash
pg_dump -U neuroimaging_user -d neuroimaging > backup.sql
```

### Restore Database
```bash
psql -U neuroimaging_user -d neuroimaging < backup.sql
```

### Automated Backup (cron)
Add to crontab:
```bash
0 2 * * * pg_dump -U neuroimaging_user -d neuroimaging > /backup/neuroimaging_$(date +\%Y\%m\%d).sql
```

## Monitoring

### Check Database Status
```sql
SELECT state, pg_postmaster_child_pid, backend_count, xact_start, query FROM pg_stat_activity;
```

### Monitor Slow Queries
```sql
SELECT query, calls, total_time, mean_time FROM pg_stat_statements ORDER BY mean_time DESC LIMIT 10;
```

## Next Steps

1. Configure Redis for Celery
2. Set up file storage (local or S3)
3. Implement API endpoints
4. Run tests
5. Deploy to production

## Support

For issues or questions:
- Check the INSTALL.md file
- Review the README.md in the project root
- Contact the development team
