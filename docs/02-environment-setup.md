# Development Environment Setup

## Environment used

| Tool | Version / setting |
|---|---|
| Operating system | Windows 11 |
| Python | 3.12.10 |
| Git | 2.56.1 |
| Terraform | 1.15.7 |
| Shell | PowerShell |
| Python environment | `.venv` |

## Create and activate the virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python --version
python -c "import sys; print(sys.executable)"
```

The interpreter path should point inside the project's `.venv` directory.

## Install dependencies

The `requirements.txt` file contains Flask, pytest, requests and python-dotenv. Install them with:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
pip freeze
```

Flask hosts the API, pytest runs tests, requests is available for HTTP validation, and python-dotenv loads local environment settings.

## Environment variable
Create a local `.env` with a freshly generated token:

```dotenv
SCIM_TOKEN=replace-with-a-new-random-secret
```

The value is a placeholder; do not use it as a real credential. Do not commit `.env`. Verify Git ignores it:

```powershell
git check-ignore .env
```

## Start the application

```powershell
python application/scim_server.py
```

The service loads `.env`, requires `SCIM_TOKEN` and listens on `127.0.0.1:5000`.

## Evidence
- [Development environment screenshot](../evidence/01-environment/P01-S02-Development-Environment-Setup.webp)
- [Python environment screenshot](../evidence/01-environment/PROJECT-01-STEP-01-PYTHON-ENVIRONMENT.png)

## Security
The root `.gitignore` excludes `.env`, virtual environments, Python caches, Terraform state, plan files, the `.terraform/` directory and `terraform.tfvars`. Check these rules before staging.
