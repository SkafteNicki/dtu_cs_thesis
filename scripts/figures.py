"""Draws the figures of the guide as SVG files in docs/figures.

They are placed inline in the pages with `--8<-- "docs/figures/name.svg"`, so they
use the fonts of the site and follow dark mode, see "Drawings" in
docs/stylesheets/extra.css.
"""

from pathlib import Path

import numpy as np
from typer import Typer

# Same palette as docs/stylesheets/extra.css, so figures match the site
INK, RED, PINK = "#1d1415", "#990000", "#f7bbb1"
CORAL, PALE, GRID = "#ee8279", "#fbd5ce", "#e3dcdc"

app = Typer(no_args_is_help=True, help="Generate figures for documentation.")


def save(name, view_box, description, elements, extra_class=""):
    """Write the SVG. The description is what screen readers say."""
    classes = f"drawing {extra_class}".strip()
    svg = [
        f'<svg class="{classes}" xmlns="http://www.w3.org/2000/svg" viewBox="{view_box}" '
        f'role="img" aria-label="{description}" font-family="sans-serif" text-anchor="middle">',
        *elements,
        "</svg>",
    ]
    output_path = Path(f"docs/figures/{name}.svg")
    output_path.parent.mkdir(parents=True, exist_ok=True)  # Ensure directory exists
    output_path.write_text("\n".join(svg) + "\n")


def text(x, y, label, size=24, bold=False, anchor="middle", kind="ink"):
    """Text on the page background. Use kind=None on top of a coloured shape."""
    css = f' class="drawing__{kind}"' if kind else ""
    weight = ' font-weight="700"' if bold else ""
    return (
        f'<text{css} x="{x:.1f}" y="{y:.1f}" font-size="{size}"{weight} '
        f'text-anchor="{anchor}" fill="{RED if kind == "red" else INK}">{label}</text>'
    )


@app.command()
def quadrants():
    boxes = [
        (0, 0, PINK, "Data", "store, process, analyze"),
        (1, 0, PALE, "Modelling", "model and simulate systems"),
        (0, 1, PALE, "Software", "design, build, maintain"),
        (1, 1, PINK, "Theory", "algorithms and their limits"),
    ]
    width, height, gap = 340, 190, 8
    svg = []
    for column, row, color, title, note in boxes:
        x, y = column * (width + gap), row * (height + gap)
        svg += [
            f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="8" fill="{color}"/>',
            text(x + width / 2, y + 96, title, 38, bold=True, kind=None),
            text(x + width / 2, y + 130, note, 23, kind=None),
        ]
    save(
        "quadrants",
        f"0 0 {2 * width + gap} {2 * height + gap}",
        "Four categories of computer science: data, modelling, software and theory",
        svg,
    )


@app.command()
def grade_distribution():
    # Remember to update the total in the caption in defense.md as well
    count = {"-3": 0, "00": 1, "02": 2, "4": 2, "7": 4, "10": 16, "12": 31}
    step, width, bottom, scale = 100, 84, 400, 10.5

    svg = [text(0, 20, "Number of projects", 22, anchor="start", kind="soft")]
    for i, (grade, n) in enumerate(count.items()):
        x, height = i * step + step / 2, n * scale
        svg += [
            f'<rect class="drawing__red" x="{x - width / 2}" y="{bottom - height}" '
            f'width="{width}" height="{height}" fill="{RED}"/>',
            text(x, bottom - height - 12, n, 28, bold=True),
            text(x, bottom + 34, grade, 24),
        ]
    svg += [
        f'<path class="drawing__line" d="M0 {bottom}H{step * len(count)}" stroke="{INK}" stroke-width="2"/>',
        text(step * len(count) / 2, bottom + 72, "Grade", 22, kind="soft"),
    ]
    save(
        "grade_distribution",
        f"0 0 {step * len(count)} {bottom + 80}",
        "Number of projects per grade: "
        + ", ".join(f"{n} got {grade}" for grade, n in count.items()),
        svg,
    )


