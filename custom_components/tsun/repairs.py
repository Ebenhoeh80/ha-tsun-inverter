"""Fixable repair issues for TSUN cloud authentication."""

from __future__ import annotations

from homeassistant.components.repairs import ConfirmRepairFlow, RepairsFlowResult
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import issue_registry as ir

from .const import DOMAIN

ISSUE_ID_PREFIX = "reauth_required_"


def _issue_id(entry: ConfigEntry) -> str:
    return f"{ISSUE_ID_PREFIX}{entry.entry_id}"


@callback
def async_create_reauth_issue(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Create a repair for a rejected TSUN Smart cloud login."""
    ir.async_create_issue(
        hass,
        DOMAIN,
        _issue_id(entry),
        is_fixable=True,
        severity=ir.IssueSeverity.ERROR,
        translation_key="reauth_required",
    )


@callback
def async_delete_reauth_issue(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Delete the reauthentication issue after login succeeds."""
    ir.async_delete_issue(hass, DOMAIN, _issue_id(entry))


class ReauthRepairFlow(ConfirmRepairFlow):
    """Confirm reauthentication and start the config-entry reauth flow."""

    def __init__(self, entry_id: str) -> None:
        super().__init__()
        self._entry_id = entry_id

    async def async_step_confirm(
        self, user_input: dict[str, str] | None = None
    ) -> RepairsFlowResult:
        if user_input is None:
            return await super().async_step_confirm()
        entry = self.hass.config_entries.async_get_entry(self._entry_id)
        if entry is None:
            ir.async_delete_issue(self.hass, DOMAIN, self.issue_id)
            return self.async_abort(reason="entry_missing")
        entry.async_start_reauth(self.hass)
        return self.async_create_entry(data={})


async def async_create_fix_flow(
    hass: HomeAssistant,
    issue_id: str,
    data: dict[str, str | int | float | None] | None,
) -> ReauthRepairFlow:
    """Create the fix flow for a rejected cloud login."""
    return ReauthRepairFlow(issue_id.removeprefix(ISSUE_ID_PREFIX))
