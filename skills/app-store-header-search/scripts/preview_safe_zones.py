#!/usr/bin/env python3
"""Render a safe-zone visual QA contact sheet for Header, Search Results, and Universal assets on macOS."""

import argparse
import base64
import re
import subprocess
import tempfile
from pathlib import Path
from xml.sax.saxutils import escape

CROP_SWIFT = r"""
import CoreGraphics
import Foundation
import ImageIO
import UniformTypeIdentifiers

guard CommandLine.arguments.count == 7,
      let x = Int(CommandLine.arguments[3]),
      let y = Int(CommandLine.arguments[4]),
      let w = Int(CommandLine.arguments[5]),
      let h = Int(CommandLine.arguments[6])
else {
    fputs("Usage: crop input output x y w h\n", stderr)
    exit(2)
}

let inputURL = URL(fileURLWithPath: CommandLine.arguments[1])
let outputURL = URL(fileURLWithPath: CommandLine.arguments[2])
guard let src = CGImageSourceCreateWithURL(inputURL as CFURL, nil),
      let img = CGImageSourceCreateImageAtIndex(src, 0, nil),
      let cropped = img.cropping(to: CGRect(x: x, y: y, width: w, height: h)),
      let dest = CGImageDestinationCreateWithURL(outputURL as CFURL, UTType.jpeg.identifier as CFString, 1, nil)
else {
    exit(1)
}
CGImageDestinationAddImage(dest, cropped, [kCGImageDestinationLossyCompressionQuality: 0.90] as CFDictionary)
guard CGImageDestinationFinalize(dest) else { exit(1) }
"""


def sips_dimensions(path: Path) -> tuple[int, int]:
    out = subprocess.check_output(["sips", "-g", "pixelWidth", "-g", "pixelHeight", str(path)], text=True)
    w_match = re.search(r"pixelWidth:\s*(\d+)", out)
    h_match = re.search(r"pixelHeight:\s*(\d+)", out)
    if not w_match or not h_match:
        raise RuntimeError(f"Could not read image dimensions via sips: {path}")
    return int(w_match.group(1)), int(h_match.group(1))


def jpg_b64(src: Path, tmp: Path, max_dim: int) -> str:
    subprocess.run(
        ["sips", "-Z", str(max_dim), "-s", "format", "jpeg", "-s", "formatOptions", "88", str(src), "--out", str(tmp)],
        check=True,
        stdout=subprocess.DEVNULL,
    )
    return f"data:image/jpeg;base64,{base64.b64encode(tmp.read_bytes()).decode('ascii')}"


def crop_b64(crop_bin: Path, src: Path, tmp: Path, rect: tuple[int, int, int, int]) -> str:
    x, y, w, h = rect
    subprocess.run([str(crop_bin), str(src), str(tmp), str(x), str(y), str(w), str(h)], check=True)
    return f"data:image/jpeg;base64,{base64.b64encode(tmp.read_bytes()).decode('ascii')}"


