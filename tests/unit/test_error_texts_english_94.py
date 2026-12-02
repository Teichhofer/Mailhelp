"""9.4 (B4): error texts reach the English interface translated.

Regression (kunde, 02.12.2026): the English first setup showed „Für ein Ziel fehlen Zugangsdaten.
(IMAP_PASSWORD)“ and „Die genannten Felder ausfüllen oder das Ziel abwählen.“ in German, because the
setup messages were printed without a lookup. The causes, stages and advice of failed emails had the
same gap.
"""
import pytest

from mailhelp.i18n import EN, Locale, stored, use_locale
from mailhelp.review.error_reporting import ADVICE, error_summary
from mailhelp.review.views import ERROR_LABELS, STAGE_LABELS
from mailhelp.runtime.setup_messages import CATALOGUE, CheckResult, finding
from mailhelp.web.initial_pages import check_box


def test_every_setup_message_has_an_english_entry():
    texts = {text for message in CATALOGUE.values() for text in (message.cause, *message.steps)}
    assert not sorted(text for text in texts if text not in EN)


def test_regression_the_english_check_result_names_the_missing_secret_in_english():
    result = CheckResult(step=4, ok=False, findings=[finding("target.secret_missing", detail="TODOIST_TOKEN")])
    with use_locale(Locale.EN):
        body = check_box([result])
    assert "Credentials for a target are missing." in body and "Fill in the named fields" in body
    assert "Für ein Ziel fehlen Zugangsdaten." not in body and "TODOIST_TOKEN" in body


@pytest.mark.parametrize("labels", [ERROR_LABELS, STAGE_LABELS, ADVICE], ids=["errors", "stages", "advice"])
def test_every_failed_email_text_has_an_english_entry(labels):
    assert not sorted(text for text in labels.values() if text not in EN)


@pytest.mark.parametrize("attempts, english", [
    (None, "Error: Internal error (stage: Summary)"),
    (1, "Error: Internal error (stage: Summary, 1 failed attempt)"),
    (5, "Error: Internal error (stage: Summary, 5 failed attempts)")])
def test_the_one_line_summary_of_a_failed_email_is_translated(attempts, english):
    summary = error_summary("internal_error", "summary", attempts)
    with use_locale(Locale.EN):
        assert stored(summary) == english
    assert stored(summary) == summary
