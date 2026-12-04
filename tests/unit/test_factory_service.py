"""Unit tests for Smart Factory services and simulation state."""

import pytest

from app.database import SimulatedDatabaseError
from app.models import JobStatus, MachineStatus
from app.services import (
    complete_production_run,
    create_job,
    get_machine,
    list_machines,
    recover_all_machines,
    seed_machines,
    trigger_machine_failures,
)
from app.simulation import sim_state


def test_seed_machines_creates_expected_count(db_session) -> None:
    machines = list_machines(db_session)
    assert len(machines) >= 10
    assert machines[0].machine_id == "M001"
    assert machines[0].line_name == "LINE-A"
    assert seed_machines(db_session, 10) == 0


def test_create_job_assigns_idle_machine(db_session) -> None:
    job = create_job(db_session, product_code="PROD-42")
    assert job.job_id.startswith("JOB-")
    assert job.product_code == "PROD-42"
    assert job.status == JobStatus.ASSIGNED.value
    assert job.machine_id is not None

    machine = get_machine(db_session, job.machine_id)
    assert machine is not None
    assert machine.status == MachineStatus.RUNNING.value
    assert machine.current_job == job.job_id


def test_complete_production_run_success_releases_machine(db_session) -> None:
    job = create_job(db_session, product_code="PROD-99")
    machine_id = job.machine_id
    assert machine_id is not None

    completed = complete_production_run(db_session, job.job_id, passed=True)
    assert completed is not None
    assert completed.status == JobStatus.COMPLETED.value
    assert completed.completed_at is not None

    machine = get_machine(db_session, machine_id)
    assert machine is not None
    assert machine.status == MachineStatus.IDLE.value
    assert machine.jobs_completed == 1


def test_complete_production_run_defect_marks_machine_failed(db_session) -> None:
    job = create_job(db_session, product_code="PROD-77")
    machine_id = job.machine_id

    failed = complete_production_run(db_session, job.job_id, passed=False)
    assert failed is not None
    assert failed.status == JobStatus.DEFECTIVE.value

    machine = get_machine(db_session, machine_id)
    assert machine is not None
    assert machine.status == MachineStatus.FAILED.value


def test_trigger_and_recover_machine_failures(db_session) -> None:
    affected = trigger_machine_failures(db_session, fail_count=5)
    assert affected == 5

    recovered = recover_all_machines(db_session)
    assert recovered == 5


def test_database_failure_mode_raises_simulated_error(db_session) -> None:
    sim_state.set_mode("database_failure")
    with pytest.raises(SimulatedDatabaseError):
        create_job(db_session, product_code="PROD-ERR")
