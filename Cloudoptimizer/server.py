from __future__ import annotations

from typing import List, Union

from pydantic import BaseModel

from openenv.core.env_server import Environment, create_fastapi_app, Action, Observation, State

from environment import CloudOptimizerEnv
from models import CloudResource, NoOp, ResizeInstance, StopInstance

OpenEnvAction = Action
OpenEnvObservation = Observation
OpenEnvState = State


class MyObservation(BaseModel):
    resources: List[CloudResource]
    total_monthly_cost: float
    performance_score: float
    step_count: int
    last_action: dict


MyAction = Union[StopInstance, ResizeInstance, NoOp]


env: type[Environment] = CloudOptimizerEnv
app = create_fastapi_app(env, MyAction, MyObservation)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
