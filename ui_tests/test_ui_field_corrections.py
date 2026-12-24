"""10.5.4 (Planung 10.5, AP 32): corrections per field on the evaluation page, on desktop and phones.

An event was accepted with a corrected date; the table names it with case number and denominator. Synthetic data
only.
"""
from __future__ import annotations

from playwright.sync_api import expect

from checks import audit
from conftest import sign_in
from mailhelp import state_names
from mailhelp.domain.proposal import Proposal
from tests.scenarios.web_scenario import proposal, save_mail


def test_a_corrected_date_appears_with_its_denominator(page, mailhelp):
    first = proposal(99, "fest", kind="event", title="Sommerfest", start="2026-07-04T15:00:00+02:00",
                     end="2026-07-04T18:00:00+02:00", target="Familie")
    save_mail(mailhelp.store, 99, "Kita <kita@example.test>", "Sommerfest", [first])
    final = Proposal.model_validate({**first.model_dump(mode="json"), "version": 2, "status": "created",
                                     "start": "2026-07-05T15:00:00+02:00", "end": "2026-07-05T18:00:00+02:00",
                                     "protected_fields": ["start", "end"]})
    for name in (state_names.proposal(final.source_mail_id, final.id),
                 state_names.proposal(final.source_mail_id, final.id, 2)):
        mailhelp.store.save(name, final.model_dump(mode="json"))
    sign_in(page, mailhelp)
    page.goto(f"{mailhelp.url}/lernen/vorschlaege")
    section = page.locator("#korrekturen")
    expect(section.get_by_role("heading", name="Korrekturen je Feld")).to_be_visible()
    expect(section.locator("tr", has_text="Termin").filter(has_text="Datum").first).to_contain_text("1 von")
    assert audit(page, "korrekturen-" + page.device, page.mobile) == []
    assert page.errors == []
