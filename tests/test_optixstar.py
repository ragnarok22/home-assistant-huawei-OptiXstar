"""Read-only behavior in the Home Assistant integration, without a real ONT."""

import asyncio
from time import monotonic
from types import SimpleNamespace
from unittest import IsolatedAsyncioTestCase
from unittest.mock import AsyncMock, Mock, patch

from homeassistant.const import Platform
from homeassistant.exceptions import HomeAssistantError

from custom_components import huawei_ont
from custom_components.huawei_ont import binary_sensor, button, sensor
from custom_components.huawei_ont.coordinator import Coordinator
from custom_components.huawei_ont.router import RouterError, SessionBusy, Snapshot


class ReadOnlyTests(IsolatedAsyncioTestCase):
    def setUp(self):
        self.sample = Snapshot(
            "test",
            "HG8145X6-12",
            "A",
            "test",
            {"los": False, "rx": -12.9},
            {},
            {},
            None,
        )
        self.entry = SimpleNamespace(
            data={},
            options={"restart_enabled": True},
            unique_id="test",
            add_update_listener=Mock(),
            async_on_unload=Mock(),
        )
        self.coordinator = SimpleNamespace(
            sample=self.sample,
            online=True,
            fresh=True,
            last_update_success=True,
            async_config_entry_first_refresh=AsyncMock(),
            router=SimpleNamespace(address="http://example.invalid"),
            config_entry=self.entry,
            hass=Mock(),
        )
        self.entry.runtime_data = self.coordinator

    async def test_platforms_and_no_schedule_even_with_old_options(self):
        hass = SimpleNamespace(data={}, config_entries=AsyncMock())
        with (
            patch.object(huawei_ont, "Coordinator", return_value=self.coordinator),
            patch.object(huawei_ont, "async_track_time_change") as schedule,
        ):
            await huawei_ont.async_setup_entry(hass, self.entry)
            await huawei_ont.async_unload_entry(hass, self.entry)
        schedule.assert_not_called()
        platforms = [Platform.BINARY_SENSOR, Platform.SENSOR, Platform.BUTTON]
        hass.config_entries.async_forward_entry_setups.assert_awaited_once_with(
            self.entry, platforms
        )
        hass.config_entries.async_unload_platforms.assert_awaited_once_with(
            self.entry, platforms
        )
        with self.assertRaises(HomeAssistantError):
            await Coordinator.action(self.coordinator, "reboot")

    async def test_refresh_only_and_alarm_availability(self):
        entities = []
        for platform in (binary_sensor, button, sensor):
            await platform.async_setup_entry(None, self.entry, entities.extend)
        self.assertEqual(
            [e.key for e in entities if isinstance(e, button.RouterButton)], ["refresh"]
        )
        keys = {e.key for e in entities if isinstance(e, sensor.RouterSensor)}
        self.assertIn("link_status", keys)
        self.assertFalse({"wired_clients", "wifi_clients"} & keys)
        alarm = next(e for e in entities if isinstance(e, binary_sensor.LossOfSignal))
        self.assertTrue(alarm.available)
        self.assertIs(alarm.is_on, False)
        self.sample.values["los"] = True
        self.assertIs(alarm.is_on, True)
        self.coordinator.fresh = False
        self.assertFalse(alarm.available)
        self.coordinator.fresh = True
        self.sample.values.clear()
        self.assertFalse(alarm.available)

    async def test_poll_every_interval_and_discard_stale_data(self):
        c = self.coordinator
        c._first = False
        c.guard = asyncio.Lock()
        c._measure_lan = AsyncMock()
        c.last_read = monotonic()
        c._read = AsyncMock(side_effect=[SessionBusy(), RouterError(), None])
        await Coordinator._async_update_data(c)
        self.assertTrue(c.online)
        self.assertIsNone(c.last_read)
        await Coordinator._async_update_data(c)
        self.assertFalse(c.online)
        await Coordinator._async_update_data(c)
        self.assertEqual(c._read.await_count, 3)

    async def test_failed_manual_refresh_clears_freshness(self):
        c = self.coordinator
        c.guard = asyncio.Lock()
        c.last_read = monotonic()
        c._read = AsyncMock(side_effect=SessionBusy())
        c.async_set_updated_data = Mock()
        with self.assertRaises(HomeAssistantError):
            await Coordinator.action(c, "refresh")
        self.assertIsNone(c.last_read)
        self.assertTrue(c.online)
        c.async_set_updated_data.assert_called_once_with(self.sample)