def safe_overlay(x: float, y: float, w: float, h: float, full_w: int, full_h: int, rect: tuple[int, int, int, int]) -> str:
    rx, ry, rw, rh = rect
    sx = x + w * (rx / full_w)
    sy = y + h * (ry / full_h)
    sw = w * (rw / full_w)
    sh = h * (rh / full_h)
    return (
        f'<rect x="{sx:.1f}" y="{sy:.1f}" width="{sw:.1f}" height="{sh:.1f}" '
        f'fill="none" stroke="#D9480F" stroke-width="2.5" stroke-dasharray="10 6"/>'
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--header", type=Path, help="Header asset path (3840x1646)")
    parser.add_argument("--search", type=Path, help="Search Results asset path (3:2, 1920x1280..3840x2560)")
    parser.add_argument("--universal", type=Path, help="Universal asset path (5244x2950)")
    parser.add_argument("--title", default="App Store Header & Search Results", help="Contact sheet heading")
    parser.add_argument("--out", type=Path, required=True, help="Output PNG path")
    args = parser.parse_args()

    if not any((args.header, args.search, args.universal)):
        parser.error("provide at least one of --header, --search, or --universal")

    entries = []
    if args.header:
        w, h = sips_dimensions(args.header)
        sx, sy, sw, sh = round(1097 * w / 3840), round(493 * h / 1646), round(1646 * w / 3840), round(661 * h / 1646)
        entries.append(("header", args.header, w, h, (sx, sy, sw, sh), f"PRODUCT PAGE HEADER ({w} × {h}, 21:9)"))
    if args.search:
        w, h = sips_dimensions(args.search)
        sx, sy, sw, sh = round(836 * w / 3840), round(765 * h / 2560), round(2168 * w / 3840), round(1030 * h / 2560)
        entries.append(("search", args.search, w, h, (sx, sy, sw, sh), f"SEARCH RESULTS ({w} × {h}, 3:2)"))
    if args.universal:
        w, h = sips_dimensions(args.universal)
        sx, sy, sw, sh = round(1921 * w / 5244), round(660 * h / 2950), round(1402 * w / 5244), round(962 * h / 2950)
        entries.append(("universal", args.universal, w, h, (sx, sy, sw, sh), f"UNIVERSAL ASSET ({w} × {h}, 16:9)"))

    canvas_w = 1920
    y_cursor = 104
    parts = []

    with tempfile.TemporaryDirectory() as temp:
        tmp_dir = Path(temp)
        crop_src = tmp_dir / "crop.swift"
        crop_bin = tmp_dir / "crop"
        crop_src.write_text(CROP_SWIFT, encoding="utf-8")
        subprocess.run(["swiftc", str(crop_src), "-o", str(crop_bin)], check=True)

        for idx, (kind, src, w, h, safe_rect, label) in enumerate(entries):
            full_b64 = jpg_b64(src, tmp_dir / f"full-{idx}.jpg", 1200)
            safe_b64 = crop_b64(crop_bin, src, tmp_dir / f"safe-{idx}.jpg", safe_rect)

            disp_w = 940 if kind != "search" else 900
            disp_h = round(disp_w * h / w)
            safe_w = 800
            safe_h = round(safe_w * safe_rect[3] / safe_rect[2])

            parts.append(
                f'<text x="48" y="{y_cursor}" font-family="Helvetica Neue" font-size="18" font-weight="700" letter-spacing="1.4" fill="#B86220">'
                f'{escape(label)} — SAFE AREA: {safe_rect[2]} × {safe_rect[3]} AT ({safe_rect[0]}, {safe_rect[1]})</text>'
            )
            parts.append(
                f'<text x="1056" y="{y_cursor}" font-family="Helvetica Neue" font-size="18" font-weight="700" letter-spacing="1.4" fill="#B86220">'
                f'SAFE AREA CROP ({safe_rect[2]} × {safe_rect[3]})</text>'
            )
            img_y = y_cursor + 18
            parts.append(f'<image x="48" y="{img_y}" width="{disp_w}" height="{disp_h}" xlink:href="{full_b64}"/>')
            parts.append(safe_overlay(48, img_y, disp_w, disp_h, w, h, safe_rect))
            parts.append(f'<image x="1056" y="{img_y}" width="{safe_w}" height="{safe_h}" xlink:href="{safe_b64}"/>')

            row_bottom = img_y + max(disp_h, safe_h)
            if kind == "search":
                thumb_y = img_y + safe_h + 34
                thumb_w, thumb_h = 380, round(380 * safe_rect[3] / safe_rect[2])
                parts.append(f'<image x="1056" y="{thumb_y}" width="{thumb_w}" height="{thumb_h}" xlink:href="{safe_b64}"/>')
                parts.append(
                    f'<text x="{1056 + thumb_w + 22}" y="{thumb_y + thumb_h / 2 + 6:.0f}" font-family="Helvetica Neue" font-size="16" font-weight="600" fill="#685240">'
                    f'Compact Search Card Thumbnail ({thumb_w} × {thumb_h})</text>'
                )
                row_bottom = max(row_bottom, thumb_y + thumb_h)

            y_cursor = row_bottom + 68

        canvas_h = y_cursor - 12
        svg_doc = "\n".join([
            f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{canvas_w}" height="{canvas_h}">',
            f'<rect width="{canvas_w}" height="{canvas_h}" fill="#F4ECE2"/>',
            f'<text x="48" y="56" font-family="Helvetica Neue" font-size="30" font-weight="700" fill="#2A1D13">{escape(args.title)}</text>',
            *parts,
            '</svg>',
        ])
        svg_file = tmp_dir / "preview.svg"
        svg_file.write_text(svg_doc, encoding="utf-8")
        args.out.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["sips", "-s", "format", "png", str(svg_file), "--out", str(args.out)], check=True, stdout=subprocess.DEVNULL)
        print(args.out)


if __name__ == "__main__":
    main()
