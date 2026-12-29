"""Unlocking an auto-locked instance publishes the cleared lock state right away."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from custom_components.shadow_control import ShadowControlManager
from custom_components.shadow_control.const import LockState


@pytest.fixture
def manager():
    """Create a minimal ShadowControlManager mock with the real unlock / lock-state methods bound."""
    instance = MagicMock(spec=ShadowControlManager)
    instance.hass = MagicMock()
    instance.hass.services.async_call = AsyncMock()
    instance.logger = MagicMock()
    instance.name = "Test Facade"
    instance._dynamic_config = MagicMock()
    instance._dynamic_config.lock_integration = False
    instance._dynamic_config.lock_integration_with_position = False
    instance._locked_by_auto_lock = True
    instance._height_during_lock_state = 30.0
    instance._angle_during_lock_state = 40.0
    instance._last_unlock_time = None
    instance.current_lock_state = LockState.LOCKED_BY_EXTERNAL_MODIFICATION
    instance.get_internal_entity_id = MagicMock(return_value=None)
    instance._update_extra_state_attributes = MagicMock()
    instance._calculate_lock_state = ShadowControlManager._calculate_lock_state.__get__(instance)
    instance.async_unlock_integration = ShadowControlManager.async_unlock_integration.__get__(instance)
    return instance


async def test_unlock_after_auto_lock_publishes_unlocked_state(manager):
    """After unlocking an auto-lock, the lock state is 0 immediately and sensors are told to update."""
    with patch("custom_components.shadow_control.async_dispatcher_send") as dispatcher:
        await manager.async_unlock_integration()

    assert manager._locked_by_auto_lock is False
    assert manager.current_lock_state == LockState.UNLOCKED
    manager._update_extra_state_attributes.assert_called_once()
    dispatcher.assert_called_once_with(manager.hass, "shadow_control_update_test_facade")


async def test_unlock_keeps_manual_lock_until_switch_is_off(manager):
    """While the manual lock switch is still on, the published state stays LOCKED_MANUALLY."""
    manager._locked_by_auto_lock = False
    manager._dynamic_config.lock_integration = True
    manager.current_lock_state = LockState.LOCKED_MANUALLY

    with patch("custom_components.shadow_control.async_dispatcher_send"):
        await manager.async_unlock_integration()

    assert manager.current_lock_state == LockState.LOCKED_MANUALLY
