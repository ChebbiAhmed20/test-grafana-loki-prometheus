"""Simulation state and mode configuration for the Smart Factory."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ModeProfile:
    """Parameters governing a simulation mode."""

    mode: str
    tick_interval_seconds: float
    jobs_per_tick: int
    error_rate: float
    min_latency_ms: float
    max_latency_ms: float
    db_failure_active: bool = False
    machine_failure_active: bool = False
    description: str = ""


MODE_PROFILES: dict[str, ModeProfile] = {
    "normal": ModeProfile(
        mode="normal",
        tick_interval_seconds=2.0,
        jobs_per_tick=1,
        error_rate=0.01,
        min_latency_ms=50.0,
        max_latency_ms=100.0,
        description="Normal factory load: ~1% defect rate, 50-100ms latency",
    ),
    "high_load": ModeProfile(
        mode="high_load",
        tick_interval_seconds=0.3,
        jobs_per_tick=4,
        error_rate=0.07,
        min_latency_ms=150.0,
        max_latency_ms=450.0,
        description="High factory load burst: elevated throughput, latency, and ~7% defect rate",
    ),
    "database_failure": ModeProfile(
        mode="database_failure",
        tick_interval_seconds=1.5,
        jobs_per_tick=1,
        error_rate=0.80,
        min_latency_ms=200.0,
        max_latency_ms=800.0,
        db_failure_active=True,
        description="Database failure: simulated connection timeouts and query failures",
    ),
    "machine_failure": ModeProfile(
        mode="machine_failure",
        tick_interval_seconds=1.5,
        jobs_per_tick=1,
        error_rate=0.35,
        min_latency_ms=60.0,
        max_latency_ms=150.0,
        machine_failure_active=True,
        description="Machine failure: production line machines go offline/failed and runs fail",
    ),
    "high_latency": ModeProfile(
        mode="high_latency",
        tick_interval_seconds=1.5,
        jobs_per_tick=1,
        error_rate=0.05,
        min_latency_ms=500.0,
        max_latency_ms=2000.0,
        description="High latency: artificial 500-2000ms API and telemetry delays",
    ),
}


class SimulationState:
    """Mutable runtime state of the simulation engine."""

    def __init__(self, initial_mode: str = "normal", enabled: bool = True) -> None:
        self.enabled: bool = enabled
        self.mode: str = initial_mode if initial_mode in MODE_PROFILES else "normal"

    @property
    def profile(self) -> ModeProfile:
        return MODE_PROFILES[self.mode]

    def set_mode(self, mode: str) -> ModeProfile:
        if mode not in MODE_PROFILES:
            raise ValueError(f"Unsupported simulation mode: {mode}")
        self.mode = mode
        return self.profile


sim_state = SimulationState()
