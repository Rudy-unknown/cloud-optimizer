from __future__ import annotations

from typing import List, Literal, Union

from pydantic import BaseModel, Field


class CloudResource(BaseModel):
    id: str
    type: str
    cost: float = Field(ge=0)
    cpu_util: float = Field(ge=0.0, le=100.0)
    ram_util: float = Field(ge=0.0, le=100.0)
    is_running: bool = True


class StopInstance(BaseModel):
    action_type: Literal["stop"] = "stop"
    id: str


class ResizeInstance(BaseModel):
    action_type: Literal["resize"] = "resize"
    id: str
    new_type: str


class NoOp(BaseModel):
    action_type: Literal["noop"] = "noop"


Action = Union[StopInstance, ResizeInstance, NoOp]


class Observation(BaseModel):
    resources: List[CloudResource]
    total_monthly_cost: float = Field(ge=0)
