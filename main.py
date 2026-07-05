#!/usr/bin/env python3
"""Генератор QR-кодов для печати в фотоальбоме."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import qrcode
from PIL import Image
from qrcode.constants import ERROR_CORRECT_H, ERROR_CORRECT_L, ERROR_CORRECT_M, ERROR_CORRECT_Q

ERROR_LEVELS = {
    "L": ERROR_CORRECT_L,
    "M": ERROR_CORRECT_M,
    "Q": ERROR_CORRECT_Q,
    "H": ERROR_CORRECT_H,
}


def cm_to_pixels(size_cm: float, dpi: int) -> int:
    """Переводит размер в сантиметрах в пиксели для заданного DPI."""
    return round(size_cm / 2.54 * dpi)


def sanitize_filename(name: str) -> str:
    """Делает имя файла безопасным для файловой системы."""
    name = name.strip()
    name = re.sub(r"[^\w\-.]+", "_", name, flags=re.UNICODE)
    return name.strip("._") or "qr"


def parse_url_line(line: str, line_no: int) -> tuple[str, str] | None:
    """
    Разбирает строку из файла.

    Поддерживаемые форматы:
      https://example.com
      имя|https://example.com
      имя,https://example.com
      имя https://example.com
    """
    line = line.strip()
    if not line or line.startswith("#"):
        return None

    for sep in ("|", ",", "\t"):
        if sep in line:
            name, url = line.split(sep, 1)
            return sanitize_filename(name), url.strip()

    parts = line.split(None, 1)
    if len(parts) == 2 and parts[1].startswith(("http://", "https://")):
        return sanitize_filename(parts[0]), parts[1]

    return f"qr_{line_no:03d}", line


def load_urls(path: Path) -> list[tuple[str, str]]:
    """Загружает URL из текстового файла."""
    entries: list[tuple[str, str]] = []
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        parsed = parse_url_line(line, line_no)
        if parsed:
            entries.append(parsed)
    return entries


def generate_qr(
    url: str,
    output_path: Path,
    *,
    size_cm: float,
    dpi: int,
    border: int,
    error_level: str,
) -> None:
    """Генерирует один QR-код с точным размером для печати."""
    target_px = cm_to_pixels(size_cm, dpi)

    qr = qrcode.QRCode(
        version=None,
        error_correction=ERROR_LEVELS[error_level],
        box_size=10,
        border=border,
    )
    qr.add_data(url)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white").convert("RGB")
    img = img.resize((target_px, target_px), Image.Resampling.NEAREST)
    img.save(output_path, dpi=(dpi, dpi))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Генерация QR-кодов для печати в фотоальбоме.",
    )
    parser.add_argument(
        "-i",
        "--input",
        type=Path,
        help="Файл со списком URL (по одному на строку)",
    )
    parser.add_argument(
        "-u",
        "--url",
        action="append",
        default=[],
        metavar="URL",
        help="URL для генерации (можно указать несколько раз)",
    )
    parser.add_argument(
        "-o",
        "--output-dir",
        type=Path,
        default=Path("output"),
        help="Папка для сохранения PNG (по умолчанию: output)",
    )
    parser.add_argument(
        "-s",
        "--size-cm",
        type=float,
        default=2.5,
        metavar="CM",
        help="Размер QR-кода в см (по умолчанию: 2.5 — для фотоальбома)",
    )
    parser.add_argument(
        "--dpi",
        type=int,
        default=300,
        help="Разрешение для печати (по умолчанию: 300)",
    )
    parser.add_argument(
        "--border",
        type=int,
        default=4,
        help="Тихая зона в модулях QR (по умолчанию: 4)",
    )
    parser.add_argument(
        "--error-level",
        choices=sorted(ERROR_LEVELS),
        default="H",
        help="Коррекция ошибок: L/M/Q/H (по умолчанию: H — для печати)",
    )
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    if not args.input and not args.url:
        parser.error("Укажите --input или --url")

    entries: list[tuple[str, str]] = []

    if args.input:
        if not args.input.is_file():
            print(f"Файл не найден: {args.input}", file=sys.stderr)
            return 1
        entries.extend(load_urls(args.input))

    for i, url in enumerate(args.url, start=1):
        entries.append((f"qr_{len(entries) + i:03d}", url))

    if not entries:
        print("Нет URL для генерации.", file=sys.stderr)
        return 1

    args.output_dir.mkdir(parents=True, exist_ok=True)
    target_px = cm_to_pixels(args.size_cm, args.dpi)

    print(f"Размер: {args.size_cm}×{args.size_cm} см @ {args.dpi} DPI → {target_px}×{target_px} px")
    print(f"Генерация {len(entries)} QR-код(ов) в {args.output_dir}/")

    used_names: set[str] = set()
    for name, url in entries:
        filename = name
        counter = 2
        while filename in used_names:
            filename = f"{name}_{counter}"
            counter += 1
        used_names.add(filename)

        output_path = args.output_dir / f"{filename}.png"
        generate_qr(
            url,
            output_path,
            size_cm=args.size_cm,
            dpi=args.dpi,
            border=args.border,
            error_level=args.error_level,
        )
        print(f"  ✓ {output_path.name}  ←  {url}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
