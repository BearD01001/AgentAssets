#!/usr/bin/env python3
"""Validate App Store Header, Search Results, and Universal creative assets using stdlib only.

Structural checks only: does not decode pixels, validate ICC profile contents,
or replace visual and App Store Connect Device Preview verification.
"""

import argparse
import hashlib
import json
from pathlib import Path
import re
import struct
import sys
import zlib

SLOTS = {
    "header": {
        "aspect": (21, 9),
        "exact_size": (3840, 1646),
        "extensions": {".png"},
        "safe_area": {"x": 1097, "y": 493, "width": 1646, "height": 661},
    },
    "search": {
        "aspect": (3, 2),
        "min_size": (1920, 1280),
        "max_size": (3840, 2560),
        "extensions": {".png", ".jpg", ".jpeg"},
        "safe_area_ref": (3840, 2560, 836, 765, 2168, 1030),
    },
    "universal": {
        "aspect": (16, 9),
        "exact_size": (5244, 2950),
        "extensions": {".png"},
        "safe_area": {"x": 1921, "y": 660, "width": 1402, "height": 962},
    },
}

JPEG_SOF_MARKERS = {
    0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
    0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF,
}


def inspect_png(path: Path) -> dict:
    data = path.read_bytes()
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("not a PNG file")
    offset = 8
    chunks = []
    header = None
    while offset < len(data):
        if len(data) - offset < 12:
            raise ValueError("truncated chunk header")
        length = struct.unpack_from(">I", data, offset)[0]
        kind = data[offset + 4 : offset + 8]
        end = offset + 12 + length
        if end > len(data):
            raise ValueError("truncated chunk payload")
        payload = data[offset + 8 : offset + 8 + length]
        checksum = struct.unpack_from(">I", data, offset + 8 + length)[0]
        if zlib.crc32(kind + payload) & 0xFFFFFFFF != checksum:
            raise ValueError("CRC mismatch in " + kind.decode("ascii", errors="replace"))
        if not chunks and kind != b"IHDR":
            raise ValueError("IHDR must be the first chunk")
        if kind == b"IHDR":
            if header is not None or length != 13:
                raise ValueError("invalid or repeated IHDR")
            header = struct.unpack(">IIBBBBB", payload)
        chunks.append(kind)
        offset = end
        if kind == b"IEND":
            if length != 0 or offset != len(data):
                raise ValueError("invalid IEND or trailing bytes")
            break
    if not chunks or chunks[-1] != b"IEND" or b"IDAT" not in chunks or header is None:
        raise ValueError("missing image data or IEND")
    width, height, depth, color_type, compression, filter_method, interlace = header
    legal_depths = {0: {1, 2, 4, 8, 16}, 2: {8, 16}, 3: {1, 2, 4, 8}, 4: {8, 16}, 6: {8, 16}}
    if not width or not height or depth not in legal_depths.get(color_type, set()):
        raise ValueError("invalid PNG dimensions or color format")
    if compression != 0 or filter_method != 0 or interlace not in (0, 1):
        raise ValueError("unsupported PNG header values")
    return {
        "file": path.name,
        "format": "png",
        "width": width,
        "height": height,
        "bit_depth": depth,
        "color_type": color_type,
        "has_alpha_or_transparency": color_type in (4, 6) or b"tRNS" in chunks,
        "srgb_chunk_present": b"sRGB" in chunks,
        "icc_chunk_present": b"iCCP" in chunks,
        "sha256": hashlib.sha256(data).hexdigest(),
    }


def inspect_jpeg(path: Path) -> dict:
    data = path.read_bytes()
    if len(data) < 4 or data[:2] != b"\xFF\xD8":
        raise ValueError("not a JPEG file")
    offset = 2
    width = height = precision = components = None
    while offset < len(data):
        while offset < len(data) and data[offset] != 0xFF:
            offset += 1
        while offset < len(data) and data[offset] == 0xFF:
            offset += 1
        if offset >= len(data):
            break
        marker = data[offset]
        offset += 1
        if marker in (0x00, 0x01) or (0xD0 <= marker <= 0xD7) or marker == 0xD8:
            continue
        if marker == 0xD9:  # EOI
            break
        if offset + 2 > len(data):
            raise ValueError("truncated JPEG segment length")
        seg_len = struct.unpack_from(">H", data, offset)[0]
        if seg_len < 2 or offset + seg_len > len(data):
            raise ValueError("invalid JPEG segment length")
        if marker in JPEG_SOF_MARKERS:
            if seg_len < 8:
                raise ValueError("truncated JPEG SOF segment")
            precision, height, width, components = struct.unpack_from(">BHHB", data, offset + 2)
            break
        offset += seg_len
    if width is None or height is None or not width or not height:
        raise ValueError("missing JPEG SOF dimensions")
    return {
        "file": path.name,
        "format": "jpeg",
        "width": width,
        "height": height,
        "bit_depth": precision,
        "components": components,
        "has_alpha_or_transparency": False,
        "sha256": hashlib.sha256(data).hexdigest(),
    }


