from __future__ import annotations

from dataclasses import dataclass


@dataclass
class SensorState:
    ewma_temp: float
    ewma_energy: float
    count: int


def update_ewma(prev: float | None, value: float, alpha: float = 0.3) -> float:
    if prev is None:
        return value
    return alpha * value + (1 - alpha) * prev


def is_overheat(temp_c: float, threshold: float = 85.0) -> bool:
    return temp_c >= threshold


def is_energy_spike(energy_kw: float, ewma_energy: float, ratio_threshold: float = 2.5) -> bool:
    if ewma_energy <= 0:
        return False
    return (energy_kw - ewma_energy) / ewma_energy >= ratio_threshold
