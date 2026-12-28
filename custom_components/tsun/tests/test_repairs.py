"""Tests for the fixable TSUN reauthentication repair issue."""

from unittest.mock import MagicMock, patch

from custom_components.tsun.repairs import (
    async_create_reauth_issue,
    async_delete_reauth_issue,
)


def test_reauth_issue_is_created_and_deleted() -> None:
    hass = MagicMock()
    entry = MagicMock()
    entry.entry_id = "entry-1"

    with patch("custom_components.tsun.repairs.ir.async_create_issue") as create:
        async_create_reauth_issue(hass, entry)

    create.assert_called_once()
    kwargs = create.call_args.kwargs
    assert kwargs["is_fixable"] is True
    assert kwargs["translation_key"] == "reauth_required"

    with patch("custom_components.tsun.repairs.ir.async_delete_issue") as delete:
        async_delete_reauth_issue(hass, entry)

    delete.assert_called_once_with(hass, "tsun", "reauth_required_entry-1")
