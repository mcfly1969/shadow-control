"""CRIMSON v8: Entsperren mit externer Sperr-Entität (wie D11 am 30.12.2026).

Mit externer Sperre UND externer Zwangsposition-Sperre gibt es keine internen Sperr-Schalter -> vor v8
wurde nach „Entsperren!“ nichts neu gelesen, Sperrstatus blieb 1.
"""

import logging

import pytest

from homeassistant.core import HomeAssistant

from custom_components.shadow_control import LockState
from custom_components.shadow_control.const import DOMAIN
from tests.integration.conftest import assert_equal, set_sun_position, setup_instance, time_travel_and_check
from tests.integration.test_external_entity_triggers import _BASE_CONFIG

_LOGGER = logging.getLogger(__name__)
SPERRE = "binary_sensor.test_sperre_gesamt"
LOCK = "sensor.sc_test_instance_lock_state"


def _lock_state(hass):
    return int(hass.states.get(LOCK).state)


@pytest.mark.parametrize("zwang_extern", [False, True])
async def test_entsperren_nach_externer_sperre(hass: HomeAssistant, setup_from_user_config, time_travel, caplog, zwang_extern):
    config = {DOMAIN: [_BASE_CONFIG.copy()]}
    config[DOMAIN][0]["sc_internal_values"] = _BASE_CONFIG["sc_internal_values"].copy()
    config[DOMAIN][0]["lock_integration_entity"] = SPERRE
    hass.states.async_set(SPERRE, "off")
    if zwang_extern:
        config[DOMAIN][0]["lock_integration_with_position_entity"] = "input_boolean.test_zwang"
        hass.states.async_set("input_boolean.test_zwang", "off")

    pos_calls, tilt_calls = await setup_instance(caplog, hass, setup_from_user_config, config, time_travel)
    await set_sun_position(hass, brightness=70000)
    await time_travel_and_check(time_travel, hass, LOCK, seconds=2, executions=10, pos_calls=pos_calls, tilt_calls=tilt_calls)
    assert_equal(_lock_state(hass), LockState.UNLOCKED, "vorher frei")

    # Abends: globale Sperre an
    hass.states.async_set(SPERRE, "on")
    await hass.async_block_till_done()
    await set_sun_position(hass, brightness=70000.1)
    await time_travel_and_check(time_travel, hass, LOCK, seconds=2, executions=8, pos_calls=pos_calls, tilt_calls=tilt_calls)
    assert_equal(_lock_state(hass), LockState.LOCKED_MANUALLY, "abends gesperrt")

    # Morgens: Sperre aus, sofort Entsperren drücken, kein anderer Auslöser
    hass.states.async_set(SPERRE, "off")
    await hass.async_block_till_done()
    button = next(s.entity_id for s in hass.states.async_all("button") if s.entity_id.endswith("_entsperren") or "unlock" in s.entity_id)
    await hass.services.async_call("button", "press", {"entity_id": button}, blocking=True)
    await hass.async_block_till_done()
    assert_equal(_lock_state(hass), LockState.UNLOCKED, "nach Entsperren sofort 0")


async def test_entsperren_solange_sperre_an(hass: HomeAssistant, setup_from_user_config, time_travel, caplog):
    config = {DOMAIN: [_BASE_CONFIG.copy()]}
    config[DOMAIN][0]["sc_internal_values"] = _BASE_CONFIG["sc_internal_values"].copy()
    config[DOMAIN][0]["lock_integration_entity"] = SPERRE
    hass.states.async_set(SPERRE, "on")

    pos_calls, tilt_calls = await setup_instance(caplog, hass, setup_from_user_config, config, time_travel)
    await set_sun_position(hass, brightness=70000)
    await time_travel_and_check(time_travel, hass, LOCK, seconds=2, executions=8, pos_calls=pos_calls, tilt_calls=tilt_calls)
    assert_equal(_lock_state(hass), LockState.LOCKED_MANUALLY, "gesperrt")
    button = next(s.entity_id for s in hass.states.async_all("button") if s.entity_id.endswith("_entsperren") or "unlock" in s.entity_id)
    await hass.services.async_call("button", "press", {"entity_id": button}, blocking=True)
    await hass.async_block_till_done()
    # externe Sperre steht noch an -> bleibt gesperrt
    assert_equal(_lock_state(hass), LockState.LOCKED_MANUALLY, "Sperre an -> bleibt 1")



@pytest.mark.parametrize("zwang_extern", [False, True])
async def test_externe_sperre_aus_ohne_entsperren(hass: HomeAssistant, setup_from_user_config, time_travel, caplog, zwang_extern):
    """Wie 0.13: Wechsel der externen Sperre rechnet sofort neu (0.14 legt keinen internen Sperr-Schalter mehr an)."""
    config = {DOMAIN: [_BASE_CONFIG.copy()]}
    config[DOMAIN][0]["sc_internal_values"] = _BASE_CONFIG["sc_internal_values"].copy()
    config[DOMAIN][0]["lock_integration_entity"] = SPERRE
    hass.states.async_set(SPERRE, "on")
    if zwang_extern:
        config[DOMAIN][0]["lock_integration_with_position_entity"] = "input_boolean.test_zwang"
        hass.states.async_set("input_boolean.test_zwang", "off")
    pos_calls, tilt_calls = await setup_instance(caplog, hass, setup_from_user_config, config, time_travel)
    await set_sun_position(hass, brightness=70000)
    await time_travel_and_check(time_travel, hass, LOCK, seconds=2, executions=8, pos_calls=pos_calls, tilt_calls=tilt_calls)
    assert_equal(_lock_state(hass), LockState.LOCKED_MANUALLY, "gesperrt")
    hass.states.async_set(SPERRE, "off")
    await hass.async_block_till_done()
    assert_equal(_lock_state(hass), LockState.UNLOCKED, "Sperre aus -> sofort 0")
