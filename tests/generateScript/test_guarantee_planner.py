from collections import Counter
from pathlib import Path
import sys

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from miletalk.evaluation.workload_build.scheduler import (
    GuaranteePackageSpec,
    GuaranteePlanner,
    GuaranteePlanningError,
)


def test_guarantee_planner_builds_feasible_reservations_for_production_like_budget():
    planner = GuaranteePlanner(total_slots=20, occupied_slots={1})
    specs = [
        GuaranteePackageSpec("memory", count=5, cost=2, release=2, deadline=10, template_mode="lean"),
        GuaranteePackageSpec("avoidance", count=1, cost=1, release=6, deadline=14, template_mode="lean"),
        GuaranteePackageSpec("preference_reasoning", count=1, cost=3, release=6, deadline=14, template_mode="lean"),
        GuaranteePackageSpec("navigation", count=1, cost=1, release=8, deadline=16, template_mode="lean"),
    ]

    reservations = planner.plan(specs)

    counts = Counter(r.type_name for r in reservations)
    assert counts == {
        "memory": 5,
        "avoidance": 1,
        "preference_reasoning": 1,
        "navigation": 1,
    }

    occupied = {1}
    for reservation in reservations:
        assert reservation.start_slot >= reservation.release
        assert reservation.start_slot <= reservation.deadline
        assert reservation.end_slot - reservation.start_slot + 1 == reservation.cost
        for slot in range(reservation.start_slot, reservation.end_slot + 1):
            assert slot not in occupied
            occupied.add(slot)

    assert max(occupied) <= 20


def test_guarantee_planner_raises_when_deadline_window_is_infeasible():
    planner = GuaranteePlanner(total_slots=10, occupied_slots={1})
    specs = [
        GuaranteePackageSpec("memory", count=5, cost=2, release=2, deadline=5, template_mode="lean"),
    ]

    with pytest.raises(GuaranteePlanningError):
        planner.plan(specs)
