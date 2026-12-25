"""Validated local settings and send preflight checks.

This module contains no browser or network code.  It is safe to use from
offline tests and from a host that has not opened a recruiting site.
"""
from dataclasses import dataclass
from typing import Any, Iterable, Mapping, Optional, Tuple


PERMISSION_MODES = ("read_only", "draft", "pending", "send")
AUTO_GREETING_POLICIES = ("block", "default_plus_custom", "draft_only")
PLATFORMS = ("boss",)


@dataclass(frozen=True)
class OfferPilotSettings:
    permission_mode: str = "read_only"
    auto_greeting_policy: str = "block"
    platform_order: Tuple[str, ...] = ("boss",)

    def __post_init__(self):
        if self.permission_mode not in PERMISSION_MODES:
            raise ValueError("invalid permission_mode")
        if self.auto_greeting_policy not in AUTO_GREETING_POLICIES:
            raise ValueError("invalid auto_greeting_policy")
        if not self.platform_order or any(p not in PLATFORMS for p in self.platform_order):
            raise ValueError("invalid platform_order")
        if len(set(self.platform_order)) != len(self.platform_order):
            raise ValueError("platform_order must not contain duplicates")

    @classmethod
    def from_dict(cls, value: Optional[Mapping[str, Any]] = None):
        value = value or {}
        order = value.get("platform_order", ("boss",))
        if isinstance(order, str):
            order = (order,)
        if not isinstance(order, Iterable) or isinstance(order, (bytes, dict)):
            raise ValueError("platform_order must be a list")
        return cls(value.get("permission_mode", "read_only"),
                   value.get("auto_greeting_policy", "block"), tuple(order))

    def as_dict(self):
        return {"permission_mode": self.permission_mode,
                "auto_greeting_policy": self.auto_greeting_policy,
                "platform_order": list(self.platform_order)}


def check_send_preconditions(settings, observed: Mapping[str, Any]):
    """Return an approval-ready result or raise a clear blocking error.

    ``observed`` is supplied by a browser adapter or a fixture.  Missing
    verification is always a block, including when the page looks empty.
    """
    if not isinstance(settings, OfferPilotSettings):
        settings = OfferPilotSettings.from_dict(settings)
    if settings.permission_mode != "send":
        raise ValueError("send permission is not enabled")
    if not isinstance(observed, Mapping):
        raise ValueError("missing pre-send observation")
    if observed.get("risk") or observed.get("verify"):
        raise ValueError("risk or verification signal requires manual review")
    if observed.get("page_status") in ("security_check", "captcha", "login_required"):
        raise ValueError("page requires security or login verification")
    if observed.get("auto_greeting_confirmed") is not True:
        raise ValueError("auto greeting state is not confirmed")
    if observed.get("history") is not False or observed.get("continued") is not False:
        raise ValueError("conversation state is not confirmed")
    if observed.get("history") or observed.get("continued"):
        raise ValueError("existing conversation blocks sending")
    if settings.auto_greeting_policy == "draft_only":
        raise ValueError("auto greeting policy allows drafts only")
    if settings.auto_greeting_policy == "block" and observed.get("auto_greeting_enabled"):
        raise ValueError("automatic greeting is enabled")
    return {"ready": True, "policy": settings.auto_greeting_policy}
