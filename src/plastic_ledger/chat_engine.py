from plastic_ledger.models import ChatRequest, ChatResponse

SERA_LEXICON: dict[str, str] = {
    "state 0": (
        "State 0 is offline rest, like logging out of a workstation for the night. "
        "0-a is light sleep, 0-b is deep healing rest where visions ping, and 0-c is unmounting from the body."
    ),
    "state 1": (
        "State 1 is awake uptime. You can be awake and seeing—like Mara tending her trees—or awake "
        "but blind, staring at a screen while your life drifts past."
    ),
    "eternity": (
        "Think of an Eternity Lock like planting a walnut tree for a grandchild or sealing a jar of seed grain. "
        "You lock a satoshi for a chosen span—twenty-one days or a thousand years—to prove a promise."
    ),
    "8^8": (
        "One seed becomes a plant, the plant a field, the field a forest: 1, then 8+8, then 8x8, up to 8^8. "
        "Small faithful work multiplies quietly."
    ),
    "satoshi": (
        "In the old archive people thought a satoshi was just a tiny fraction of a coin. "
        "After 2200 we read the deeper layer: each unit carries the memory of every hand that held it."
    ),
    "babel": (
        "A tower built on pride fractures because nobody listens. A tower built on shared care and clear "
        "speech—like twelve valley farms sharing one water ledger—stands."
    ),
}


def generate_terminal_reply(req: ChatRequest) -> ChatResponse:
    """Return an in-universe response in either Sera mode or Brask/Ledger Trap mode."""
    normalized = req.message.lower().strip()

    if req.mode == "brask":
        return ChatResponse(
            speaker="Lorcan Brask (interrupted by Sera)",
            reply=(
                "BRASK: Why wait for autumn harvests when our four-hour liquidity pool yields 7% before sundown? "
                "Just pledge your cold-storage key—\n"
                "SERA [quartz chime]: Caution. Brask's wagon is all loud leaves and zero fruit. "
                "Leverage turns an execution gap into an overdraft. Keep your key in your own pocket."
            ),
            interrupted_by_sera=True,
        )

    for keyword, explanation in SERA_LEXICON.items():
        if keyword in normalized:
            return ChatResponse(speaker="Sera", reply=explanation, interrupted_by_sera=False)

    return ChatResponse(
        speaker="Sera",
        reply=(
            "Let me say that simply, the way Mara explains it in the bakehouse: "
            "watch where your attention goes today. Ask me about 'State 0', 'State 1', 'Eternity Lock', "
            "'8^8', 'satoshi', or 'Babel' to inspect a specific thread."
        ),
        interrupted_by_sera=False,
    )