@app.command()
def student_writing():
    left, top, width, height = 70, 64, 900, 420
    panic = 0.8  # where the panic zone starts

    def point(time, progress):
        return left + width * time, top + height * (1 - progress)

    def curve(steepness, middle):
        time = np.linspace(0, 1, 101)
        progress = 1 / (1 + np.exp(-steepness * (time - middle)))
        return "M" + "L".join(
            "{:.1f} {:.1f}".format(*point(t, p)) for t, p in zip(time, progress)
        )

    svg = [
        f'<rect class="drawing__tint" x="{point(panic, 1)[0]}" y="{top}" '
        f'width="{width * (1 - panic):.1f}" height="{height}" fill="#f5e5e5"/>',
        text(
            point((1 + panic) / 2, 1)[0], top - 14, "Panic zone", 25, True, kind="red"
        ),
        text(0, top - 40, "Thesis written", 22, anchor="start", kind="soft"),
    ]
    for progress in (0, 0.5, 1):
        x, y = point(0, progress)
        svg += [
            f'<path class="drawing__grid" d="M{x} {y}H{left + width}" stroke="{GRID}" stroke-width="2"/>',
            text(x - 12, y + 7, f"{progress:.0%}", 22, anchor="end", kind="soft"),
        ]
    for time, label in [(0, "Start"), (0.5, "Halfway"), (1, "Deadline")]:
        svg.append(text(point(time, 0)[0], top + height + 36, label, 22, kind="soft"))
    x, y = point(1, 0)
    svg += [
        f'<path class="drawing__line" d="M{x} {y}V{top}" stroke="{INK}" stroke-width="3" stroke-dasharray="10 8"/>',
        f'<g fill="none" stroke-width="7" stroke-linejoin="round">'
        f'<path stroke="{CORAL}" d="{curve(25, 0.9)}"/>'
        f'<path class="drawing__red-line" stroke="{RED}" d="{curve(15, 0.6)}"/></g>',
    ]
    for time, progress, title, note in [
        (0.6, 0.75, "Good student", "steady progress"),
        (0.785, 0.23, "Bad student", "last-minute rush"),
    ]:
        x, y = point(time, progress)
        svg += [
            text(x, y, title, 28, bold=True, anchor="end"),
            text(x, y + 30, note, 24, anchor="end"),
        ]
    save(
        "student_writing",
        f"0 0 1020 {top + height + 46}",
        "Writing progress over time. The good student writes steadily and is nearly "
        "done when the last fifth begins. The bad student only starts there, in the "
        "panic zone, and is not finished at the deadline",
        svg,
        "drawing--wide",
    )


