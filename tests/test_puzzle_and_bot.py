from plastic_ledger.ping_bot import build_ping_reply, verify_proof_of_read
from plastic_ledger.puzzle import verify_containment_sequence
from plastic_ledger.models import PuzzleSubmission


def test_five_line_equation_contains_cursed_cluster():
    submission = PuzzleSubmission(
        time_def="Lived experience adding up across rest and uptime",
        value_def="Attention and faith poured into something",
        aware_digits_def="Memory containers that remember every hand",
        dimensions_def="Layers separated by wavelength like radio stations",
        names_def="Tags we use to strip labels and see the energy",
    )
    result = verify_containment_sequence(submission)
    assert result.contained is True
    assert result.reward_code == "QUARTZ-VAULT-340"


def test_incomplete_equation_fails_containment():
    submission = PuzzleSubmission(
        time_def="Just a clock",
        value_def="Gold",
        aware_digits_def="Numbers",
        dimensions_def="Space",
        names_def="Words",
    )
    result = verify_containment_sequence(submission)
    assert result.contained is False
    assert result.reward_code is None


def test_ping_bot_is_deterministic():
    first = build_ping_reply("@mara_orchard")
    second = build_ping_reply("@mara_orchard")
    assert first == second
    assert len(first.receipt_lines) == 6


def test_proof_of_read_phrase_matching():
    assert verify_proof_of_read(
        "under every record an older hand",
        "UNDER-EVERY-RECORD-AN-OLDER-HAND",
    )
