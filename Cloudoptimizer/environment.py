from __future__ import annotations

import random
from copy import deepcopy
from typing import Any, Dict, List, Optional, Tuple

from openenv.core.env_server import Environment, create_fastapi_app, Action, Observation, State

from models import CloudResource, NoOp, ResizeInstance, StopInstance


INSTANCE_COSTS: Dict[str, float] = {
    "t3.micro": 10.0,
    "t3.small": 18.0,
    "t3.medium": 32.0,
    "t3.large": 64.0,
}


class CloudOptimizerEnv(Environment):
    def __init__(self, seed: Optional[int] = None) -> None:
        self._rng = random.Random(seed)
        self._state: Dict[str, Any] = {}
        self.reset()

    @property
    def state(self) -> State:
        return deepcopy(self._state)

    def reset(self, seed: Optional[int] = None, options: Optional[Dict[str, Any]] = None) -> Observation:
        if seed is not None:
            self._rng.seed(seed)
        resources: List[CloudResource] = []
        instance_types = list(INSTANCE_COSTS.keys())
        type_weights = [0.25, 0.25, 0.3, 0.2]

        for i in range(1, 16):
            itype = self._rng.choices(instance_types, weights=type_weights, k=1)[0]
            cpu_util = round(self._rng.uniform(0.1, 95.0), 2)
            ram_util = round(max(cpu_util - self._rng.uniform(-20, 25), 1.0), 2)
            ram_util = min(ram_util, 99.0)
            resources.append(
                CloudResource(
                    id=f"srv-{i:03}",
                    type=itype,
                    cost=INSTANCE_COSTS[itype],
                    cpu_util=cpu_util,
                    ram_util=ram_util,
                    is_running=True,
                )
            )

        self._state = {
            "resources": [r.model_dump() for r in resources],
            "total_monthly_cost": round(sum(r.cost for r in resources), 2),
            "performance_score": self._calc_performance(resources),
            "step_count": 0,
            "last_action": {"action_type": "reset"},
        }
        return deepcopy(self._state)

    def step(self, action: Action) -> Tuple[Observation, float, bool, Dict[str, Any]]:
        resources = [CloudResource(**r) for r in self._state["resources"]]
        outage_penalty = 0.0
        right_size_bonus = 0.0
        task_signals = {"task_1": False, "task_2": False, "task_3": False}

        action_obj = self._parse_action(action)

        if isinstance(action_obj, StopInstance):
            target = self._find_resource(resources, action_obj.id)
            if target and target.is_running:
                if target.cpu_util > 80.0:
                    outage_penalty -= 0.5
                if target.cpu_util < 1.0:
                    task_signals["task_1"] = True
                target.is_running = False
                target.cost = 0.0
                target.cpu_util = 0.0
                target.ram_util = 0.0

        elif isinstance(action_obj, ResizeInstance):
            target = self._find_resource(resources, action_obj.id)
            if target and target.is_running and action_obj.new_type in INSTANCE_COSTS:
                old_type = target.type
                target.type = action_obj.new_type
                target.cost = INSTANCE_COSTS[action_obj.new_type]
                if old_type == "t3.large" and action_obj.new_type == "t3.micro" and target.cpu_util < 20.0:
                    task_signals["task_2"] = True
                    right_size_bonus += 0.2

        elif isinstance(action_obj, NoOp):
            pass

        total_cost = round(sum(r.cost for r in resources if r.is_running), 2)
        performance = self._calc_performance(resources)
        reward = self._calculate_reward(performance=performance, cost=total_cost)
        reward += right_size_bonus + outage_penalty
        reward = round(reward, 6)

        task_signals["task_3"] = performance > 0.8 and total_cost < 500.0

        self._state = {
            "resources": [r.model_dump() for r in resources],
            "total_monthly_cost": total_cost,
            "performance_score": round(performance, 4),
            "step_count": self._state["step_count"] + 1,
            "last_action": action_obj.model_dump(),
        }

        done = self._state["step_count"] >= 50
        info = {
            "task_signals": task_signals,
            "right_size_bonus": right_size_bonus,
            "outage_penalty": outage_penalty,
        }
        return deepcopy(self._state), reward, done, info

    def _parse_action(self, action: Any) -> StopInstance | ResizeInstance | NoOp:
        if isinstance(action, dict):
            payload = action
        elif hasattr(action, "model_dump"):
            payload = action.model_dump()
        elif action is None:
            payload = {}
        else:
            payload = {}

        action_type = payload.get("action_type", "noop")
        if action_type == "stop":
            return StopInstance(**payload)
        if action_type == "resize":
            return ResizeInstance(**payload)
        return NoOp()

    def _find_resource(self, resources: List[CloudResource], resource_id: str) -> Optional[CloudResource]:
        for resource in resources:
            if resource.id == resource_id:
                return resource
        return None

    def _calc_performance(self, resources: List[CloudResource]) -> float:
        running = [r for r in resources if r.is_running]
        if not running:
            return 0.0

        # Compute a normalized score where 1.0 means healthy utilization.
        score_sum = 0.0
        for r in running:
            util_gap = abs(55.0 - r.cpu_util)
            score = max(0.0, 1.0 - (util_gap / 100.0))
            score_sum += score
        return score_sum / len(running)

    def _calculate_reward(self, performance: float, cost: float) -> float:
        safe_cost = max(cost, 1.0)
        return performance / safe_cost
