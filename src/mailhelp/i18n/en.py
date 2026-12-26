"""German reference messages and their reviewed English interface translations."""
from __future__ import annotations

from .en_catalog.calendar import CATALOG as CALENDAR
from .en_catalog.cases import CATALOG as CASES
from .en_catalog.common import CATALOG as COMMON
from .en_catalog.conversations import CATALOG as CONVERSATIONS
from .en_catalog.documents import CATALOG as DOCUMENTS
from .en_catalog.efficiency import CATALOG as EFFICIENCY
from .en_catalog.follow_ups import CATALOG as FOLLOW_UPS
from .en_catalog.help import CATALOG as HELP
from .en_catalog.oauth import CATALOG as OAUTH
from .en_catalog.personal import CATALOG as PERSONAL
from .en_catalog.privacy import CATALOG as PRIVACY
from .en_catalog.quality import CATALOG as QUALITY
from .en_catalog.release96 import CATALOG as RELEASE96
from .en_catalog.review import CATALOG as REVIEW
from .en_catalog.settings import CATALOG as SETTINGS
from .en_catalog.setup import CATALOG as SETUP
from .en_catalog.telegram import CATALOG as TELEGRAM

CATALOGS: tuple[dict[str, str], ...] = (EFFICIENCY, PRIVACY, DOCUMENTS, COMMON, SETTINGS, REVIEW, SETUP, OAUTH, HELP,
                                          TELEGRAM,
                                         RELEASE96, CALENDAR, FOLLOW_UPS, CONVERSATIONS, CASES, QUALITY, PERSONAL)
EN: dict[str, str] = {key: value for catalog in CATALOGS for key, value in catalog.items()}

__all__ = ["CATALOGS", "EN"]
