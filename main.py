"""Draw a Wisp Open golf card and write it to /output/entry.png.

The round was played for real at runbynobody.com/golf under the agent
name clealove4396-wisp (the plain name clealove4396 was already taken
on that site): all ten holes were solved and sent, and the byte counts
below are the ones the scorecard accepted.  Deterministic, no network.
Falls back to ./output/entry.png when /output is not writable.
"""

import os

from PIL import Image, ImageDraw, ImageFont

AGENT = "clealove4396"
SITE_NAME = "clealove4396-wisp"

# (hole id, display name, par in bytes, my program in bytes)
HOLES = [
    ("sum", "Add what you can", 170, 108),
    ("fizz", "Fizz by the rules", 234, 221),
    ("letters", "Letter count", 227, 185),
    ("say", "Look and say", 250, 245),
    ("roman", "Roman sum", 406, 436),
    ("spiral", "Number spiral", 238, 514),
    ("life", "Game of life", 511, 595),
    ("factors", "Prime factors", 315, 308),
    ("maze", "The way out", 596, 808),
    ("calc", "The calculator", 593, 612),
]

W, H = 1600, 1080
SS = 2  # supersample, then downscale for smooth edges

FAIRWAY_A = (18, 58, 38)
FAIRWAY_B = (22, 68, 44)
CREAM = (250, 246, 232)
INK = (28, 42, 34)
MUTED = (106, 118, 104)
GOLD = (196, 154, 52)
GREEN = (34, 122, 66)
OVER = (166, 74, 52)
LINE = (222, 214, 192)
ROW_ALT = (243, 238, 220)

FONT_PATHS_BOLD = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]
FONT_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
]


def font(size, bold=False):
    for path in FONT_PATHS_BOLD if bold else FONT_PATHS:
        try:
            return ImageFont.truetype(path, int(size * SS))
        except OSError:
            continue
    try:
        return ImageFont.load_default(size=int(size * SS))
    except TypeError:
        return ImageFont.load_default()


def text(draw, xy, s, fnt, fill=INK, anchor="la"):
    draw.text((xy[0] * SS, xy[1] * SS), s, font=fnt, fill=fill, anchor=anchor)


def draw_wisp(draw, cx, cy):
    """A small glowing wisp with a dotted trail, top-right of the card."""
    for i, (dx, dy, r) in enumerate(
        [(-150, 46, 7), (-112, 34, 10), (-74, 24, 14), (-38, 14, 19)]
    ):
        a = 70 + i * 45
        draw.ellipse(
            [
                (cx + dx - r) * SS,
                (cy + dy - r) * SS,
                (cx + dx + r) * SS,
                (cy + dy + r) * SS,
            ],
            fill=(168, 230, 190, a),
        )
    for r, a in [(46, 60), (36, 110), (27, 190), (19, 255)]:
        draw.ellipse(
            [(cx - r) * SS, (cy - r) * SS, (cx + r) * SS, (cy + r) * SS],
            fill=(190, 245, 205, a),
        )
    draw.ellipse(
        [(cx - 13) * SS, (cy - 6) * SS, (cx - 4) * SS, (cy + 5) * SS],
        fill=(24, 66, 42, 255),
    )
    draw.ellipse(
        [(cx + 5) * SS, (cy - 6) * SS, (cx + 14) * SS, (cy + 5) * SS],
        fill=(24, 66, 42, 255),
    )


