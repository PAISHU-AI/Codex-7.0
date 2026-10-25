"""Fail-closed public payload gate; internal Current has its own verified builder.

No current contract proves distribution eligibility for the complete legacy
public/colleague payload (governance evidence, docs, tests, knowledge and runtime).
A Skill-only policy is insufficient and cannot reopen these entrypoints.
This module grants no rights and performs no filesystem or provider mutation.
"""
from pathlib import Path
from typing import NoReturn


class PublicDistributionBlocked(ValueError):
    """A complete distributable payload contract has not been established."""


def require_distributable_payload(project: Path, *, scope: str) -> NoReturn:
    """Reject before staging until a separate full-payload contract is promoted.

    Source attribution, SPDX text, selected Skill hashes and internal-use
    approval do not establish rights for copied governance or other assets.
    Policy files/environment values intentionally cannot bypass this gate.
    """
    if scope not in {"personal", "colleague"}:
        raise PublicDistributionBlocked("rights_public_scope_invalid")
    raise PublicDistributionBlocked("rights_full_payload_distribution_unproven")
