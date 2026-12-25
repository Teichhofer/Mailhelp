"""10.5.3 (Planung 10.5, AP 25): the mail archive searched by meaning – a local word field, no model.

A question and every mail are reduced to concepts: a word belongs to a concept when its base form or one of its
parts (a German compound such as "Klassenausflug") is in a curated German–English group of words with the same
meaning ("Ausflug", "Exkursion", "excursion", "field trip" …); any other word is its own concept by its base form.
A mail matches when it holds every concept of the word field the question names and at least half of all; the
statement shown is the sentence of the mail with the most of them, with the mail as its source.

Only mails the caller allows are searched – mailbox, period and permission are applied before any hit is chosen.
The concepts of a mail are derived from its stored text and kept only as long as that text: a changed or deleted
mail is read anew or forgotten. The word search does not depend on this module; a failure here leaves it as is.
"""
from __future__ import annotations

import re
from collections.abc import Collection, Iterable, Mapping
from dataclasses import dataclass
from functools import lru_cache
from typing import Any

from .search import fold

MAX_HITS = 5
# A mail must hold at least this share of the question's concepts.
SHARE = 0.5
STATEMENT = 300

# Curated groups of words with the same meaning, German and English, in folded form (``search.fold``). A multi-word
# entry matches as a phrase. Keep a group to one meaning: "Termin" is not "Frist".
GROUPS: tuple[frozenset[str], ...] = tuple(frozenset(group) for group in (
    {"ausflug", "exkursion", "wandertag", "lehrgang", "excursion", "trip", "outing", "field trip", "school trip"},
    {"klassenfahrt", "schullandheim", "class trip", "residential trip"},
    {"elternabend", "elternversammlung", "elternsprechtag", "parents evening", "parent teacher meeting",
     "parents meeting", "parent evening"},
    {"zeugnis", "zeugnisse", "zeugnisausgabe", "report card", "school report"},
    {"rechnung", "zahlungsaufforderung", "invoice", "bill", "payment request"},
    {"mahnung", "zahlungserinnerung", "reminder of payment", "dunning", "overdue notice"},
    {"kundigung", "kuendigung", "cancellation", "termination", "notice of termination"},
    {"vertrag", "vereinbarung", "contract", "agreement"},
    {"impfung", "impftermin", "vaccination", "immunisation", "immunization", "jab"},
    {"arzt", "arztin", "aerztin", "praxis", "doctor", "physician", "surgery", "gp"},
    {"zahnarzt", "zahnarztin", "kieferorthopade", "dentist", "orthodontist", "dental"},
    {"krank", "krankmeldung", "erkrankt", "sick", "ill", "sick note", "illness"},
    {"ferien", "urlaub", "schulferien", "holiday", "holidays", "vacation", "break"},
    {"geburtstag", "birthday"},
    {"feier", "fest", "party", "celebration", "sommerfest", "festival"},
    {"anmeldung", "registrierung", "einschreibung", "registration", "sign up", "enrolment", "enrollment"},
    {"abmeldung", "absage", "deregistration", "withdrawal", "cancel"},
    {"frist", "deadline", "abgabetermin", "einsendeschluss", "due date", "cut off"},
    {"besprechung", "sitzung", "treffen", "meeting", "call", "conference"},
    {"bewerbung", "application", "job application"},
    {"vorstellungsgesprach", "vorstellungsgespraech", "interview", "job interview"},
    {"lieferung", "zustellung", "paket", "sendung", "delivery", "parcel", "package", "shipment"},
    {"bestellung", "auftrag", "order", "purchase"},
    {"ruckerstattung", "rueckerstattung", "erstattung", "gutschrift", "refund", "reimbursement", "credit note"},
    {"steuer", "steuererklarung", "steuererklaerung", "finanzamt", "tax", "tax return", "revenue"},
    {"versicherung", "police", "insurance", "policy"},
    {"miete", "mietvertrag", "vermieter", "rent", "lease", "landlord"},
    {"nebenkosten", "betriebskosten", "utilities", "service charge"},
    {"reparatur", "handwerker", "instandsetzung", "repair", "maintenance", "tradesman"},
    {"stromausfall", "strom", "electricity", "power cut", "power outage"},
    {"wasser", "wasserrohrbruch", "leak", "water"},
    {"heizung", "heating", "boiler"},
    {"umzug", "move", "moving", "relocation", "removal"},
    {"training", "ubung", "uebung", "practice", "sports practice"},
    {"turnier", "wettkampf", "spiel", "tournament", "competition", "match", "game"},
    {"verein", "club", "association", "society"},
    {"konzert", "auffuhrung", "auffuehrung", "vorfuhrung", "concert", "performance", "recital"},
    {"theater", "theaterbesuch", "play", "theatre", "theater visit"},
    {"bibliothek", "bucherei", "buecherei", "library"},
    {"hausaufgaben", "hausaufgabe", "homework", "assignment"},
    {"prufung", "pruefung", "klausur", "klassenarbeit", "test", "exam", "examination"},
    {"kita", "kindergarten", "kindertagesstatte", "kindertagesstaette", "nursery", "daycare", "preschool"},
    {"schule", "grundschule", "gymnasium", "school", "primary school"},
    {"lehrer", "lehrerin", "klassenlehrerin", "klassenleitung", "teacher", "form tutor", "class teacher"},
    {"essen", "mittagessen", "mensa", "lunch", "meal", "canteen"},
    {"bezahlen", "zahlen", "uberweisen", "ueberweisen", "uberweisung", "ueberweisung", "pay", "payment",
     "transfer"},
    {"kosten", "beitrag", "gebuhr", "gebuehr", "preis", "fee", "cost", "price", "charge"},
    {"absagen", "ausfallen", "fallt aus", "faellt aus", "abgesagt", "cancelled", "canceled", "called off"},
    {"verschoben", "verlegt", "verschieben", "postponed", "rescheduled", "moved"},
    {"bus", "busfahrt", "abfahrt", "coach", "departure"},
    {"zug", "bahn", "train", "railway"},
    {"flug", "flight", "boarding"},
    {"hotel", "unterkunft", "ubernachtung", "uebernachtung", "accommodation", "hotel stay", "booking"},
    {"passwort", "kennwort", "password"},
    {"konto", "account", "bank account"},
))

