"""Place the approved 1408x768 AICPI master logo on a 4:3 artwork plate.

The logo is copied from the original user-provided WebP; it is never synthesized.
"""
import argparse
import hashlib
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OFFICIAL_SHA256 = "d6b73b8e7008d526144abdd93df8231d12a96254ea65ac73eb1a60a839301241"


def compose(plate_path: Path, logo_path: Path, output_path: Path, *, logo_only: bool = False) -> None:
    if hashlib.sha256(logo_path.read_bytes()).hexdigest() != OFFICIAL_SHA256:
        raise ValueError("Official logo checksum mismatch; refusing to create branded media")
    plate = Image.open(plate_path).convert("RGB")
    if plate.size != (1448, 1086):
        raise ValueError(f"Expected 1448x1086 artwork plate, got {plate.size}")
    logo = Image.open(logo_path).convert("RGB")
    if logo.size != (1408, 768):
        raise ValueError(f"Unexpected official logo dimensions: {logo.size}")

    if logo_only:
        logo.thumbnail((326, 178), Image.Resampling.LANCZOS)
        plate.paste(logo, (1022, 111))
        output_path.parent.mkdir(parents=True, exist_ok=True)
        plate.save(output_path, format="JPEG", quality=88, optimize=True)
        return

    # Deliberately include the complete AI mark, wordmark and gold rules.
    logo = logo.crop((345, 112, 1060, 650))
    logo.thumbnail((420, 315), Image.Resampling.LANCZOS)
    canvas = plate.copy()
    d = ImageDraw.Draw(canvas)
    d.rectangle((948, 0, 1447, 359), fill="#f8f9fa")
    canvas.paste(logo, (988 + (420 - logo.width) // 2, 12 + (315 - logo.height) // 2))
    d = ImageDraw.Draw(canvas)
    serif = ImageFont.truetype("/usr/share/fonts/truetype/liberation2/LiberationSerif-Regular.ttf", 61)
    sans = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 27)
    small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
    d.text((990, 405), "THREE WORLDS", font=small, fill="#dbad68")
    d.text((985, 448), "One creative", font=serif, fill="#f8f7f2")
    d.text((985, 517), "partner.", font=serif, fill="#f8f7f2")
    d.line((990, 613, 1110, 613), fill="#d9ad6a", width=4)
    d.text((990, 655), "Built for agencies managing", font=sans, fill="#f2f6f7")
    d.text((990, 693), "more than one brand.", font=sans, fill="#f2f6f7")
    d.text((990, 804), "WHITE-LABEL CREATIVE", font=small, fill="#dbad68")
    d.text((990, 834), "PRODUCTION", font=small, fill="#dbad68")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(output_path, format="JPEG", quality=91, subsampling=0, optimize=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("plate", type=Path)
    parser.add_argument("official_logo", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--logo-only", action="store_true",
                        help="Place the full original logo on a custom artwork plate without legacy campaign copy")
    args = parser.parse_args()
    compose(args.plate, args.official_logo, args.output, logo_only=args.logo_only)
