#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import json
import logging
import math
import os
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable

import cv2
import fitz
import numpy as np
from PIL import Image
from pypdf import PdfReader, PdfWriter


DEFAULT_INPUT = Path("sources/original/理想树十年真题高考数学人教高三数学高考.pdf")


@dataclass
class PageStats:
    page_index: int
    page_number: int
    blue_ratio: float
    largest_blue_component_ratio: float
    dark_border_ratio: float
    is_blue_hit: bool
    is_strong_blue_hit: bool


@dataclass
class Segment:
    segment_id: int
    start_page: int
    end_page: int

    @property
    def page_count(self) -> int:
        return self.end_page - self.start_page + 1


def setup_logging(log_path: Path) -> None:
    log_path.parent.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        handlers=[
            logging.FileHandler(log_path, encoding="utf-8"),
            logging.StreamHandler(sys.stdout),
        ],
    )


def ensure_dirs(base_dir: Path) -> dict[str, Path]:
    dirs = {
        "base": base_dir,
        "logs": base_dir / "logs",
        "work": base_dir / "work",
        "detection": base_dir / "work" / "detection",
        "segments_raw": base_dir / "results" / "segments_raw",
        "pages_fixed": base_dir / "results" / "pages_fixed",
        "pdf_fixed": base_dir / "results" / "pdf_fixed",
    }
    for path in dirs.values():
        path.mkdir(parents=True, exist_ok=True)
    return dirs


def render_page_rgb(page: fitz.Page, dpi: int) -> np.ndarray:
    scale = dpi / 72.0
    pix = page.get_pixmap(matrix=fitz.Matrix(scale, scale), alpha=False)
    arr = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
    if pix.n == 4:
        arr = arr[:, :, :3]
    return arr


def compute_page_stats(image_rgb: np.ndarray, page_index: int) -> PageStats:
    hsv = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2HSV)
    lower = np.array([90, 35, 30], dtype=np.uint8)
    upper = np.array([140, 255, 255], dtype=np.uint8)
    blue_mask = cv2.inRange(hsv, lower, upper)

    kernel = np.ones((3, 3), np.uint8)
    blue_mask = cv2.morphologyEx(blue_mask, cv2.MORPH_OPEN, kernel)
    blue_mask = cv2.morphologyEx(blue_mask, cv2.MORPH_CLOSE, kernel)

    total_pixels = blue_mask.size
    blue_pixels = int(np.count_nonzero(blue_mask))
    blue_ratio = blue_pixels / float(total_pixels)

    largest_component_ratio = 0.0
    count, _, stats, _ = cv2.connectedComponentsWithStats(blue_mask, connectivity=8)
    if count > 1:
        largest = int(np.max(stats[1:, cv2.CC_STAT_AREA]))
        largest_component_ratio = largest / float(total_pixels)

    h, w = image_rgb.shape[:2]
    border = max(8, min(h, w) // 40)
    border_mask = np.zeros((h, w), dtype=np.uint8)
    border_mask[:border, :] = 1
    border_mask[-border:, :] = 1
    border_mask[:, :border] = 1
    border_mask[:, -border:] = 1
    gray = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2GRAY)
    dark_border_ratio = float(np.mean(gray[border_mask == 1] < 40))

    is_blue_hit = blue_ratio >= 0.0015 and largest_component_ratio >= 0.0002
    is_strong_blue_hit = blue_ratio >= 0.018 or largest_component_ratio >= 0.007
    return PageStats(
        page_index=page_index,
        page_number=page_index + 1,
        blue_ratio=blue_ratio,
        largest_blue_component_ratio=largest_component_ratio,
        dark_border_ratio=dark_border_ratio,
        is_blue_hit=is_blue_hit,
        is_strong_blue_hit=is_strong_blue_hit,
    )


def detect_segments(
    stats: list[PageStats],
    max_strong_gap: int,
    min_segment_pages: int,
) -> list[Segment]:
    strong_pages = [item.page_number for item in stats if item.is_strong_blue_hit]
    weak_hits = {item.page_number for item in stats if item.is_blue_hit}
    if not strong_pages:
        return []

    segments: list[Segment] = []
    segment_id = 1
    group_start = strong_pages[0]
    prev_strong = strong_pages[0]
    for page_num in strong_pages[1:]:
        if page_num - prev_strong <= max_strong_gap:
            prev_strong = page_num
            continue

        start_page = group_start
        end_page = prev_strong
        while start_page > 1 and start_page - 1 in weak_hits and start_page - 2 in weak_hits:
            start_page -= 1
        while end_page + 1 in weak_hits and end_page + 2 in weak_hits:
            end_page += 1

        if end_page - start_page + 1 >= min_segment_pages:
            segments.append(Segment(segment_id=segment_id, start_page=start_page, end_page=end_page))
            segment_id += 1

        group_start = page_num
        prev_strong = page_num

    start_page = group_start
    end_page = prev_strong
    while start_page > 1 and start_page - 1 in weak_hits and start_page - 2 in weak_hits:
        start_page -= 1
    while end_page + 1 in weak_hits and end_page + 2 in weak_hits:
        end_page += 1
    if end_page - start_page + 1 >= min_segment_pages:
        segments.append(Segment(segment_id=segment_id, start_page=start_page, end_page=end_page))
    return segments