_ENDINGS = ("heiten", "keiten", "ungen", "innen", "ing", "ung", "ern", "est", "en", "er", "es", "et", "ed", "st",
            "e", "s", "n", "t")


def base(word: str) -> str:
    """A rough base form of a folded word: the longest known ending removed, four letters kept."""
    for ending in _ENDINGS:
        if word.endswith(ending) and len(word) - len(ending) >= 4:
            return word[:-len(ending)]
    return word


# Every word of a group by itself and by its base form ("kosten" and "kost" for "kostet").
_INDEX: dict[str, int] = {form: number for number, group in reversed(list(enumerate(GROUPS))) for word in group
                          for form in (base(word), word)}
_GROUP_IDS = frozenset(f"g{number}" for number in range(len(GROUPS)))
_PHRASES = sorted((word for word in _INDEX if " " in word), key=len, reverse=True)
_PARTS = sorted((word for group in GROUPS for word in group if " " not in word and len(word) >= 5), key=len,
                reverse=True)
_WORD = re.compile(r"[a-z0-9]+")
_HEADERS = frozenset({"Betreff", "Zusammenfassung"})
_SENTENCE = re.compile(r"(?<=[.!?])\s+|\n+")
_STOP = frozenset(fold(word) for word in """
welche welcher welches wann wo wer was wie gibt gibts es habe hat haben ist sind war waren der die das den dem des
ein eine einen einem einer im in am an auf aus bei mit von vom zu zum zur fur fuer und oder noch schon mir mich mein
meine meinen ich wir uns unser unsere du dir dein deine alle alles kommt kommen steht stehen etwas uber ueber gab
what when where who which how is are was were the a an of to in on at for and or my our me we us any there about
did do does have has had will would should can could this that it its from by with wird wurde werden worden
nachste naechste nachsten naechsten letzte letzten diese dieser diesen kommende kommenden woche wochen monat monate
jahr heute morgen gestern bald next last this coming week weeks month months year today tomorrow yesterday soon
""".split())


