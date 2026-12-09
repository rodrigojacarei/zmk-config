#!/usr/bin/env python3
"""Convert a GIF/WebP animation into LVGL 1-bit indexed C arrays for zmk-nice-oled.

Inspired by: https://github.com/younes-makhchan/oled-animation (adapted for ZMK LVGL).

Usage:
  python3 scripts/gif_to_zmk_oled.py input.gif output_goku.c --width 128 --height 48 --zoom 1.35 --max-frames 24

Notes:
  - Uses Floyd-Steinberg 1-bit dithering and crops around upper-center (face focus).
  - Generates `goku_00`..`goku_XX` structs with `CONFIG_NICE_OLED_WIDGET_INVERTED` palette support.
  - Copy the generated `.c` file to `zmk-nice-oled/boards/shields/nice_oled/assets/goku.c`
    and update the frame count in `boards/shields/nice_oled/widgets/animation.c`.
"""

import argparse
from pathlib import Path
from PIL import Image, ImageSequence


def convert_gif(
    src: Path,
    dst: Path,
    fw: int = 128,
    fh: int = 48,
    zoom: float = 1.35,
    max_frames: int = 24,
    y_bias: float = 0.10,
    y_offset: int = 15,
):
    im = Image.open(src)
    all_frames = [f.convert("L") for f in ImageSequence.Iterator(im)]
    step = max(1, len(all_frames) // max_frames)
    frames = all_frames[::step][:max_frames]

    out = [
        "#include <lvgl.h>\n",
        "#ifndef LV_ATTRIBUTE_MEM_ALIGN\n#define LV_ATTRIBUTE_MEM_ALIGN\n#endif\n\n",
    ]

    for fi, f in enumerate(frames):
        w0, h0 = f.size
        target_h = min(h0, int(w0 * (fh / fw) * zoom))
        target_w = min(w0, int(target_h * (fw / fh)))
        x0 = (w0 - target_w) // 2
        y0 = min(h0 - target_h, int((h0 - target_h) * y_bias) + y_offset)
        f_crop = f.crop((x0, y0, x0 + target_w, y0 + target_h))
        rf = f_crop.resize((fw, fh), Image.Resampling.LANCZOS).convert(
            "1", dither=Image.Dither.FLOYDSTEINBERG
        )

        out.append(f"const LV_ATTRIBUTE_MEM_ALIGN uint8_t goku_{fi:02d}_map[] = {{\n")
        out.append("#if CONFIG_NICE_OLED_WIDGET_INVERTED\n")
        out.append("  0xff, 0xff, 0xff, 0xff, 0x00, 0x00, 0x00, 0xff,\n")
        out.append("#else\n")
        out.append("  0x00, 0x00, 0x00, 0xff, 0xff, 0xff, 0xff, 0xff,\n")
        out.append("#endif\n")
        for y in range(fh):
            row_bytes = []
            for bx in range(fw // 8):
                b = 0
                for bit in range(8):
                    if rf.getpixel((bx * 8 + bit, y)) > 0:
                        b |= 1 << (7 - bit)
                row_bytes.append(f"0x{b:02x}")
            out.append("  " + ", ".join(row_bytes) + ",\n")
        out.append("};\n\n")
        out.append(f"const lv_img_dsc_t goku_{fi:02d} = {{\n")
        out.append("  .header.cf = LV_IMG_CF_INDEXED_1BIT,\n")
        out.append("  .header.always_zero = 0,\n")
        out.append("  .header.reserved = 0,\n")
        out.append(f"  .header.w = {fw},\n")
        out.append(f"  .header.h = {fh},\n")
        out.append(f"  .data_size = {8 + (fw // 8) * fh},\n")
        out.append(f"  .data = goku_{fi:02d}_map,\n")
        out.append("};\n\n")

    dst.write_text("".join(out), encoding="utf-8")
    print(f"Generated {dst} with {len(frames)} frames ({fw}x{fh}).")


def main():
    p = argparse.ArgumentParser(description="Convert GIF/WebP to ZMK nice_oled C asset.")
    p.add_argument("input", type=Path, help="Input GIF or WebP path")
    p.add_argument("output", type=Path, help="Output C file path")
    p.add_argument("--width", type=int, default=128)
    p.add_argument("--height", type=int, default=48)
    p.add_argument("--zoom", type=float, default=1.35)
    p.add_argument("--max-frames", type=int, default=24)
    p.add_argument("--y-bias", type=float, default=0.10)
    p.add_argument("--y-offset", type=int, default=15)
    args = p.parse_args()
    convert_gif(
        args.input,
        args.output,
        fw=args.width,
        fh=args.height,
        zoom=args.zoom,
        max_frames=args.max_frames,
        y_bias=args.y_bias,
        y_offset=args.y_offset,
    )


if __name__ == "__main__":
    main()
