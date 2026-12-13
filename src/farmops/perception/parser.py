from __future__ import annotations

import re
from dataclasses import dataclass
from xml.etree import ElementTree as ET

_BOUNDS_RE = re.compile(r"\[(-?\d+),(-?\d+)\]\[(-?\d+),(-?\d+)\]")


@dataclass(frozen=True)
class UIElement:
    text: str
    content_desc: str
    resource_id: str
    class_name: str
    bounds: tuple[int, int, int, int]
    clickable: bool
    enabled: bool
    scrollable: bool
    path: str
    index: int

    @property
    def parent_path(self) -> str:
        return self.path.rsplit("/", 1)[0]


@dataclass(frozen=True)
class ScreenSnapshot:
    elements: tuple[UIElement, ...]
    raw_xml: str
    source: str = "device"
    image_path: str | None = None

    def texts(self) -> tuple[str, ...]:
        return tuple(e.text.strip() for e in self.elements if e.text.strip())


def _parse_bounds(value: str) -> tuple[int, int, int, int]:
    match = _BOUNDS_RE.search(value or "")
    if not match:
        return (0, 0, 0, 0)
    return tuple(int(part) for part in match.groups())


def _as_bool(value: str | None) -> bool:
    return (value or "").strip().lower() == "true"


def parse_dump(
    xml: str, *, source: str = "device", image_path: str | None = None
) -> ScreenSnapshot:
    """Flatten a uiautomator XML dump into ordered UIElement records."""
    root = ET.fromstring(xml)
    elements: list[UIElement] = []
    counter = 0

    def walk(parent: ET.Element, parent_path: str) -> None:
        nonlocal counter
        nodes = [child for child in parent if child.tag.lower() == "node"]
        for position, node in enumerate(nodes):
            path = f"{parent_path}/{position}"
            elements.append(
                UIElement(
                    text=node.get("text", "") or "",
                    content_desc=node.get("content-desc", "") or "",
                    resource_id=node.get("resource-id", "") or "",
                    class_name=node.get("class", "") or "",
                    bounds=_parse_bounds(node.get("bounds", "")),
                    clickable=_as_bool(node.get("clickable")),
                    enabled=_as_bool(node.get("enabled")),
                    scrollable=_as_bool(node.get("scrollable")),
                    path=path,
                    index=counter,
                )
            )
            counter += 1
            walk(node, path)

    walk(root, "")
    return ScreenSnapshot(
        elements=tuple(elements), raw_xml=xml, source=source, image_path=image_path
    )
