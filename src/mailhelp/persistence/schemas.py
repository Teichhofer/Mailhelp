"""Öffentliche Liste der Modelle, deren JSON-Form dauerhaft gespeichert wird.

Die expliziten Exporte bilden die Persistenzgrenze: interne Transport- und
Command-Modelle gehören nicht automatisch zum Dateiformat. Die Implementierung
der Invarianten verbleibt in den jeweiligen Domain-Kontexten.
"""

from __future__ import annotations

from ..activity.models import ActivityReport, ReportMail
from ..app.reload import ReloadState
from ..domain.archive_questions import ArchiveSources
from ..domain.cases import CaseState
from ..domain.context import ContextState
from ..domain.duplicate import DuplicateIndex
from ..domain.instructions import InstructionSet
from ..domain.learned_rules import LearnedRuleState
from ..domain.mail import MailState
from ..domain.processing import (
    ProposalClarificationState,
    TelegramDialogState,
    TelegramOutboxState,
)
from ..domain.projects import ProjectState
from ..domain.proposal import ActionLedger
from ..domain.proposal_sources import ProposalRelation
from ..domain.reanalysis import ReanalysisJob
from ..domain.reconciliation import ProposalMatchCache, ProposalMergeJournal
from ..domain.relevance import IrrelevantSenders, PrefilterHits, RelevanceDialog
from ..domain.run import ImapCheckpoint, MailRunState, TelegramOffset
from ..domain.verification import WriteVerification
from ..mailbox.sent_messages import SentArchive
from ..notifications.follow_ups import FollowUpState
from ..notifications.notifications import NotificationQueue
from ..review.incoming import IncomingRecord
from ..review.series import SeriesReceipt
from ..review.series_offers import SeriesOffer
from ..runtime.diagnostics import DiagnosticsState
from ..runtime.initial_setup import InitialDraft
from ..runtime.learning_jobs import LearningJob
from ..runtime.oauth_activation import ActivationJournal, ActivationReasons
from ..runtime.oauth_web import OAuthJobs
from ..runtime.setup import SetupState
from ..runtime.web_password import PasswordState

__all__ = [
    "ActivationJournal",
    "ActivationReasons",
    "ActivityReport",
    "ArchiveSources",
    "CaseState",
    "ProjectState",
    "ContextState",
    "ActionLedger",
    "DuplicateIndex",
    "DiagnosticsState",
    "FollowUpState",
    "ImapCheckpoint",
    "IncomingRecord",
    "InitialDraft",
    "InstructionSet",
    "LearnedRuleState",
    "LearningJob",
    "IrrelevantSenders",
    "MailRunState",
    "MailState",
    "NotificationQueue",
    "OAuthJobs",
    "PasswordState",
    "PrefilterHits",
    "ProposalClarificationState",
    "ProposalMatchCache",
    "ProposalMergeJournal",
    "ProposalRelation",
    "ReanalysisJob",
    "RelevanceDialog",
    "ReloadState",
    "ReportMail",
    "SentArchive",
    "SetupState",
    "SeriesReceipt",
    "SeriesOffer",
    "TelegramDialogState",
    "WriteVerification",
    "TelegramOffset",
    "TelegramOutboxState",
]