@app.command()
def fish_model():
    # Adapted from the "fish model" by Jakob E. Bardram (2007). Same shape as the
    # planner on the front page, overrides/partials/planner.html
    head_end, body_end, end, axis = 400, 1000, 1200, 340

    # Upper half is theoretical work, lower half is empirical work
    parts = [
        (PINK, CORAL, "M0 0 400 {s}186V0Z"),
        (PALE, "#f39b92", "M400 {s}186C660 {s}78 830 {s}14 1000 {s}14V0H400Z"),
        (PINK, CORAL, "M1000 {s}14C1080 {s}16 1140 {s}60 1200 {s}100V0H1000Z"),
    ]
    svg = [f'<g transform="translate(0 {axis})">']
    for upper, lower, path in parts:
        svg += [
            f'<path fill="{upper}" d="{path.format(s="-")}"/>',
            f'<path fill="{lower}" d="{path.format(s="")}"/>',
        ]
    svg += [
        f'<circle cx="262" cy="-88" r="13" fill="{RED}"/>',
        f'<path d="M0 0H{end}" stroke="{INK}" stroke-width="3"/>',
        f'<path class="drawing__line" d="M{body_end} 18V48" stroke="{INK}" stroke-width="2"/>',
    ]
    for x in (0, head_end, body_end, end):
        svg.append(
            f'<circle cx="{x}" cy="0" r="10" fill="#fff" stroke="{INK}" stroke-width="4"/>'
        )
    svg += [
        text(384, -26, "Open-minded", 34, bold=True, anchor="end", kind=None),
        text(424, -26, "Focused", 34, bold=True, anchor="start", kind=None),
        text(0, 44, "Start", 24, bold=True, anchor="middle"),
        text(418, 44, "Scope fixed", 24, bold=True, anchor="start", kind=None),
        text(body_end, 72, "Stop experiments", 24, bold=True),
        text(end + 20, 8, "Hand-in", 24, bold=True, anchor="start"),
        text(-30, -130, "Theoretical work", 26, anchor="start", kind="soft"),
        text(-30, 148, "Empirical work", 26, anchor="start", kind="soft"),
        "</g>",
    ]

    columns = [
        (
            0,
            head_end,
            "Head: ~1/3",
            ["Read related work", "Explore ideas", "Define research question"],
            ["Explore the data", "Reproduce baselines", "Quick prototypes"],
        ),
        (
            head_end,
            body_end,
            "Body: ~1/2",
            ["Develop the method", "Start writing chapters", "Refine the story"],
            ["Build the system", "Run experiments", "Analyse results"],
        ),
        (
            body_end,
            end,
            "Tail: ~1/6",
            ["Write the thesis"],
            ["Polish figures", "and results"],
        ),
    ]
    for x0, x1, name, theory, practice in columns:
        x = (x0 + x1) / 2
        svg += [text(x, 26 + 34 * i, line, 26) for i, line in enumerate(theory)]
        svg += [text(x, 572 + 34 * i, line, 26) for i, line in enumerate(practice)]
        svg += [
            f'<path class="drawing__line" d="M{x0 + 8} 676V690H{x1 - 8}V676" fill="none" '
            f'stroke="{INK}" stroke-width="2"/>',
            text(x, 728, name, 30, bold=True),
        ]
    save(
        "fish_model",
        "-32 0 1348 740",
        "The fish model. Time runs from left to right, with theoretical work above the "
        "line and empirical work below it. The head, about a third, gets wider until the "
        "scope is fixed. The body, about half, narrows until you stop experiments. The "
        "tail, about a sixth, is for writing until hand-in",
        svg,
        "drawing--wide",
    )


@app.command()
def ppp_model():
    # Three fish chasing each other clockwise, with the nose as the arrowhead.
    center, radius, half_width, span = 300, 216, 68, 112
    parts = [
        ("Progress", RED, "#ffffff"),
        ("Problems", CORAL, INK),
        ("Plan", PINK, INK),
    ]

    def point(angle, r):  # degrees clockwise from the top
        a = np.radians(angle)
        return center + r * np.sin(a), center - r * np.cos(a)

    # Half the thickness of the fish from nose (0) to tail (1)
    t = np.linspace(0, 1, 61)
    head, body_end = 0.38, 0.86
    to_head = np.clip(t / head, 0, 1)
    along_body = np.clip((t - head) / (body_end - head), 0, 1)
    along_tail = np.clip((t - body_end) / (1 - body_end), 0, 1)
    thickness = half_width * (
        np.sin(to_head * np.pi / 2)
        * (0.12 + 0.88 * np.cos(along_body * np.pi / 2) ** 2)
        + 0.42 * along_tail**1.3
    )

    svg = []
    for i, (label, color, text_color) in enumerate(parts):
        red = ' class="drawing__red"' if color == RED else ""
        middle = 120 * i  # where the fish is widest and the label sits
        angles = middle + span * (head - t)
        outline = [point(a, radius + w) for a, w in zip(angles, thickness)]
        outline += [point(a, radius - w) for a, w in zip(angles, thickness)][::-1]
        path = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in outline) + "Z"
        eye_x, eye_y = point(middle + span * (head - 0.12), radius + 10)
        x, y = point(middle - 2, radius)
        svg += [
            f'<g{red} fill="{color}">',
            f'<path d="{path}"/>',
            f'<g fill="{text_color}">',
            f'<circle cx="{eye_x:.1f}" cy="{eye_y:.1f}" r="5.5"/>',
            f'<text x="{x:.1f}" y="{y + 9:.1f}" font-size="27" font-weight="700">{label}</text>',
            "</g></g>",
        ]
    svg += [
        f'<text class="drawing__ink" x="300" y="302" font-size="40" font-weight="700" fill="{INK}">PPP cycle</text>',
        f'<text class="drawing__soft" x="300" y="334" font-size="23" fill="{INK}">every meeting</text>',
    ]
    save(
        "ppp_model",
        "0 0 600 570",
        "The PPP cycle: progress, problems, plan, and back to progress at the next meeting",
        svg,
    )


