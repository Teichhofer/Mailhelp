"""10.5.3 (Planung 10.5, AP 25): the archive searched by meaning, measured on a fixed set of questions.

Thirty German and English questions, each with the mail it must find, laid down before the measurement. A mail
counts as found when it is among the first five pieces of evidence. The same set is run with the word search
alone, so the gain is visible. Synthetic mails only; no model is asked.
"""
from __future__ import annotations

from datetime import UTC, date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from mailhelp.review import archive_answers as answers
from mailhelp.review import meaning
from mailhelp.review.search import fold

BERLIN = ZoneInfo("Europe/Berlin")
SPAN = answers.Period(date(2026, 1, 1), date(2027, 12, 31), False)
START = datetime(2026, 11, 1, 8, tzinfo=UTC)

# (key, subject, text, question): the question must find the mail of its key.
CASES = (
    ("ausflug", "Klassenausflug in den Zoo", "Am Dienstag geht die 3a auf einen Ausflug in den Tierpark.",
     "Wann ist die Exkursion der 3a?"),
    ("elternabend", "Parents' evening", "The parent teacher meeting takes place on Thursday at 7 pm.",
     "Wann ist der Elternabend?"),
    ("rechnung", "Rechnung März", "Anbei die Rechnung für die Wartung Ihrer Heizung.",
     "Where is the invoice for the boiler?"),
    ("zahnarzt", "Kontrolle", "Ihr Kontrolltermin beim Zahnarzt ist am 12.11.", "When do I see the dentist?"),
    ("impfung", "Grippeschutz", "Die Grippeimpfung für Ella ist am Freitag.", "When is the vaccination?"),
    ("krank", "Ben heute", "Ben ist heute erkrankt und bleibt zu Hause.", "Is Ben sick?"),
    ("ferien", "Schuljahr", "Die Schulferien beginnen am 23. Juli.", "When are the holidays?"),
    ("sommerfest", "Einladung", "Unser Fest im Garten der Kita findet am Samstag statt.",
     "Wann ist die Party im Kindergarten?"),
    ("verein", "Fußball", "Bitte die Registrierung für den Verein bis Freitag abschließen.",
     "How do I sign up for the club?"),
    ("konzert", "Sonntag", "Das Konzert am Sonntag fällt aus.", "Was the concert cancelled?"),
    ("turnier", "Neuer Termin", "Das Turnier wurde auf den 5. Mai verschoben.", "Was the tournament postponed?"),
    ("paket", "Zustellung", "Ihre Sendung wird morgen zugestellt.", "When will my parcel arrive?"),
    ("bestellung", "Bestätigung", "Vielen Dank für Ihren Auftrag Nr. 4711.", "Wo ist meine Bestellung?"),
    ("erstattung", "Gutschrift", "Wir haben Ihnen eine Gutschrift über 23,40 Euro erteilt.", "Did I get a refund?"),
    ("steuer", "Unterlagen erhalten", "Das Finanzamt hat Ihre Unterlagen erhalten.", "What about my tax return?"),
    ("versicherung", "Ihre Unterlagen", "Ihre neue Police liegt bei.", "Where is my insurance policy?"),
    ("miete", "Ab Januar", "Der Vermieter erhöht die Miete ab Januar.", "Is the rent going up?"),
    ("nebenkosten", "Abrechnung 2026", "Die Betriebskosten für 2026 sind abgerechnet.", "Utilities statement?"),
    ("reparatur", "Fenster", "Der Handwerker kommt am Montag wegen des Fensters.", "When is the repair?"),
    ("strom", "Hinweis der Stadtwerke", "Am Mittwoch gibt es zwischen 9 und 12 Uhr keinen Strom.",
     "Is there a power cut?"),
    ("umzug", "Wohnung", "Der Umzug in die neue Wohnung ist am 1. März.", "When is the move?"),
    ("training", "U10", "Das Training der U10 ist ab sofort dienstags.", "When is football practice?"),
    ("theater", "Klasse 4", "Die Klasse besucht das Stück im Stadttheater.", "When is the play?"),
    ("buecherei", "Rückgabe", "Die Bücher müssen bis Freitag zurück in die Bücherei.", "Library deadline?"),
    ("hausaufgaben", "Arbeitsblätter", "Bitte die Arbeitsblätter bis Montag erledigen, das sind die Hausaufgaben.",
     "Is there homework?"),
    ("klassenarbeit", "4b", "Am Donnerstag schreibt die 4b eine Klassenarbeit in Mathe.", "When is the maths test?"),
    ("mensa", "Preise", "Das Mittagessen kostet ab Januar 4,20 Euro.", "How much is lunch?"),
    ("beitrag", "Jahresbeitrag", "Bitte überweisen Sie den Beitrag bis 30.11.", "Do I need to pay the fee?"),
    ("bus", "Abfahrt", "Die Abfahrt des Busses ist um 7:30 Uhr am Schulhof.", "When does the coach leave?"),
    ("hotel", "Reservierung", "Ihre Unterkunft in Hamburg ist für zwei Nächte reserviert.",
     "Where do we stay in Hamburg?"),
)
# Mails that must not crowd out the right ones.
OTHERS = (
    ("garten", "Gartenmarkt-Newsletter", "Neue Pflanzen und Rabatte für Ihren Balkon."),
    ("rabatt", "Nur heute", "20 Prozent auf alles im Onlineshop."),
    ("versammlung", "Vereinsnachrichten", "Die Jahreshauptversammlung wählt einen neuen Vorstand."),
    ("wetter", "Unwetterwarnung", "Für morgen wird Sturm erwartet."),
    ("rezept", "Wochenrezept", "Heute gibt es Linsensuppe mit Würstchen."),
    ("umfrage", "Ihre Meinung", "Wie zufrieden sind Sie mit unserem Service?"),
    ("app", "Neue Version", "Die App unterstützt jetzt den dunklen Modus."),
    ("spende", "Danke", "Ihre Spende hilft dem Tierheim."),
    ("kino", "Programm", "Diese Woche im Kino: drei neue Filme."),
    ("foto", "Fotos", "Die Fotos vom Sportfest sind online."),
)
TARGET = 24