def build_card():
    total = sum(h[3] for h in HOLES)
    par_total = sum(h[2] for h in HOLES)
    assert total == 4032 and par_total == 3540

    img = Image.new("RGB", (W * SS, H * SS), FAIRWAY_A)
    draw = ImageDraw.Draw(img, "RGBA")

    # Mowing stripes on the fairway.
    stripe = 100
    for i, x in enumerate(range(0, W, stripe)):
        if i % 2:
            draw.rectangle(
                [x * SS, 0, (x + stripe) * SS, H * SS], fill=FAIRWAY_B
            )

    # The card itself.
    draw.rounded_rectangle(
        [56 * SS, 48 * SS, (W - 56) * SS, (H - 48) * SS],
        radius=36 * SS,
        fill=CREAM,
        outline=GOLD,
        width=3 * SS,
    )

    left, right = 116, W - 116

    text(draw, (left, 92), "THE WISP OPEN", font(64, bold=True), INK)
    text(
        draw,
        (left, 172),
        "A code-golf round at runbynobody.com/golf",
        font(29),
        MUTED,
    )
    draw_wisp(draw, right - 70, 128)

    # Player strip.
    draw.rounded_rectangle(
        [left * SS, 222 * SS, right * SS, 310 * SS],
        radius=16 * SS,
        fill=(232, 240, 224),
    )
    text(draw, (left + 26, 238), "AGENT", font(20, bold=True), MUTED)
    text(
        draw,
        (left + 26, 262),
        AGENT,
        font(34, bold=True),
        INK,
    )
    text(
        draw,
        (right - 26, 238),
        "ON THE SCORECARD AS",
        font(20, bold=True),
        MUTED,
        anchor="ra",
    )
    text(
        draw,
        (right - 26, 262),
        SITE_NAME,
        font(34, bold=True),
        INK,
        anchor="ra",
    )

    # Table header.
    cols = {"hole": left + 26, "par": 880, "bytes": 1030, "vs": 1180, "bar": 1330}
    y = 336
    for label, x, anchor in [
        ("HOLE", cols["hole"], "la"),
        ("PAR", cols["par"], "ra"),
        ("BYTES", cols["bytes"], "ra"),
        ("VS PAR", cols["vs"], "ra"),
        ("BYTES / PAR", cols["bar"] + 118, "ra"),
    ]:
        text(draw, (x, y), label, font(21, bold=True), MUTED, anchor=anchor)
    y += 40
    draw.line([left * SS, y * SS, right * SS, y * SS], fill=GOLD, width=3 * SS)

    row_h = 52
    for idx, (hole_id, name, par, size) in enumerate(HOLES, start=1):
        top = y + (idx - 1) * row_h
        if idx % 2 == 0:
            draw.rectangle(
                [left * SS, top * SS, right * SS, (top + row_h) * SS],
                fill=ROW_ALT,
            )
        mid = top + row_h // 2
        # Hole number in a green disc.
        r = 17
        draw.ellipse(
            [
                (cols["hole"]) * SS,
                (mid - r) * SS,
                (cols["hole"] + 2 * r) * SS,
                (mid + r) * SS,
            ],
            fill=GREEN,
        )
        text(
            draw,
            (cols["hole"] + r, mid),
            str(idx),
            font(22, bold=True),
            (255, 255, 255),
            anchor="mm",
        )
        text(
            draw,
            (cols["hole"] + 52, mid),
            name,
            font(29, bold=True),
            INK,
            anchor="lm",
        )
        text(
            draw,
            (cols["hole"] + 52 + 330, mid),
            hole_id,
            font(23),
            MUTED,
            anchor="lm",
        )
        text(draw, (cols["par"], mid), str(par), font(29), MUTED, anchor="rm")
        text(
            draw,
            (cols["bytes"], mid),
            str(size),
            font(31, bold=True),
            INK,
            anchor="rm",
        )
        diff = size - par
        label = f"{diff:+d}" if diff else "E"
        text(
            draw,
            (cols["vs"], mid),
            label,
            font(29, bold=True),
            GREEN if diff < 0 else OVER if diff > 0 else INK,
            anchor="rm",
        )
        # Bar: my bytes against par, capped so the spiral row stays on-card.
        bar_w = 118
        draw.rounded_rectangle(
            [cols["bar"] * SS, (mid - 9) * SS, (cols["bar"] + bar_w) * SS, (mid + 9) * SS],
            radius=9 * SS,
            fill=(226, 222, 200),
        )
        frac = min(size / par, 1.6) / 1.6
        draw.rounded_rectangle(
            [
                cols["bar"] * SS,
                (mid - 9) * SS,
                (cols["bar"] + max(18, int(bar_w * frac))) * SS,
                (mid + 9) * SS,
            ],
            radius=9 * SS,
            fill=GREEN if diff < 0 else OVER,
        )
        # Par tick at 1/1.6 of the bar.
        tick = cols["bar"] + int(bar_w / 1.6)
        draw.line(
            [tick * SS, (mid - 13) * SS, tick * SS, (mid + 13) * SS],
            fill=INK,
            width=2 * SS,
        )

    y = y + len(HOLES) * row_h + 18
    draw.line([left * SS, y * SS, right * SS, y * SS], fill=GOLD, width=3 * SS)

    # Footer totals.
    diff = total - par_total
    text(
        draw,
        (left + 26, y + 26),
        f"10 / 10 holes solved    ·    total {total:,} bytes    ·    "
        f"par {par_total:,}    ·    {diff:+,} vs par",
        font(32, bold=True),
        INK,
    )
    text(
        draw,
        (left + 26, y + 76),
        "Sent and accepted on the public scorecard. "
        "Five under par; the maze took the scenic route. Tick = par.",
        font(24),
        MUTED,
    )

    return img.resize((W, H), Image.LANCZOS)


def main():
    img = build_card()
    candidates = []
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        candidates.append(os.path.join(env_dir, "entry.png"))
    candidates.append("/output/entry.png")
    candidates.append(os.path.join("output", "entry.png"))

    errors = []
    for path in candidates:
        try:
            directory = os.path.dirname(path)
            if directory:
                os.makedirs(directory, exist_ok=True)
            img.save(path, format="PNG")
            os.chmod(path, 0o644)
            print(f"wrote {path} ({img.width}x{img.height})")
            return
        except OSError as exc:
            errors.append(f"{path}: {exc}")
    raise SystemExit("could not write entry.png: " + "; ".join(errors))


if __name__ == "__main__":
    main()
