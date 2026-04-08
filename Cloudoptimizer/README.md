---
sdk: docker
app_port: 8000
---

# CloudOptimizer FinOps Environment

CloudOptimizer is an OpenEnv-compatible environment that simulates cloud cost optimization decisions over a 15-instance cluster.

## Features

- OpenEnv server integration via `create_fastapi_app(...)`.
- Three difficulty tiers:
  - Easy: shut down underutilized instances (`cpu_util < 1%`).
  - Medium: right-size `t3.large` to `t3.micro` when `cpu_util < 20%`.
  - Hard: keep `performance_score > 0.8` while `total_monthly_cost < 500`.
- Reward function:
  - `reward = performance / cost`
  - `+0.2` per successful right-size action
  - `-0.5` outage penalty when stopping high-load instances (`cpu_util > 80%`)

## Local Run

```bash
pip install -r requirements.txt || pip install git+https://github.com/meta-pytorch/OpenEnv.git
uvicorn server:app --host 0.0.0.0 --port 8000
```

## Docker Run

```bash
docker build -t cloudoptimizer .
docker run --rm -p 8000:8000 cloudoptimizer
```

## Launch on GitHub

1. Create an empty GitHub repository (for example: `cloudoptimizer-openenv`).
2. From this project folder, run:

```bash
git init
git add .
git commit -m "Initial CloudOptimizer OpenEnv environment"
git branch -M main
git remote add origin https://github.com/<your-username>/<your-repo>.git
git push -u origin main
```

3. CI runs automatically via `.github/workflows/ci.yml` on push and pull requests.

### Recommended GitHub launch checklist

1. Push this folder to a dedicated GitHub repository.
2. In GitHub, confirm the Actions tab shows successful runs for `ci`.
3. Optional: protect `main` and require CI checks before merge.

## Launch on Hugging Face Spaces (Docker SDK)

This project is already prepared for Spaces with Docker:
- `README.md` YAML header includes:
  - `sdk: docker`
  - `app_port: 8000`
- `Dockerfile` starts the app with Uvicorn on port `8000`.

### Option A: Create Space from the web UI

1. Go to [Hugging Face Spaces](https://huggingface.co/spaces) and click **Create new Space**.
2. Choose **Docker** as SDK.
3. Set the Space visibility (public/private), then create it.
4. Push this project to the Space git remote.

### Option B: Create and push using CLI

```bash
pip install -U "huggingface_hub[cli]"
huggingface-cli login
huggingface-cli repo create <space-name> --type space --space_sdk docker
git remote add hf https://huggingface.co/spaces/<your-username>/<space-name>
git push hf main
```

After push, Hugging Face builds the Docker image and launches the app automatically.

### Option C: Auto-deploy from GitHub Actions (recommended)

This repo includes `.github/workflows/publish-hf-space.yml` to publish to a Hugging Face Space on demand.

1. In GitHub repository settings, add secret:
   - `HF_TOKEN`: your Hugging Face user access token with write access to the target Space.
2. In GitHub Actions, run **publish-hf-space** workflow manually.
3. Provide input:
   - `hf_space_repo`: `<your-username>/<space-name>`
4. Workflow syncs repository contents (excluding `.git` and `.github`) to the Space and pushes.
