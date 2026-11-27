# Cloud Optimizer

A small OpenEnv-compatible Python environment for experimenting with cloud-resource optimization decisions and their cost/performance trade-offs.

The simulation models a 15-instance cluster and provides actions to stop instances, resize instances, or do nothing. It is intended for experimentation with optimization logic—not for controlling real cloud infrastructure.

## Experiment goals

- Explore resource utilization and monthly cost
- Compare stop and resize decisions
- Observe performance and outage penalties
- Experiment with reward design and decision policies

The environment documentation describes Easy, Medium, and Hard scenarios and the reward function.

## Repository layout

- `Cloudoptimizer/environment.py` — simulated environment and state transitions
- `Cloudoptimizer/models.py` — resource and action models
- `Cloudoptimizer/server.py` — FastAPI/OpenEnv server
- `Cloudoptimizer/requirements.txt` — Python dependencies
- `Cloudoptimizer/Dockerfile` — container setup

## Run it

From the project directory:

```bash
cd Cloudoptimizer
pip install -r requirements.txt
uvicorn server:app --host 127.0.0.1 --port 8000
```

Docker:

```bash
docker build -t cloudoptimizer ./Cloudoptimizer
docker run --rm -p 8000:8000 cloudoptimizer
```

See [the environment README](Cloudoptimizer/README.md) for the scenario details and deployment notes.

## Safety & scope

This repository currently models a simulated cluster. It does not authorize or perform actions against real cloud accounts. Keep cloud credentials out of source code and use isolated test accounts if extending it to real integrations.
