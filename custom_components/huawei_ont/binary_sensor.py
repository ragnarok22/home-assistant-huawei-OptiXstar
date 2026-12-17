from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.const import EntityCategory
from .entity import RouterEntity


async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = entry.runtime_data
    entities = [Reachable(coordinator, "reachable")]
    if coordinator.sample.read_only:
        entities.append(LossOfSignal(coordinator, "los"))
    async_add_entities(entities)


class LossOfSignal(RouterEntity, BinarySensorEntity):
    """Use only the explicit alarm bit, never infer LOS from failed polling."""

    _attr_device_class = BinarySensorDeviceClass.PROBLEM
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def available(self):
        return super().available and self.coordinator.fresh and self.is_on is not None

    @property
    def is_on(self):
        return self.coordinator.sample.values.get("los")


class Reachable(RouterEntity, BinarySensorEntity):
    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def available(self):
        return self.coordinator.last_update_success

    @property
    def is_on(self):
        return self.coordinator.online
