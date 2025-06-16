# SnkPk API
This is a FastAPI snack-pack/sneak-peak API for providing common API endpoints for use with multiple deployment targets. It includes:
    - Basic User authentication
    - Basic User management

### At first use:
1. Install docker, make sure it can run without root
2. Build image: `make build`
3. Bring up containers: `make up`
4. Setup the database:
    - bash to container: `make api-bash`
    - run migrations: `alembic upgrade head`
5. Setup first user:
    - bash to container: `make api-bash`
    - run script: `python scripts/create_admin.py`

### Creating db migrations:
1. Define model in `app/models.py`
2. Generate migration: `alembic revision --autogenerate`
 --- OR --
2. Generate migration: `alembic revision -m "create_some_table" --autogenerate
3. Review migration in folder: `alembic/versions/`
4. Run migration: 
    - bash to container: `make api-bash`
    - run migration: `alembic upgrade head`