def write_detection_outputs(
    detection_dir: Path, stats: list[PageStats], segments: list[Segment]
) -> None:
    csv_path = detection_dir / "page_stats.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(asdict(stats[0]).keys()))
        writer.writeheader()
        for item in stats:
            writer.writerow(asdict(item))

    json_path = detection_dir / "segments.json"
    json_payload = {
        "segments": [asdict(seg) | {"page_count": seg.page_count} for seg in segments],
        "page_count": len(stats),
    }
    json_path.write_text(json.dumps(json_payload, ensure_ascii=False, indent=2), encoding="utf-8")


def split_pdf(input_pdf: Path, output_pdf: Path, start_page: int, end_page: int) -> None:
    reader = PdfReader(str(input_pdf))
    writer = PdfWriter()
    for page_num in range(start_page - 1, end_page):
        writer.add_page(reader.pages[page_num])
    with output_pdf.open("wb") as f:
        writer.write(f)


def order_quad_points(points: np.ndarray) -> np.ndarray:
    pts = points.astype(np.float32)
    s = pts.sum(axis=1)
    diff = np.diff(pts, axis=1).reshape(-1)
    ordered = np.zeros((4, 2), dtype=np.float32)
    ordered[0] = pts[np.argmin(s)]
    ordered[2] = pts[np.argmax(s)]
    ordered[1] = pts[np.argmin(diff)]
    ordered[3] = pts[np.argmax(diff)]
    return ordered


def conservative_perspective_fix(image_rgb: np.ndarray) -> np.ndarray:
    gray = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2GRAY)
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    _, thresh = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    thresh = cv2.bitwise_not(thresh)
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (9, 9))
    closed = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel, iterations=2)
    contours, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return image_rgb

    h, w = gray.shape
    image_area = float(h * w)
    contours = sorted(contours, key=cv2.contourArea, reverse=True)
    for contour in contours[:5]:
        area = cv2.contourArea(contour)
        if area < image_area * 0.4:
            continue
        peri = cv2.arcLength(contour, True)
        approx = cv2.approxPolyDP(contour, 0.02 * peri, True)
        if len(approx) != 4:
            continue
        quad = order_quad_points(approx.reshape(4, 2))
        width_a = np.linalg.norm(quad[2] - quad[3])
        width_b = np.linalg.norm(quad[1] - quad[0])
        height_a = np.linalg.norm(quad[1] - quad[2])
        height_b = np.linalg.norm(quad[0] - quad[3])
        max_w = int(max(width_a, width_b))
        max_h = int(max(height_a, height_b))
        if max_w < 200 or max_h < 200:
            continue
        area_ratio = area / image_area
        if area_ratio < 0.65:
            continue
        dst = np.array(
            [[0, 0], [max_w - 1, 0], [max_w - 1, max_h - 1], [0, max_h - 1]],
            dtype=np.float32,
        )
        matrix = cv2.getPerspectiveTransform(quad, dst)
        warped = cv2.warpPerspective(image_rgb, matrix, (max_w, max_h), borderValue=(255, 255, 255))
        return warped
    return image_rgb


def detect_skew_angle(gray: np.ndarray) -> float:
    edges = cv2.Canny(gray, 50, 150, apertureSize=3)
    lines = cv2.HoughLinesP(
        edges, rho=1, theta=np.pi / 180.0, threshold=100, minLineLength=gray.shape[1] // 4, maxLineGap=20
    )
    if lines is None:
        return 0.0
    angles: list[float] = []
    for line in lines[:, 0, :]:
        x1, y1, x2, y2 = line.tolist()
        angle = math.degrees(math.atan2(y2 - y1, x2 - x1))
        if -15.0 <= angle <= 15.0:
            angles.append(angle)
    if not angles:
        return 0.0
    return float(np.median(angles))