def item(number: int, subject: str, text: str) -> dict:
    received = START + timedelta(hours=number)
    meta = [("Absender", "Absender <info@example.test>"), ("Betreff", subject), ("Zusammenfassung", "")]
    content = [("Mailtext", text)]
    return {"id": f"{number:024x}", "account": "0" * 24, "subject": subject, "received": received.isoformat(),
            "updated": received.isoformat(), "summary": "", "topics": [], "fields": meta + content,
            "meta_folded": " ".join(fold(value) for _, value in meta),
            "content_folded": " ".join(fold(value) for _, value in content)}


MAILS = {entry["id"]: entry for entry in (
    *(item(number, subject, text) for number, (_key, subject, text, _question) in enumerate(CASES, 1)),
    *(item(number, subject, text) for number, (_key, subject, text) in enumerate(OTHERS, 100)))}
KEYS = {f"{number:024x}": key for number, (key, *_rest) in enumerate(CASES, 1)}


def word_search(question: str) -> list[str]:
    return [hit.mail_id for hit in answers.mail_hits(MAILS, answers.words(question), SPAN, set(), BERLIN)][:5]


def combined(question: str, index: meaning.Index) -> list[str]:
    found = word_search(question)
    return [*found, *(hit.mail_id for hit in index.search(question, MAILS, set(found)))][:5]


def found(search) -> list[str]:
    return [key for key, _subject, _text, question in CASES if key in {KEYS.get(mail) for mail in search(question)}]


def test_acceptance_at_least_24_of_30_questions_find_their_mail_among_the_first_five():
    index = meaning.Index()
    with_meaning = found(lambda question: combined(question, index))
    words_only = found(word_search)
    missed = sorted({key for key, *_rest in CASES} - set(with_meaning))
    assert len(with_meaning) >= TARGET, missed
    assert "ausflug" in with_meaning and "ausflug" not in words_only  # "Ausflug" for "Exkursion"
    # The comparison with the word search, as it is reported in docs/Release-10.5.md. "Library deadline?" misses:
    # the mail says "bis Freitag zurück", no word of the deadline group, and every such concept must be there.
    assert (len(words_only), len(with_meaning), missed) == (0, 29, ["buecherei"])


def test_the_statement_is_the_sentence_that_says_it():
    hit = meaning.Index().search("Wann ist die Exkursion der 3a?", MAILS)[0]
    assert (KEYS[hit.mail_id], hit.statement, hit.field) == (
        "ausflug", "Am Dienstag geht die 3a auf einen Ausflug in den Tierpark.", "Mailtext")
