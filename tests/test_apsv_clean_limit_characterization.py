import pytest

from experiments.apsv_01.characterize_m5_clean_recovery_limits import summarize_trial


def _frame(frame, exposure, *, event=False, phase="clean", reference=10.0, protect=False, state="NORMAL", action="HOLD"):
    return {
        "strategy": "S4",
        "frame": frame,
        "phase": phase,
        "event_active": event,
        "applied_exposure_ms": exposure,
        "reference_exposure": reference,
        "protection_active": protect,
        "tracker_state": state,
        "action": action,
    }


def _regional(frame, phase="clean", reference_mae=0.001, radiance_mae=0.01):
    return {
        "strategy": "S4",
        "frame": frame,
        "phase": phase,
        "reference_mae": reference_mae,
        "clean_radiance_reconstruction_mae": radiance_mae,
    }


def test_summarize_clean_negative_control_has_zero_exposure_variation():
    trial = {
        "trial_id": "R18_seed_42",
        "seed": 42,
        "scenario_spec": {"scenario_id": "R18", "illumination": "canonical", "total_frames": 3},
        "result": {
            "frames": [_frame(i, 10.0) for i in range(3)],
            "regional_metrics": [_regional(i) for i in range(3)],
        },
    }
    summary = summarize_trial(trial)
    assert summary["controller_exposure_total_variation_ms"] == 0.0
    assert summary["controller_max_exposure_step_ms"] == 0.0
    assert summary["controller_exposure_change_count"] == 0
    assert summary["clean_reference_mae_max"] == 0.001
    assert summary["recovery_delay_frames"] is None


def test_summarize_disturbance_recovery_trajectory():
    frames = [
        _frame(0, 10.0),
        _frame(1, 5.0, event=True, phase="disturbance", reference=10.0, protect=True, state="PROTECT", action="PROTECT"),
        _frame(2, 7.0, phase="recovery", reference=10.0, protect=True, state="RECOVERY", action="RECOVER"),
        _frame(3, 10.0, phase="recovery", reference=10.0, protect=False, state="NORMAL", action="RESTORED"),
        _frame(4, 10.0),
    ]
    regional = [
        _regional(0),
        _regional(1, phase="disturbance"),
        _regional(2, phase="recovery"),
        _regional(3, phase="recovery"),
        _regional(4),
    ]
    trial = {
        "trial_id": "R17_seed_42",
        "seed": 42,
        "scenario_spec": {"scenario_id": "R17", "illumination": "canonical", "total_frames": 5},
        "result": {"frames": frames, "regional_metrics": regional},
    }
    summary = summarize_trial(trial)
    assert summary["event_end_frame"] == 1
    assert summary["restore_frame"] == 3
    assert summary["recovery_delay_frames"] == 2
    assert summary["recovery_exposure_total_variation_ms"] == 5.0
    assert summary["recovery_max_exposure_step_ms"] == 3.0
    assert summary["recovery_overshoot_ms"] == 0.0
    assert summary["stable_hold_frames_after_restore"] == 1


def test_summarize_rejects_trial_without_reference_mae():
    trial = {
        "trial_id": "R18_seed_42",
        "seed": 42,
        "scenario_spec": {"scenario_id": "R18", "illumination": "canonical", "total_frames": 1},
        "result": {
            "frames": [_frame(0, 10.0)],
            "regional_metrics": [{"strategy": "S4", "frame": 0, "phase": "clean", "clean_radiance_reconstruction_mae": 0.01}],
        },
    }
    with pytest.raises(ValueError, match="reference_mae"):
        summarize_trial(trial)