@app.command()
def scientific_method():
    # A ring of arrows, where the hypothesis is red because that is
    # where the research question belongs
    center, radius, half_width, size = 300, 222, 44, 29
    half_angle, tip = 28.8, 7  # degrees; the tip is how far the arrow points ahead
    steps = [
        ("Observation", PINK, INK),
        ("Question", PALE, INK),
        ("Hypothesis", RED, "#ffffff"),
        ("Experiment", PINK, INK),
        ("Result", PALE, INK),
        ("Conclusion", PINK, INK),
    ]

    def point(angle, r):  # degrees clockwise from the top
        a = np.radians(angle)
        return f"{center + r * np.sin(a):.1f} {center - r * np.cos(a):.1f}"

    svg = []
    outer, inner = radius + half_width, radius - half_width
    for i, (label, color, text_color) in enumerate(steps):
        red = ' class="drawing__red"' if color == RED else ""
        middle = 60 * i
        start, end = middle - tip - half_angle, middle - tip + half_angle
        arrow = (
            f"M{point(start, outer)}A{outer} {outer} 0 0 1 {point(end, outer)}"
            f"L{point(end + 2 * tip, radius)}L{point(end, inner)}"
            f"A{inner} {inner} 0 0 0 {point(start, inner)}L{point(start + 2 * tip, radius)}Z"
        )
        # Labels follow the ring, and turn around in the lower half to stay upright
        flip = 90 < middle < 270
        r = radius + (0.34 if flip else -0.34) * size
        a, b = (middle + 42, middle - 38) if flip else (middle - 38, middle + 42)
        line = f"M{point(a, r)}A{r:.1f} {r:.1f} 0 0 {0 if flip else 1} {point(b, r)}"
        svg += [
            f'<path{red} fill="{color}" d="{arrow}"/>',
            f'<path id="method-{i}" fill="none" d="{line}"/>',
            f'<text font-size="{size}" font-weight="700" fill="{text_color}">'
            f'<textPath href="#method-{i}" startOffset="50%">{label}</textPath></text>',
        ]
    svg += [
        f'<text class="drawing__ink" x="300" y="293" font-size="40" font-weight="700" fill="{INK}">The scientific</text>',
        f'<text class="drawing__ink" x="300" y="335" font-size="40" font-weight="700" fill="{INK}">method</text>',
    ]
    save(
        "scientific_method",
        "0 0 600 600",
        "The scientific method as a cycle: observation, question, hypothesis, "
        "experiment, result, conclusion, and back to observation",
        svg,
    )


@app.command()
def all():
    print("Quadrant fig...")
    quadrants()
    print("Grade distribution fig...")
    grade_distribution()
    print("Student writing fig...")
    student_writing()
    print("Fish model fig...")
    fish_model()
    print("PPP model fig...")
    ppp_model()
    print("Scientific method fig...")
    scientific_method()


if __name__ == "__main__":
    app()