def inspect_image(path: Path) -> dict:
    ext = path.suffix.lower()
    if ext == ".png":
        return inspect_png(path)
    if ext in (".jpg", ".jpeg"):
        return inspect_jpeg(path)
    raise ValueError(f"unsupported file extension: {ext}")


def scaled_safe_area(slot: str | None, width: int, height: int) -> dict | None:
    if slot in ("header", "universal"):
        return SLOTS[slot]["safe_area"]
    if slot == "search":
        ref_w, ref_h, rx, ry, rw, rh = SLOTS["search"]["safe_area_ref"]
        return {
            "x": round(rx * width / ref_w),
            "y": round(ry * height / ref_h),
            "width": round(rw * width / ref_w),
            "height": round(rh * height / ref_h),
        }
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path, help="image file or single-slot directory (non-recursive)")
    parser.add_argument("--slot", choices=sorted(SLOTS), help="App Store Header & Search Results slot")
    parser.add_argument("--size", help="exact expected pixels WIDTHxHEIGHT (optional for search, required if --slot omitted)")
    parser.add_argument("--count", type=int, default=1, help="expected number of asset files when target is a directory (default: 1)")
    parser.add_argument("--manifest", type=Path, help="optional JSON report output path")
    args = parser.parse_args()

    if not args.slot and not args.size:
        parser.error("provide --slot, --size, or both")

    exact_size = None
    if args.size:
        match = re.fullmatch(r"([1-9][0-9]*)x([1-9][0-9]*)", args.size)
        if not match:
            parser.error("--size must be WIDTHxHEIGHT")
        exact_size = tuple(map(int, match.groups()))
    elif args.slot and "exact_size" in SLOTS[args.slot]:
        exact_size = SLOTS[args.slot]["exact_size"]

    if args.count < 1:
        parser.error("--count must be positive")
    if args.manifest and args.manifest.suffix.lower() != ".json":
        parser.error("--manifest must use a .json filename")
    if not args.target.exists():
        parser.error("target does not exist")

    allowed_exts = SLOTS[args.slot]["extensions"] if args.slot else {".png", ".jpg", ".jpeg"}
    if args.target.is_file():
        paths = [args.target]
        expected_count = 1
    elif args.target.is_dir():
        paths = sorted(p for p in args.target.iterdir() if p.is_file() and p.suffix.lower() in allowed_exts)
        expected_count = args.count
    else:
        parser.error("target must be a file or directory")

    errors = []
    images = []
    if len(paths) != expected_count:
        errors.append(f"Expected {expected_count} asset(s), found {len(paths)}")

    for path in paths:
        if path.suffix.lower() not in allowed_exts:
            errors.append(f"{path.name}: unsupported extension for slot {args.slot} (allowed: {sorted(allowed_exts)})")
            continue
        try:
            info = inspect_image(path)
            w, h = info["width"], info["height"]
            safe = scaled_safe_area(args.slot, w, h)
            if safe:
                info["art_safe_area"] = safe
            images.append(info)

            if info["has_alpha_or_transparency"]:
                errors.append(f"{path.name}: alpha channel or transparency is present")
            if exact_size and (w, h) != exact_size:
                errors.append(f"{path.name}: wrong size {w}x{h} (expected {exact_size[0]}x{exact_size[1]})")
            if args.slot == "search":
                min_w, min_h = SLOTS["search"]["min_size"]
                max_w, max_h = SLOTS["search"]["max_size"]
                if not (min_w <= w <= max_w and min_h <= h <= max_h):
                    errors.append(f"{path.name}: size {w}x{h} outside Search Results range {min_w}x{min_h}..{max_w}x{max_h}")
                if w * 2 != h * 3:
                    errors.append(f"{path.name}: size {w}x{h} does not match 3:2 aspect ratio")
        except (OSError, ValueError, struct.error) as exc:
            errors.append(f"{path.name}: {exc}")

    report = {
        "target": str(args.target.resolve()),
        "slot": args.slot,
        "expected_size": list(exact_size) if exact_size else None,
        "expected_count": expected_count,
        "structural_checks_passed": not errors,
        "limitations": "Does not decode pixels, validate ICC profile contents, or replace visual/Device Preview checks.",
        "images": images,
        "errors": errors,
    }
    if args.manifest:
        args.manifest.parent.mkdir(parents=True, exist_ok=True)
        args.manifest.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