@lru_cache(maxsize=65536)
def concept(word: str) -> str:
    """The concept of a folded word: its group, the group of a known part, or its base form."""
    for candidate in (word, base(word)):
        if candidate in _INDEX:
            return f"g{_INDEX[candidate]}"
    part = next((item for item in _PARTS if item in word), None)
    return f"g{_INDEX[part]}" if part is not None else base(word)


def _split(text: str) -> tuple[set[str], list[str]]:
    """The groups of the known phrases of a text, and its other words."""
    folded, found = fold(text), set()
    for phrase in _PHRASES:
        if phrase not in folded:  # 10.7.3: a plain look first; an archive has few phrases and many sentences
            continue
        pattern = rf"(?<![a-z0-9]){re.escape(phrase)}(?![a-z0-9])"
        if re.search(pattern, folded):
            found.add(f"g{_INDEX[phrase]}")
            folded = re.sub(pattern, " ", folded)
    return found, [word for word in _WORD.findall(folded) if len(word) > 2]


def concepts(text: str) -> frozenset[str]:
    """Every concept of a text: its known phrases, then its words."""
    found, words = _split(text)
    return frozenset(found | {concept(word) for word in words})


def wanted(question: str) -> frozenset[str]:
    """The concepts a question looks for, without question words, time words and numbers."""
    found, words = _split(question)
    return frozenset(found | {concept(word) for word in words if word not in _STOP and not word.isdigit()})


@dataclass(frozen=True)
class Hit:
    mail_id: str
    score: float
    # The sentence of the mail that holds the most of the question's concepts, and where it stands.
    statement: str
    field: str


class Index:
    """The concepts of every stored mail, kept only while its text is the same (``updated`` and the text)."""

    def __init__(self) -> None:
        self._mails: dict[str, tuple[tuple[str, int], tuple[tuple[str, str, frozenset[str]], ...]]] = {}

    def sentences(self, item: Mapping[str, Any]) -> tuple[tuple[str, str, frozenset[str]], ...]:
        stamp = (item["updated"], hash(repr(item["fields"])))
        known = self._mails.get(item["id"])
        if known is not None and known[0] == stamp:
            return known[1]
        found = tuple((label, sentence, concepts(sentence))
                      for label, text in item["fields"] if label != "Absender"
                      for sentence in (" ".join(part.split()) for part in _SENTENCE.split(text or ""))
                      if sentence)
        self._mails[item["id"]] = (stamp, found)
        return found

    def forget(self, present: Iterable[str]) -> None:
        """Drop the concepts of mails that are gone."""
        keep = set(present)
        for mail_id in [mail_id for mail_id in self._mails if mail_id not in keep]:
            del self._mails[mail_id]

    def search(self, question: str, mails: Mapping[str, Mapping[str, Any]], skip: Collection[str] = ()
               ) -> list[Hit]:
        """The best mails among *mails* (already limited to what may be searched), most concepts first."""
        looked_for = wanted(question)
        self.forget(mails)
        if not looked_for:
            return []
        hits = []
        for mail_id, item in mails.items():
            if mail_id in skip:
                continue
            sentences = self.sentences(item)
            held = looked_for & frozenset().union(*(found for _label, _text, found in sentences))
            score = len(held) / len(looked_for)
            # Every concept of the word field the question names must be there ("Sommerfest im Kindergarten" is
            # not the club's summer party); of the other words at least the share.
            if score < SHARE or not {item for item in looked_for if item in _GROUP_IDS} <= held:
                continue
            # The sentence with the most of them; on a tie a sentence of the text rather than the subject.
            label, sentence, _found = max(sentences, key=lambda row: (len(row[2] & looked_for),
                                                                       row[0] not in _HEADERS))
            hits.append(Hit(mail_id, score, sentence[:STATEMENT], label))
        # Most concepts first; among equals the newest mail.
        hits.sort(key=lambda hit: (mails[hit.mail_id]["received"] or "", hit.mail_id), reverse=True)
        hits.sort(key=lambda hit: -hit.score)
        return hits[:MAX_HITS]


__all__ = ["GROUPS", "Hit", "Index", "MAX_HITS", "SHARE", "base", "concept", "concepts", "wanted"]
