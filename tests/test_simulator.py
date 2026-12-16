from plastic_ledger.models import SimulationInput, StateOneCircle
from plastic_ledger.simulator import evaluate_terminal_state


def test_sovereign_surplus_with_21_day_circuit():
    res = evaluate_terminal_state(
        SimulationInput(
            focused_hours=6.0,
            drift_hours=1.0,
            savings_sats=340,
            debt_credits=200,
            lock_days=21,
            ledger_trap_mode=False,
        )
    )
    assert res.state_circle == StateOneCircle.AWAKE_AND_SEEING
    assert res.sovereignty_score >= 70
    assert "8x8 = 64" in res.growth_ladder_stage


def test_ledger_trap_mode_drains_focus():
    res = evaluate_terminal_state(
        SimulationInput(
            focused_hours=4.0,
            drift_hours=2.0,
            savings_sats=340,
            debt_credits=5000,
            lock_days=0,
            ledger_trap_mode=True,
        )
    )
    assert res.state_circle == StateOneCircle.WAKING_DREAM
    assert "Ledger Trap" in res.verdict_title


def test_living_corpse_high_drift_high_debt():
    res = evaluate_terminal_state(
        SimulationInput(
            focused_hours=0.5,
            drift_hours=9.0,
            savings_sats=0,
            debt_credits=42000,
            lock_days=0,
        )
    )
    assert res.state_circle == StateOneCircle.LIVING_CORPSE
