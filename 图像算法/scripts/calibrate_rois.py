from __future__ import annotations

import argparse
from pathlib import Path


def quote(value: str) -> str:
    return "'" + value.replace("'", "''") + "'"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Interactively calibrate one ROI per physical seat")
    parser.add_argument("--image", required=True, type=Path)
    parser.add_argument("--camera-id", required=True)
    parser.add_argument("--floor", required=True, type=int)
    parser.add_argument("--zone", required=True)
    parser.add_argument("--seat-ids", required=True, help="Comma-separated seat IDs in selection order")
    parser.add_argument("--output", default=Path("outputs/seat_config_rois.sql"), type=Path)
    return parser.parse_args()


def main() -> int:
    import cv2

    args = parse_args()
    seat_ids = [value.strip() for value in args.seat_ids.split(",") if value.strip()]
    if not seat_ids:
        raise ValueError("At least one seat ID is required")
    image = cv2.imread(str(args.image))
    if image is None:
        raise ValueError(f"Cannot decode image: {args.image}")

    rows = []
    print("Select each seat ROI in the requested order. Press Enter/Space to confirm and Esc when complete.")
    for seat_id in seat_ids:
        x, y, width, height = cv2.selectROI(f"Select ROI: {seat_id}", image, showCrosshair=True, fromCenter=False)
        cv2.destroyWindow(f"Select ROI: {seat_id}")
        if width <= 0 or height <= 0:
            raise RuntimeError(f"ROI selection cancelled for {seat_id}")
        rows.append((seat_id, int(x), int(y), int(x + width), int(y + height)))
        cv2.rectangle(image, (int(x), int(y)), (int(x + width), int(y + height)), (0, 200, 0), 2)
        cv2.putText(image, seat_id, (int(x), max(18, int(y) - 5)), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 200, 0), 2)
    cv2.destroyAllWindows()

    values = ",\n".join(
        f"({quote(seat_id)}, {args.floor}, {quote(args.zone)}, {quote(args.camera_id)}, {x1}, {y1}, {x2}, {y2}, 1)"
        for seat_id, x1, y1, x2, y2 in rows
    )
    sql = f"""INSERT INTO seat_config
    (seat_id, floor, zone, camera_id, roi_x1, roi_y1, roi_x2, roi_y2, is_active)
VALUES
{values}
ON DUPLICATE KEY UPDATE
    floor=VALUES(floor), zone=VALUES(zone), camera_id=VALUES(camera_id),
    roi_x1=VALUES(roi_x1), roi_y1=VALUES(roi_y1),
    roi_x2=VALUES(roi_x2), roi_y2=VALUES(roi_y2), is_active=VALUES(is_active);
"""
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(sql, encoding="utf-8")
    preview = args.output.with_suffix(".jpg")
    cv2.imwrite(str(preview), image)
    print(f"Saved SQL: {args.output}")
    print(f"Saved ROI preview: {preview}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
