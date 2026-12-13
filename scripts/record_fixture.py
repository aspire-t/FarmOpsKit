"""Record the current screen as a read-only fixture.

No taps, swipes or key events are issued. Navigate to the target page by hand,
then run this script to capture the UI hierarchy and a screenshot.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--serial", help="device serial; defaults to the first device")
    parser.add_argument("--name", required=True, help="fixture name, e.g. farm_list")
    parser.add_argument("--out", default="fixtures", help="fixtures root directory")
    parser.add_argument("--launch", help="optional package to launch before recording")
    args = parser.parse_args()

    try:
        import uiautomator2 as u2
    except ImportError:
        sys.exit("uiautomator2 is not installed; run: pip install -e '.[device]'")

    device = u2.connect(args.serial) if args.serial else u2.connect()
    if args.launch:
        device.app_start(args.launch)

    target = Path(args.out) / args.name
    target.mkdir(parents=True, exist_ok=True)

    xml = device.dump()
    (target / "screen.xml").write_text(xml, encoding="utf-8")
    device.screenshot(str(target / "screen.png"))

    meta = {
        "name": args.name,
        "recorded_at": datetime.now(timezone.utc).isoformat(),
        "serial": args.serial,
        "launched_package": args.launch,
        "foreground_package": device.app_current().get("package", ""),
        "note": "read-only capture; no input events were sent",
    }
    (target / "meta.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"fixture written to {target}")


if __name__ == "__main__":
    main()
