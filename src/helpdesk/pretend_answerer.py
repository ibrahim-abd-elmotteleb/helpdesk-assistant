"""Fixed answers, so the chat page can be built before the real search exists."""

from helpdesk.contract import Answer, Question, Source


async def answer(question: Question) -> Answer:
    if "vpn" not in question.text.lower():
        return Answer(needs_human="no_answer")
    source = Source(
        number="VPN-691",
        title="VPN-691: Sign-in refused",
        quote="Remove the saved password in the VPN app: Settings, then Forget account.",
    )
    return Answer(text="Remove the saved password, then connect again.", sources=[source])
