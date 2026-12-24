from plastic_ledger.models import SimulationInput, SimulationResult, StateOneCircle

CORE_MAXIM = "The ledger audits you; you don't audit the ledger."


def _classify_growth_ladder(lock_days: int) -> str:
    if lock_days <= 0:
        return "1 (Unplanted Seed)"
    if lock_days < 21:
        return "8+8 = 16 (First Sprout)"
    if lock_days < 365:
        return "8x8 = 64 (Tended Orchard)"
    return "8^8 = 16,777,216 (The Green World)"


def evaluate_terminal_state(payload: SimulationInput) -> SimulationResult:
    """Compute a reader's State 1 circle and Eternity Lock trajectory."""
    effective_focus = payload.focused_hours
    effective_drift = payload.drift_hours

    if payload.ledger_trap_mode:
        drained = round(effective_focus * 0.55, 2)
        effective_focus = max(0.0, effective_focus - drained)
        effective_drift = min(24.0, effective_drift + drained)

    debt_ratio = payload.debt_credits / max(1, payload.savings_sats + 100)
    lock_bonus = min(35.0, (payload.lock_days ** 0.5) * 2.2)

    raw_score = (
        (effective_focus * 12.0)
        - (effective_drift * 5.0)
        - min(40.0, debt_ratio * 12.0)
        + lock_bonus
    )
    score = max(0, min(100, round(raw_score)))

    if payload.ledger_trap_mode and effective_focus < 2.5:
        circle = StateOneCircle.WAKING_DREAM
        title = "Caught in the Ledger Trap"
        diagnosis = (
            "You are watching the decimals twitch while the harvest passes outside. "
            "Step away from Tina's four-hour slate and lock one small, honest task."
        )
    elif score >= 70 and effective_focus >= 4.0:
        circle = StateOneCircle.AWAKE_AND_SEEING
        title = "Sovereign Surplus"
        diagnosis = (
            "Steady uptime paired with patient commitment. Like Mara's upper-terrace orchard, "
            "your attention is planted in living soil rather than noise."
        )
    elif score >= 45:
        circle = StateOneCircle.AWAKE_BUT_BLIND
        title = "Looking Without Seeing"
        diagnosis = (
            "Your terminal is powered on, yet reactive habits absorb your margin. "
            "Try a 21-night circuit—one quiet hour each evening—to clear the execution gap."
        )
    elif effective_drift > effective_focus and score >= 20:
        circle = StateOneCircle.WAKING_DREAM
        title = "Lost in a Waking Dream"
        diagnosis = (
            "Fear or fantasy is running the station. Ground yourself in plain physical work "
            "before making any new promise on the ledger."
        )
    else:
        circle = StateOneCircle.LIVING_CORPSE
        title = "Existential Margin Call (Autopilot)"
        diagnosis = (
            "High drift and heavy debt have reduced uptime to reflex. Log off for State 0-b deep rest, "
            "then begin again with a single unborrowed satoshi."
        )

    compounded = round((payload.savings_sats + 1) * (1 + (payload.lock_days / 365.0) * 0.21), 2)

    return SimulationResult(
        state_circle=circle,
        sovereignty_score=score,
        compounded_value=compounded,
        growth_ladder_stage=_classify_growth_ladder(payload.lock_days),
        verdict_title=title,
        sera_diagnosis=diagnosis,
        maxim=CORE_MAXIM,
    )
