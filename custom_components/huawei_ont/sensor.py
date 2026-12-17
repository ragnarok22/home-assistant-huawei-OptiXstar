from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.const import (
    EntityCategory,
    PERCENTAGE,
    UnitOfElectricCurrent,
    UnitOfElectricPotential,
    UnitOfTemperature,
)
from .entity import RouterEntity

# Optical dBm is an absolute power level. Wi-Fi signal strength is a different quantity.
SENSORS = {
    "packet_loss": (PERCENTAGE, None, "mdi:chart-bell-curve"),
    "round_trip_time": ("ms", SensorDeviceClass.DURATION, "mdi:timer-outline"),
    "last_detail": (None, SensorDeviceClass.TIMESTAMP, "mdi:clock-check-outline"),
    "cpu": (PERCENTAGE, None, "mdi:cpu-64-bit"),
    "memory": (PERCENTAGE, None, "mdi:memory"),
    "link_status": (None, None, "mdi:transit-connection-variant"),
    "pon": (None, None, "mdi:connection"),
    "tx": ("dBm", None, "mdi:upload-network"),
    "rx": ("dBm", None, "mdi:download-network"),
    "temperature": (
        UnitOfTemperature.CELSIUS,
        SensorDeviceClass.TEMPERATURE,
        "mdi:thermometer",
    ),
    "voltage": (
        UnitOfElectricPotential.MILLIVOLT,
        SensorDeviceClass.VOLTAGE,
        "mdi:flash",
    ),
    "bias": (
        UnitOfElectricCurrent.MILLIAMPERE,
        SensorDeviceClass.CURRENT,
        "mdi:current-dc",
    ),
    "wifi_clients": (None, None, "mdi:wifi"),
    "wired_clients": (None, None, "mdi:ethernet"),
}


async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = entry.runtime_data
    skip = (
        {"wifi_clients", "wired_clients"}
        if coordinator.sample.read_only
        else {"link_status"}
    )
    async_add_entities(
        RouterSensor(coordinator, key) for key in SENSORS if key not in skip
    )


class RouterSensor(RouterEntity, SensorEntity):
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator, key):
        super().__init__(coordinator, key)
        self.key = key
        (
            self._attr_native_unit_of_measurement,
            self._attr_device_class,
            self._attr_icon,
        ) = SENSORS[key]
        if key not in {"pon", "last_detail", "link_status"}:
            self._attr_state_class = SensorStateClass.MEASUREMENT

    @property
    def available(self):
        if self.key in {"packet_loss", "round_trip_time", "last_detail"}:
            return (
                self.coordinator.last_update_success and self.native_value is not None
            )
        return (
            super().available
            and self.coordinator.fresh
            and self.native_value is not None
        )

    @property
    def native_value(self):
        if self.key == "last_detail":
            return self.coordinator.last_detail
        if self.key in {"packet_loss", "round_trip_time"}:
            return self.coordinator.ping_values.get(self.key)
        return self.coordinator.sample.values.get(self.key)
