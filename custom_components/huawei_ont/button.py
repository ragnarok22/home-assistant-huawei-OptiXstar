from homeassistant.components.button import ButtonDeviceClass, ButtonEntity
from homeassistant.const import EntityCategory
from .entity import RouterEntity


async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = entry.runtime_data
    buttons = [RouterButton(coordinator, "refresh")]
    if not coordinator.sample.read_only:
        buttons.append(RouterButton(coordinator, "reboot"))
    async_add_entities(buttons)


class RouterButton(RouterEntity, ButtonEntity):
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator, key):
        super().__init__(coordinator, key)
        self.key = key
        self._attr_icon = "mdi:refresh" if key == "refresh" else "mdi:restart"
        if key == "reboot":
            self._attr_device_class = ButtonDeviceClass.RESTART

    @property
    def available(self):
        return self.key == "refresh" or super().available

    async def async_press(self):
        await self.coordinator.action(self.key)