def rotate_image(image_rgb: np.ndarray, angle_deg: float) -> np.ndarray:
    h, w = image_rgb.shape[:2]
    center = (w / 2.0, h / 2.0)
    matrix = cv2.getRotationMatrix2D(center, angle_deg, 1.0)
    cos = abs(matrix[0, 0])
    sin = abs(matrix[0, 1])
    bound_w = int((h * sin) + (w * cos))
    bound_h = int((h * cos) + (w * sin))
    matrix[0, 2] += (bound_w / 2) - center[0]
    matrix[1, 2] += (bound_h / 2) - center[1]
    return cv2.warpAffine(image_rgb, matrix, (bound_w, bound_h), borderValue=(255, 255, 255))


def trim_dark_borders(image_rgb: np.ndarray) -> np.ndarray:
    gray = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2GRAY)
    h, w = gray.shape
    row_dark_ratio = np.mean(gray < 40, axis=1)
    col_dark_ratio = np.mean(gray < 40, axis=0)
    row_mean = np.mean(gray, axis=1)
    col_mean = np.mean(gray, axis=0)

    top = 0
    while top < h // 6 and (row_dark_ratio[top] > 0.12 or row_mean[top] < 210):
        top += 1
    bottom = h - 1
    while bottom > h * 5 // 6 and (row_dark_ratio[bottom] > 0.12 or row_mean[bottom] < 210):
        bottom -= 1
    left = 0
    while left < w // 6 and (col_dark_ratio[left] > 0.12 or col_mean[left] < 210):
        left += 1
    right = w - 1
    while right > w * 5 // 6 and (col_dark_ratio[right] > 0.12 or col_mean[right] < 210):
        right -= 1

    if bottom - top < h * 0.5 or right - left < w * 0.5:
        return image_rgb
    return image_rgb[top : bottom + 1, left : right + 1]


def content_bbox(gray: np.ndarray, rgb: np.ndarray) -> tuple[int, int, int, int]:
    blue = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    blue_mask = cv2.inRange(blue, np.array([90, 35, 30], np.uint8), np.array([140, 255, 255], np.uint8))
    fg = ((gray < 245) | (blue_mask > 0)).astype(np.uint8) * 255
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
    fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, kernel, iterations=2)
    coords = cv2.findNonZero(fg)
    h, w = gray.shape
    if coords is None:
        return 0, 0, w, h
    x, y, bw, bh = cv2.boundingRect(coords)
    pad_x = max(10, int(w * 0.01))
    pad_y = max(10, int(h * 0.01))
    x0 = max(0, x - pad_x)
    y0 = max(0, y - pad_y)
    x1 = min(w, x + bw + pad_x)
    y1 = min(h, y + bh + pad_y)
    return x0, y0, x1, y1


def refine_bbox_by_projection(gray: np.ndarray, bbox: tuple[int, int, int, int]) -> tuple[int, int, int, int]:
    x0, y0, x1, y1 = bbox
    crop = gray[y0:y1, x0:x1]
    h, w = crop.shape
    row_ink = np.mean(crop < 245, axis=1)
    col_ink = np.mean(crop < 245, axis=0)

    top = 0
    while top < h // 8 and row_ink[top] < 0.002:
        top += 1
    bottom = h - 1
    while bottom > h * 7 // 8 and row_ink[bottom] < 0.002:
        bottom -= 1
    left = 0
    while left < w // 8 and col_ink[left] < 0.002:
        left += 1
    right = w - 1
    while right > w * 7 // 8 and col_ink[right] < 0.002:
        right -= 1

    if bottom - top < h * 0.5 or right - left < w * 0.5:
        return bbox
    return x0 + left, y0 + top, x0 + right + 1, y0 + bottom + 1


def enhance_image(image_rgb: np.ndarray) -> np.ndarray:
    lab = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2LAB)
    l, a, b = cv2.split(lab)
    # Keep enhancement conservative. Aggressive background normalization,
    # local contrast equalization and sharpening created visible haze/halos.
    p1, p99 = np.percentile(l, [1, 99])
    if p99 <= p1:
        return image_rgb
    l2 = np.interp(l, (p1, p99), (8, 248)).astype(np.uint8)
    merged = cv2.merge((l2, a, b))
    return cv2.cvtColor(merged, cv2.COLOR_LAB2RGB)


def process_page(image_rgb: np.ndarray) -> np.ndarray:
    fixed = trim_dark_borders(image_rgb)
    fixed = conservative_perspective_fix(fixed)
    gray = cv2.cvtColor(fixed, cv2.COLOR_RGB2GRAY)
    angle = detect_skew_angle(gray)
    if abs(angle) > 0.2:
        fixed = rotate_image(fixed, angle)
        fixed = trim_dark_borders(fixed)
        gray = cv2.cvtColor(fixed, cv2.COLOR_RGB2GRAY)
    x0, y0, x1, y1 = content_bbox(gray, fixed)
    x0, y0, x1, y1 = refine_bbox_by_projection(gray, (x0, y0, x1, y1))
    fixed = fixed[y0:y1, x0:x1]
    fixed = enhance_image(fixed)
    return fixed


