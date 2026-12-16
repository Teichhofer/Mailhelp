"""Shared synthetic helper: sign-in problems rendered as the page-wide notices (9.8.9); no test-module dependencies."""
from __future__ import annotations

from collections.abc import Iterable

from mailhelp.support.connection_health import ConnectionProblem
from mailhelp.web.banners import render_banners
from mailhelp.web.problem_banners import ProblemFacts, problem_banners


def connection_warnings(problems: Iterable[ConnectionProblem], timezone: str, *, hosted_google: bool = False,
                        mailbox_auth: dict[int, str] | None = None) -> str:
    """The notices an operator sees for *problems*; empty while every connection signs in."""
    facts = ProblemFacts(connections=tuple(problems), hosted=hosted_google, mailbox_auth=mailbox_auth or {})
    return render_banners(problem_banners(facts, timezone, operator=True))
