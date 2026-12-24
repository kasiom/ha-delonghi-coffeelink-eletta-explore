"""Descale alarms must report the machine bit, never a usage estimate."""

from __future__ import annotations

import pytest
from test_reliability import _coordinator, binary_sensor_module


@pytest.mark.parametrize("percentage", [0, 89, 90, 99, 100, 101, 110, None, "invalid", 90.5, True])
@pytest.mark.parametrize(
    "alarms,expected",
    [(0, False), (1 << 2, True), (1 << 1, False), (1 << 3, False), ((1 << 2) | (1 << 3), True)],
)
def test_descale_alarm_follows_machine_bit_regardless_of_percentage(percentage, alarms, expected):
    coordinator, _client = _coordinator("DL-striker-cb")
    coordinator.stable_maintenance_monitor = {"alarms": alarms}
    coordinator.data = {"d512_percentage_to_deca": {"value": percentage}}
    sensor = binary_sensor_module.DelonghiDecalcificationBinarySensor(coordinator)

    assert sensor.available is True
    assert sensor.is_on is expected
    assert sensor.extra_state_attributes["descale_alarm"] is expected


@pytest.mark.parametrize("alarms,expected", [(0, False), (1 << 2, True)])
def test_descale_alarm_does_not_require_usage_property(alarms, expected):
    coordinator, _client = _coordinator("DL-striker-cb")
    coordinator.stable_maintenance_monitor = {"alarms": alarms}
    coordinator.data = {}
    sensor = binary_sensor_module.DelonghiDecalcificationBinarySensor(coordinator)

    assert sensor.is_on is expected
    assert sensor.extra_state_attributes == {"descale_alarm": expected}


@pytest.mark.parametrize("percentage", [90, 100, 101, 110])
def test_descale_alarm_clears_without_percentage_reset(percentage):
    coordinator, _client = _coordinator("DL-striker-cb")
    coordinator.stable_maintenance_monitor = {"alarms": 1 << 2}
    coordinator.data = {"d512_percentage_to_deca": {"value": percentage}}
    sensor = binary_sensor_module.DelonghiDecalcificationBinarySensor(coordinator)

    assert sensor.is_on is True
    coordinator.stable_maintenance_monitor = {"alarms": 0}
    assert sensor.is_on is False
    assert sensor.extra_state_attributes == {"descale_alarm": False, "decalc_percentage": percentage}


@pytest.mark.parametrize("monitor", [None, {}, {"status": 7}])
@pytest.mark.parametrize("percentage", [90, 100, 101, 110])
def test_descale_alarm_is_unknown_without_machine_alarm_data(monitor, percentage):
    coordinator, _client = _coordinator("DL-striker-cb")
    coordinator.stable_maintenance_monitor = monitor
    coordinator.data = {"d512_percentage_to_deca": {"value": percentage}}
    sensor = binary_sensor_module.DelonghiDecalcificationBinarySensor(coordinator)

    assert sensor.available is False
    assert sensor.is_on is None
    assert sensor.extra_state_attributes == {}


@pytest.mark.parametrize("stable_alarms,transient_alarms,expected", [(0, 1 << 2, False), (1 << 2, 0, True)])
def test_descale_alarm_keeps_using_stable_machine_monitor(stable_alarms, transient_alarms, expected):
    coordinator, _client = _coordinator("DL-striker-cb")
    coordinator.stable_maintenance_monitor = {"alarms": stable_alarms}
    coordinator.monitor = {"alarms": transient_alarms}
    sensor = binary_sensor_module.DelonghiDecalcificationBinarySensor(coordinator)

    assert sensor.is_on is expected


def test_descale_percentage_remains_a_diagnostic_attribute_not_an_alarm_trigger():
    coordinator, _client = _coordinator("DL-striker-cb")
    coordinator.stable_maintenance_monitor = {"alarms": 0}
    coordinator.data = {"d512_percentage_to_deca": {"value": "90"}}
    sensor = binary_sensor_module.DelonghiDecalcificationBinarySensor(coordinator)

    assert sensor.is_on is False
    assert sensor.extra_state_attributes == {"descale_alarm": False, "decalc_percentage": 90}
    assert sensor._attr_unique_id.endswith("_decalcification_needed")