def save_images_as_pdf(image_paths: Iterable[Path], output_pdf: Path) -> None:
    pil_images = [Image.open(path).convert("RGB") for path in image_paths]
    if not pil_images:
        raise ValueError("No images to save into PDF")
    first, rest = pil_images[0], pil_images[1:]
    first.save(output_pdf, save_all=True, append_images=rest, resolution=300.0)
    for image in pil_images:
        image.close()


def run_pipeline(args: argparse.Namespace) -> None:
    base_dir = Path(args.base_dir).resolve()
    dirs = ensure_dirs(base_dir)
    setup_logging(dirs["logs"] / "pipeline.log")

    input_pdf = Path(args.input_pdf).resolve()
    logging.info("input_pdf=%s", input_pdf)
    if not input_pdf.exists():
        raise FileNotFoundError(input_pdf)

    doc = fitz.open(input_pdf)
    page_count = doc.page_count
    logging.info("page_count=%s", page_count)

    stats: list[PageStats] = []
    for page_index in range(page_count):
        image_rgb = render_page_rgb(doc.load_page(page_index), dpi=args.detect_dpi)
        item = compute_page_stats(image_rgb, page_index)
        stats.append(item)
        if (page_index + 1) % 20 == 0 or page_index == page_count - 1:
            logging.info("detection_progress=%s/%s", page_index + 1, page_count)

    segments = detect_segments(
        stats,
        max_strong_gap=args.max_strong_gap,
        min_segment_pages=args.min_segment_pages,
    )
    write_detection_outputs(dirs["detection"], stats, segments)
    logging.info("detected_segments=%s", [asdict(seg) for seg in segments])

    if not segments:
        raise RuntimeError("No answer segments detected. Adjust thresholds and retry.")

    manifest: dict[str, object] = {
        "input_pdf": str(input_pdf),
        "page_count": page_count,
        "detect_dpi": args.detect_dpi,
        "process_dpi": args.process_dpi,
        "segments": [],
    }

    for segment in segments:
        raw_pdf = dirs["segments_raw"] / (
            f"answers_segment_{segment.segment_id:02d}_p{segment.start_page:03d}-{segment.end_page:03d}.pdf"
        )
        split_pdf(input_pdf, raw_pdf, segment.start_page, segment.end_page)
        logging.info("raw_segment_pdf=%s", raw_pdf)

        segment_pages_dir = dirs["pages_fixed"] / f"segment_{segment.segment_id:02d}"
        segment_pages_dir.mkdir(parents=True, exist_ok=True)
        processed_images: list[Path] = []

        segment_doc = fitz.open(raw_pdf)
        for local_index in range(segment_doc.page_count):
            page = segment_doc.load_page(local_index)
            image_rgb = render_page_rgb(page, dpi=args.process_dpi)
            fixed = process_page(image_rgb)
            output_png = segment_pages_dir / f"page_{local_index + 1:03d}.png"
            Image.fromarray(fixed).save(output_png)
            processed_images.append(output_png)
            if (local_index + 1) % 10 == 0 or local_index == segment_doc.page_count - 1:
                logging.info(
                    "segment=%s page_progress=%s/%s",
                    segment.segment_id,
                    local_index + 1,
                    segment_doc.page_count,
                )
        segment_doc.close()

        fixed_pdf = dirs["pdf_fixed"] / (
            f"answers_segment_{segment.segment_id:02d}_fixed_p{segment.start_page:03d}-{segment.end_page:03d}.pdf"
        )
        save_images_as_pdf(processed_images, fixed_pdf)
        logging.info("fixed_segment_pdf=%s", fixed_pdf)

        manifest["segments"].append(
            {
                **asdict(segment),
                "page_count": segment.page_count,
                "raw_pdf": str(raw_pdf),
                "fixed_pdf": str(fixed_pdf),
                "pages_dir": str(segment_pages_dir),
            }
        )

    manifest_path = dirs["base"] / "results" / "manifest.json"
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    logging.info("manifest=%s", manifest_path)


def build_argparser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Extract and process answer segments from the source PDF.")
    parser.add_argument("--input-pdf", default=str(DEFAULT_INPUT))
    parser.add_argument("--base-dir", default=str(Path(__file__).resolve().parent))
    parser.add_argument("--detect-dpi", type=int, default=110)
    parser.add_argument("--process-dpi", type=int, default=220)
    parser.add_argument("--max-strong-gap", type=int, default=2)
    parser.add_argument("--min-segment-pages", type=int, default=2)
    return parser


if __name__ == "__main__":
    run_pipeline(build_argparser().parse_args())
