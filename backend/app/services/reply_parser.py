"""Read Gemini's replies in Blender mode."""

from ..domain.replies import CriticReply, InitialReply, RevisionReply
from .reply_json import extract_json

REPLY_MODELS = {"initial": InitialReply, "revision": RevisionReply, "critic": CriticReply}


def parse_reply(kind: str, text: str) -> InitialReply | RevisionReply | CriticReply:
    return REPLY_MODELS[kind].model_validate(extract_json(text))
