"""Pure rendering of validated proposals for Telegram."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from zoneinfo import ZoneInfo

from ..domain.context import Known
from ..domain.proposal import Proposal, ProposalKind
from ..domain.proposal_sources import ProposalReference
from ..external.contracts import proposal_is_writable
from ..i18n import tr
from ..proposals import conflicts
from ..review.sender_check import describe
from ..review.sent_release import visible
from .callbacks import Decision, DecisionAction, validate_callback_markup
from .formatting import format_proposal, numbered_message_parts, revision_summary


@dataclass(frozen=True)
class ProposalPresentation:
    parts: tuple[str, ...]
    reply_markup: dict[str, object]


class ProposalPresenter:
    """Create message parts and controls without persistence or networking."""

    def __init__(
        self,
        configured_timezone: str,
        encode: Callable[[Decision], str],
        test_mode: bool = False,
    ) -> None:
        self.configured_timezone = configured_timezone
        self.encode = encode
        self.test_mode = test_mode
        self.known: Callable[[], tuple[Known, ...]] = tuple
        # Label of the mailbox a proposal came from; set only with several mailboxes (3.1).
        self.mailbox_of: Callable[[Proposal], str] = lambda proposal: ""
        self.profile_of: Callable[[Proposal], str] = lambda proposal: ""
        self.profile_available: Callable[[Proposal], bool] = lambda proposal: True
        self.reminder_of: Callable[[Proposal], tuple[bool, int]] = lambda proposal: (True, 5)
        self.profiles_status: Callable[[], str] = lambda: ""
        self.retarget_choices: Callable[[Proposal], list[tuple[int, str, str]]] = lambda proposal: []
        # 10.3.3: whether a sent message (conversation source) may still be shown.
        self.sent_available: Callable[[str], bool] = lambda source: True

    def present(
        self, proposal: Proposal, sender: str = "—", subject: str = "—",
        previous: Proposal | None = None,
        additional: Proposal | None = None,
    ) -> ProposalPresentation:
        proposal = visible(proposal, self.sent_available)
        previous = visible(previous, self.sent_available) if previous is not None else None
        additional = visible(additional, self.sent_available) if additional is not None else None
        check = describe(sender, self.known(), always=proposal.is_cancellation)
        parts = tuple(
            numbered_message_parts(
                sender,
                subject,
                (check + "\n\n" if check else "") + (
                    (revision_summary(previous, proposal, self.configured_timezone) + "\n\n")
                    if previous is not None
                    else ""
                )
                + format_proposal(
                    proposal,
                    self.configured_timezone,
                    self.test_mode,
                    reminder_setting=self.reminder_of(proposal),
                )
                + (
                    f"\n\nZielprofil: {self.profile_of(proposal)} · {proposal.target}"
                    if self.profile_of(proposal)
                    else ""
                )
                + (f"\n\nMöglicher zweiter Eintrag: {additional.title}\n{additional.evidence}" if additional else ""),
                mailbox=self.mailbox_of(proposal),
            )
        )

        def button(text: str, action: DecisionAction) -> dict[str, str]:
            decision = Decision(
                mail_id=proposal.source_mail_id,
                proposal_id=proposal.id,
                version=proposal.version,
                action=action,
            )
            return {"text": text, "callback_data": self.encode(decision)}

        buttons = self._decision_rows(proposal, button)
        self._add_choice_rows(proposal, buttons, button)
        markup: dict[str, object] = {"inline_keyboard": buttons}
        if additional is not None:
            buttons.insert(0, self._association_row(proposal, additional))
        validate_callback_markup(markup)
        return ProposalPresentation(parts=parts, reply_markup=markup)


    def _decision_rows(self, proposal: Proposal,
                       button: Callable[[str, DecisionAction], dict[str, str]]) -> list[list[dict[str, str]]]:
        """Confirm, change and reject; only checking and rejecting while something is open."""
        if not self.profile_available(proposal) or not proposal_is_writable(proposal):
            buttons = [
                [
                    button(tr("Manuell prüfen"), DecisionAction.EDIT),
                    button(tr("Verwerfen"), DecisionAction.REJECT),
                ]
            ]
        elif proposal.open_questions:
            buttons = [
                [
                    button(tr("Klären"), DecisionAction.EDIT),
                    button(tr("Verwerfen"), DecisionAction.REJECT),
                ]
            ]
        else:
            confirm = button(
                tr(
                    "Simulieren"
                    if self.test_mode
                    else ("Termin absagen" if proposal.is_cancellation else "Termin aktualisieren")
                    if proposal.target_event_id is not None
                    else "Im Kalender anlegen" if proposal.kind == ProposalKind.EVENT
                    else "Als Aufgabe anlegen"
                ),
                DecisionAction.CONFIRM,
            )
            reject = button(tr("Verwerfen"), DecisionAction.REJECT)
            buttons = [[confirm, button(tr("Ändern"), DecisionAction.EDIT), reject]]
        return buttons

    def _add_choice_rows(self, proposal: Proposal, buttons: list[list[dict[str, str]]],
                         button: Callable[[str, DecisionAction], dict[str, str]]) -> None:
        """Event choices, conflicts, "already done", the original mail and other target profiles."""
        for index, _candidate in enumerate(proposal.calendar_candidates):
            # 4.6: the text above lists the candidates with the same numbers.
            choice = Decision(mail_id=proposal.source_mail_id, proposal_id=proposal.id, version=proposal.version,
                              action=DecisionAction.CHOOSE_EVENT, candidate=index)
            buttons.append([{"text": tr("Termin {number} meinen", number=index + 1),
                             "callback_data": self.encode(choice)}])
        buttons[0:0] = self._conflict_rows(proposal)
        buttons.append([button(tr("✓ Schon erledigt"), DecisionAction.ALREADY_DONE)])
        if proposal.mail_link is not None and proposal.mail_link.startswith("https://"):
            # 4.7: Gmail or Outlook on the web; Telegram opens only http(s) links in buttons.
            buttons.append([{"text": tr("📧 Original-Mail öffnen"), "url": proposal.mail_link}])
        for number, name, digest in self.retarget_choices(proposal):
            decision = Decision(mail_id=proposal.source_mail_id, proposal_id=proposal.id, version=proposal.version,
                action=DecisionAction.RETARGET, target_profile=number, profile_hash=digest)
            buttons.append([{"text": tr("Auf Zielprofil {name} umstellen", name=name),
                             "callback_data": self.encode(decision)}])

    def _association_row(self, proposal: Proposal, additional: Proposal) -> list[dict[str, str]]:
        """Add a possible second entry to this proposal or keep it separate."""
        choices = []
        for label, action in (("Zu diesem Eintrag hinzufügen", DecisionAction.MERGE_SOURCE),
                              ("Als eigenen Vorschlag behalten", DecisionAction.SEPARATE_SOURCE)):
            decision = Decision(mail_id=proposal.source_mail_id, proposal_id=proposal.id,
                version=proposal.version, action=action,
                additional_ref=ProposalReference(mail_id=additional.source_mail_id, proposal_id=additional.id),
                additional_version=additional.version)
            choices.append({"text": tr(label), "callback_data": self.encode(decision)})
        return choices

    def _conflict_rows(self, proposal: Proposal) -> list[list[dict[str, str]]]:
        """5.9.4: one row per field conflict, one button per value; choosing is not confirming."""
        zone = ZoneInfo(self.configured_timezone)
        rows = []
        for conflict in proposal.field_conflicts:
            row = []
            for variant in conflict.variants:
                decision = Decision(mail_id=proposal.source_mail_id, proposal_id=proposal.id,
                                    version=proposal.version, action=DecisionAction.CHOOSE_VARIANT,
                                    conflict_id=conflict.id, variant=variant.id)
                verb = tr("übernehmen") if variant.origin == "source" else tr("behalten")
                row.append({"text": f"{conflicts.button_text(conflict, variant, zone)} {verb}",
                            "callback_data": self.encode(decision)})
            rows.append(row)
        return rows


__all__ = ["ProposalPresentation", "ProposalPresenter"]
