"""Binärsensor-Plattform für die TSUN-Inverter-Integration."""

from __future__ import annotations

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import TsunConfigEntry
from .const import CONF_DATA_SOURCE, DATA_SOURCE_CLOUD, DATA_SOURCE_MQTT
from .coordinator import TsunCoordinator
from .entity import TsunEntity
from .parser import ENTITY_SPECS, EntitySpec, specs_for_node

_PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: TsunConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Erzeugt Binärsensoren für alle bekannten Knoten."""
    coordinator: TsunCoordinator = entry.runtime_data
    specs = [spec for spec in ENTITY_SPECS if spec.platform == "binary_sensor"]
    source = entry.data.get(CONF_DATA_SOURCE, DATA_SOURCE_MQTT)
    known_nodes: set[str] = set()
    known_cloud_entities: set[tuple[str, str]] = set()

    def _add_new() -> None:
        if source == DATA_SOURCE_CLOUD:
            entities: list[TsunBinarySensor] = []
            for node, values in sorted((coordinator.data or {}).items()):
                for spec in specs:
                    key = (node, spec.suffix)
                    if spec.suffix not in values or values[spec.suffix] is None:
                        continue
                    if key in known_cloud_entities:
                        continue
                    known_cloud_entities.add(key)
                    entities.append(
                        TsunBinarySensor(coordinator, entry.entry_id, node, spec)
                    )
            if entities:
                async_add_entities(entities)
            return

        new_nodes = coordinator.new_nodes(known_nodes)
        if not new_nodes:
            return
        known_nodes.update(new_nodes)
        async_add_entities(
            [
                TsunBinarySensor(coordinator, entry.entry_id, node, spec)
                for node in sorted(new_nodes)
                for spec in specs_for_node(specs, node)
            ]
        )

    _add_new()
    entry.async_on_unload(coordinator.async_add_listener(_add_new))


class TsunBinarySensor(TsunEntity, BinarySensorEntity):
    """Binärzustand eines Knotens."""

    def __init__(
        self,
        coordinator: TsunCoordinator,
        entry_id: str,
        node_id: str,
        spec: EntitySpec,
    ) -> None:
        """Initialisiert den Binärsensor."""
        super().__init__(coordinator, entry_id, node_id, spec)
        if spec.device_class:
            self._attr_device_class = BinarySensorDeviceClass(spec.device_class)

    @property
    def is_on(self) -> bool | None:
        """Liefert den aktuellen Zustand."""
        value = (
            (self.coordinator.data or {}).get(self.node_id, {}).get(self.spec.suffix)
        )
        if value is None:
            return None
        if isinstance(value, bool):
            return value
        text = str(value).strip().lower()
        if text in {"1", "true", "online", "on", "yes"}:
            return True
        if text in {"0", "false", "offline", "off", "no", "all_offline"}:
            return False
        return None
