"""Deterministic bilingual English/French (EN/FR) intent and entity disambiguation engine."""

from __future__ import annotations

import unicodedata

from .schemas import BilingualResolution

_FRENCH_MARKERS = {
    "bonjour", "bonsoir", "merci", "svp", "succursale", "rendez", "vous", "proche",
    "pres", "horaire", "ouvert", "service", "voiture", "urgence", "besoin", "francais",
    "montreal", "quebec", "ou", "est", "je", "veux", "mon", "ma", "mes",
}

_ENGLISH_MARKERS = {
    "hello", "hi", "thanks", "please", "branch", "appointment", "nearest", "closest",
    "hours", "open", "service", "car", "urgent", "need", "english", "where", "is",
    "book", "schedule", "location", "near",
}

_INTENT_LEXICON: dict[str, set[str]] = {
    "find_nearest_branch": {"nearest", "closest", "branch", "location", "near", "succursale", "proche", "pres", "ou"},
    "book_appointment": {"book", "schedule", "appointment", "rendez", "reserver", "service", "entretien"},
    "check_hours": {"hours", "open", "closing", "horaire", "ouvert", "ferme"},
    "urgent_assistance": {"urgent", "emergency", "tow", "stranded", "urgence", "panne", "remorquage"},
}

_CITY_ALIASES: dict[str, str] = {
    "halifax": "Halifax",
    "dartmouth": "Dartmouth",
    "montreal": "Montreal",
    "quebec": "Quebec City",
    "ottawa": "Ottawa",
    "toronto": "Toronto",
    "moncton": "Moncton",
}


def normalize_text(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text)
    ascii_only = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    cleaned = "".join(ch if ch.isalnum() or ch.isspace() else " " for ch in ascii_only.lower())
    return " ".join(cleaned.split())


class BilingualDisambiguator:
    def resolve(self, utterance: str, fallback_language: str = "en") -> BilingualResolution:
        normalized = normalize_text(utterance)
        tokens = set(normalized.split())

        fr_hits = len(tokens & _FRENCH_MARKERS)
        en_hits = len(tokens & _ENGLISH_MARKERS)

        is_code_switched = fr_hits > 0 and en_hits > 0
        if fr_hits > en_hits:
            detected_lang = "fr"
        elif en_hits > fr_hits:
            detected_lang = "en"
        elif fr_hits > 0:
            detected_lang = "fr"
        else:
            detected_lang = fallback_language

        intent_scores = {
            intent: len(tokens & keywords)
            for intent, keywords in _INTENT_LEXICON.items()
        }
        ranked = sorted(intent_scores.items(), key=lambda kv: (-kv[1], kv[0]))
        top_intent, top_score = ranked[0]
        second_score = ranked[1][1] if len(ranked) > 1 else 0

        entities: dict[str, str] = {}
        for alias, canonical_city in _CITY_ALIASES.items():
            if alias in tokens:
                entities["city"] = canonical_city
                break

        if "francais" in tokens or "french" in tokens:
            entities["required_capability"] = "french_support"
        elif "ev" in tokens or "electrique" in tokens:
            entities["required_capability"] = "ev_service"

        if top_score == 0:
            canonical_intent = "ambiguous"
            confidence = 0.35
            needs_clarification = True
        elif top_score == second_score:
            canonical_intent = top_intent
            confidence = 0.55
            needs_clarification = True
        else:
            canonical_intent = top_intent
            confidence = min(0.97, round(0.68 + 0.1 * top_score, 3))
            needs_clarification = False

        clarification = None
        if needs_clarification:
            clarification = (
                "Souhaitez-vous trouver la succursale la plus proche ou prendre un rendez-vous?"
                if detected_lang == "fr"
                else "Would you like to find the nearest branch or schedule a service appointment?"
            )

        return BilingualResolution(
            detected_language=detected_lang,
            is_code_switched=is_code_switched,
            canonical_intent=canonical_intent,
            extracted_entities=entities,
            confidence=confidence,
            needs_clarification=needs_clarification,
            clarification_prompt=clarification,
        )
