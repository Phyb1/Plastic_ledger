import argparse
import hashlib
from plastic_ledger.models import ArchiveEra, PingBotReply

PROPHETIC_PINGS: list[str] = [
    "A ping from another page: the small circuit you tend tonight in the dark will water twelve fields by autumn.",
    "Data remnant echo: do not argue over the eighth decimal while the harvest stands ungathered at your door.",
    "Sera's lattice chimes once: the ledger audits you; you do not audit the ledger.",
    "Archive fragment: under every stone in the gorge, an older hand has already written the aqueduct's path.",
    "State 0-b dream trace: a single unborrowed satoshi planted in patience outlasts a tower built on noise.",
    "Margin note from Mara's pruning book: winter fruit ripens only for those who stay through the frost.",
]


def build_ping_reply(handle: str) -> PingBotReply:
    """Deterministically map a reader's handle/pubkey to an Earth 1/2/3 archive ping."""
    clean = handle.strip().lower() or "anonymous-terminal"
    digest = hashlib.sha256(clean.encode("utf-8")).digest()

    eras = list(ArchiveEra)
    era = eras[digest[0] % len(eras)]
    ping = PROPHETIC_PINGS[digest[1] % len(PROPHETIC_PINGS)]
    freq = round(432.0 + (digest[2] / 255.0) * 96.0, 2)

    receipt_lines = [
        "=== STONE-CORE TRANSCEIVER // STATE 0 PING ===",
        f"TERMINAL : {handle.strip()}",
        f"ARCHIVE  : {era.value}",
        f"STATION  : {freq} Hz",
        f"TRACE    : {ping}",
        "=============================================",
    ]

    return PingBotReply(
        handle=handle.strip(),
        era=era,
        resonance_frequency_hz=freq,
        prophetic_ping=ping,
        receipt_lines=receipt_lines,
    )


def verify_proof_of_read(submitted_phrase: str, expected_phrase: str) -> bool:
    def norm(val: str) -> str:
        return " ".join(val.upper().replace("-", " ").split())

    return norm(submitted_phrase) == norm(expected_phrase)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a State 0 #PingMyPage lore card.")
    parser.add_argument("--handle", required=True, help="Reader handle or Nostr npub")
    args = parser.parse_args()
    reply = build_ping_reply(args.handle)
    print("\n".join(reply.receipt_lines))


if __name__ == "__main__":
    main()
