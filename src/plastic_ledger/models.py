from enum import Enum
from typing import Literal
from pydantic import BaseModel, Field


class StateOneCircle(str, Enum):
    AWAKE_AND_SEEING = "Awake and Seeing"
    AWAKE_BUT_BLIND = "Awake but Blind"
    WAKING_DREAM = "Waking Dream"
    LIVING_CORPSE = "Living Corpse"


class ArchiveEra(str, Enum):
    EARTH_1 = "Earth 1 — The Founding Earth"
    EARTH_2 = "Earth 2 — The Heavy Earth"
    EARTH_3 = "Earth 3 — The Reading Earth"


class SimulationInput(BaseModel):
    focused_hours: float = Field(..., ge=0.0, le=24.0, description="Daily State 1 focused uptime hours")
    drift_hours: float = Field(..., ge=0.0, le=24.0, description="Daily waking-dream distraction hours")
    savings_sats: int = Field(..., ge=0, description="Unencumbered satoshi reserves")
    debt_credits: int = Field(..., ge=0, description="Outstanding debt burden")
    lock_days: int = Field(default=0, ge=0, le=365000, description="Eternity Lock commitment in days")
    ledger_trap_mode: bool = Field(
        default=False,
        description="Simulate decimal/price obsession draining attention",
    )


class SimulationResult(BaseModel):
    state_circle: StateOneCircle
    sovereignty_score: int
    compounded_value: float
    growth_ladder_stage: str
    verdict_title: str
    sera_diagnosis: str
    maxim: str


class ChatRequest(BaseModel):
    mode: Literal["sera", "brask"] = "sera"
    message: str = Field(..., min_length=1, max_length=500)


class ChatResponse(BaseModel):
    speaker: str
    reply: str
    interrupted_by_sera: bool = False


class PuzzleSubmission(BaseModel):
    time_def: str
    value_def: str
    aware_digits_def: str
    dimensions_def: str
    names_def: str


class PuzzleResult(BaseModel):
    contained: bool
    cluster_sats: int
    feedback: str
    reward_code: str | None = None


class InvoiceCreateRequest(BaseModel):
    reader_label: str = Field(default="Valley Terminal", max_length=80)


class InvoiceResponse(BaseModel):
    payment_hash: str
    payment_request: str
    amount_sats: int
    mock_mode: bool


class WebhookPayload(BaseModel):
    payment_hash: str
    paid: bool = True


class PingBotReply(BaseModel):
    handle: str
    era: ArchiveEra
    resonance_frequency_hz: float
    prophetic_ping: str
    receipt_lines: list[str]
