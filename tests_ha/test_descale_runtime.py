"""Verify signed remaining percentages and opt-in diagnostics in actual HA."""

from __future__ import annotations

from unittest.mock import AsyncMock, patch

from homeassistant.components.sensor import SensorStateClass
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.ha_delonghi_coffeelink_eletta_explore.ayla_client import AylaDevice, DelonghiAylaClient
from custom_components.ha_delonghi_coffeelink_eletta_explore.binary_sensor import DelonghiDecalcificationBinarySensor
from custom_components.ha_delonghi_coffeelink_eletta_explore.const import CONF_EMAIL, CONF_PASSWORD, DOMAIN
from custom_components.ha_delonghi_coffeelink_eletta_explore.dss import AylaDssManager
from custom_components.ha_delonghi_coffeelink_eletta_explore.sensor import DelonghiServiceParameterSensor


async def test_descale_states_do_not_depend_on_optional_d580(hass: HomeAssistant) -> None:
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Synthetic descale test",
        unique_id="descale@example.test",
        data={CONF_EMAIL: "descale@example.test", CONF_PASSWORD: "synthetic-password"},
    )
    entry.add_to_hass(hass)
    device = AylaDevice(
        dsn="synthetic-descale-device",
        name="Synthetic coffee maker",
        oem_model="DL-striker-cb",
        model="Synthetic model",
        sw_version="test-version",
        connection_status="online",
    )
    properties = {
        "app_data_request": {"value": "", "ack_enabled": False},
        "app_id": {"value": 0},
        "d512_percentage_to_deca": {"value": 101},
        "d580_service_parameters": {"value": {"descale_status": 0, "last_4_water_calc_qty": 200, "last_4_calc_threshold": 100}},
    }
    with (
        patch.object(DelonghiAylaClient, "async_authenticate", AsyncMock()),
        patch.object(DelonghiAylaClient, "async_get_devices", AsyncMock(return_value=[device])),
        patch.object(DelonghiAylaClient, "async_get_properties", AsyncMock(return_value=properties)),
        patch.object(DelonghiAylaClient, "async_get_connection_info", AsyncMock(return_value={})),
        patch.object(DelonghiAylaClient, "async_set_property_value", AsyncMock()) as write,
        patch.object(AylaDssManager, "start", return_value=None),
        patch.object(AylaDssManager, "async_stop", AsyncMock()),
    ):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
        coordinator = entry.runtime_data.coordinators[0]
        registry = er.async_get(hass)
        entity_id = registry.async_get_entity_id("sensor", DOMAIN, f"{device.dsn}_descale_limit_usage")
        assert entity_id is not None
        state = hass.states.get(entity_id)
        assert state is not None
        assert state.state == "-1"
        assert state.attributes["unit_of_measurement"] == "%"
        assert state.attributes["state_class"] == SensorStateClass.MEASUREMENT

        service_keys = (
            "service_descale_progress",
            "service_descale_status",
            "service_descale_quantity",
            "service_descale_threshold",
        )
        for key in service_keys:
            service_id = registry.async_get_entity_id("sensor", DOMAIN, f"{device.dsn}_{key}")
            assert service_id is not None
            service_entry = registry.async_get(service_id)
            assert service_entry is not None
            assert service_entry.disabled_by is er.RegistryEntryDisabler.INTEGRATION
            assert hass.states.get(service_id) is None

        service = {key: DelonghiServiceParameterSensor(coordinator, key) for key in service_keys}
        alarm = DelonghiDecalcificationBinarySensor(coordinator)
        for usage, code, alarms, expected_remaining in [(101, 0, 4, -1), (101, 1, 4, -1), (101, 1, 0, -1), (0, 0, 0, 100)]:
            coordinator.stable_maintenance_monitor = {"alarms": alarms}
            properties["d512_percentage_to_deca"]["value"] = usage
            properties["d580_service_parameters"]["value"]["descale_status"] = code
            coordinator.async_set_updated_data(properties)
            await hass.async_block_till_done()
            state = hass.states.get(entity_id)
            assert state is not None
            assert state.state == str(expected_remaining)
            assert alarm.is_on is bool(alarms & 4)
            assert service["service_descale_status"].native_value == code
            assert service["service_descale_progress"].native_value == 200
            assert service["service_descale_quantity"].native_value == 200
            assert service["service_descale_threshold"].native_value == 100

        coordinator.async_set_updated_data({"d512_percentage_to_deca": {"value": 110}})
        await hass.async_block_till_done()
        state = hass.states.get(entity_id)
        assert state is not None
        assert state.state == "-10"
        assert all(entity.native_value is None for entity in service.values())
        write.assert_not_awaited()
        assert await hass.config_entries.async_unload(entry.entry_id)
        await hass.async_block_till_done()
