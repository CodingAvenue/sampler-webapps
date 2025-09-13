### How to Create an Admin User

This guide will show you how to use the `create_admin_user.py` utility script to set up your first admin user. This task is performed outside of your running API and is a secure way to initialize administrative accounts.

#### Step 1: Ensure Your Containers Are Running

Make sure your Docker containers for the API and the database are up and running. If they are not, navigate to your project's root directory and run:

```bash
docker-compose up -d
```

#### Step 2: Run the Script

The script needs to be executed from within the API container to have access to the project's dependencies and environment. You can use docker-compose exec to run the command inside the running container.

Use the following command, replacing the placeholder values with your desired username, email, and password.

```bash
docker-compose exec api python utils/create_admin_user.py --username your_admin_username --email admin@example.com --password your_secure_password
```

#### Example

````bash
docker-compose exec api python create_admin_user.py --username superuser --email admin@company.com --password AdminPass123
````

After running the command, you will see a success message in your terminal, confirming that the admin user has been created in the database. You can now use these credentials to log in via the API's `/auth/login` endpoint and access the admin-only routes.

This utility is a crucial part of your application setup, allowing you to manage your initial user base securely without exposing a public-facing endpoint for it.