import plotly.graph_objects as go
import plotly.io as pio
import numpy as np
from plotly.subplots import make_subplots
from pathlib import Path
from typer import Typer

# Same palette as docs/stylesheets/extra.css, so figures match the site
INK, RED, PINK = "#1d1415", "#990000", "#f7bbb1"
CORAL, PALE, GRID = "#ee8279", "#fbd5ce", "#e3dcdc"
pio.templates["plotly"].layout.font.color = INK

app = Typer(no_args_is_help=True, help="Generate figures for documentation.")


@app.command()
def quadrants():
    # Create a blank figure
    fig = go.Figure()

    # Add horizontal and vertical lines to create the quadrants
    fig.add_hline(y=0, line_width=2, line_dash="dash", line_color=INK)
    fig.add_vline(x=0, line_width=2, line_dash="dash", line_color=INK)

    # Add semi-transparent shapes for each quadrant
    fig.add_shape(
        type="rect",
        x0=-1,
        x1=0,
        y0=0,
        y1=1,
        fillcolor=PINK,
        line_width=0,
    )  # Top-left (Data)
    fig.add_shape(
        type="rect",
        x0=0,
        x1=1,
        y0=0,
        y1=1,
        fillcolor=PALE,
        line_width=0,
    )  # Top-right (Modelling)
    fig.add_shape(
        type="rect",
        x0=-1,
        x1=0,
        y0=-1,
        y1=0,
        fillcolor=PALE,
        line_width=0,
    )  # Bottom-left (Software)
    fig.add_shape(
        type="rect",
        x0=0,
        x1=1,
        y0=-1,
        y1=0,
        fillcolor=PINK,
        line_width=0,
    )  # Bottom-right (Theory)

    # Add annotations for each quadrant
    fig.add_annotation(
        x=-0.5,
        y=0.5,
        text="Data",
        showarrow=False,
        font=dict(size=40, color=INK),
    )
    fig.add_annotation(
        x=0.5,
        y=0.5,
        text="Modelling",
        showarrow=False,
        font=dict(size=40, color=INK),
    )
    fig.add_annotation(
        x=-0.5,
        y=-0.5,
        text="Software",
        showarrow=False,
        font=dict(size=40, color=INK),
    )
    fig.add_annotation(
        x=0.5,
        y=-0.5,
        text="Theory",
        showarrow=False,
        font=dict(size=40, color=INK),
    )

    # Add a title to the figure
    fig.update_layout(
        xaxis=dict(range=[-1.0, 1.0], zeroline=False, showticklabels=False),
        yaxis=dict(range=[-1.0, 1.0], zeroline=False, showticklabels=False),
        width=700,
        height=700,
        margin=dict(l=20, r=20, t=50, b=20),  # Adjust margins
    )

    # Export the figure to a PNG file
    output_path = Path("docs/figures/quadrants.png")
    output_path.parent.mkdir(parents=True, exist_ok=True)  # Ensure directory exists
    fig.write_image(output_path, scale=2)


@app.command()
def grade_distribution():
    grade = [-3, 0, 2, 4, 7, 10, 12]
    count = [0, 1, 2, 2, 4, 16, 31]

    # Calculate total count and percentages
    total_count = sum(count)
    percentage = [(c / total_count) * 100 for c in count]

    # Create figure with bar labels
    fig = go.Figure(
        data=[
            go.Bar(
                x=grade,
                y=percentage,
                text=[f"{p:.1f}%" for p in percentage],
                textposition="outside",  # Show text above bars
                marker=dict(color=RED),  # Adjust bar color
            )
        ]
    )

    fig.update_layout(
        title="Grade Distribution",
        title_font_size=24,
        xaxis_title="Grade",
        yaxis_title="Percentage",
        font=dict(size=18, color=INK),
        plot_bgcolor="white",
        paper_bgcolor="white",
        xaxis=dict(tickfont=dict(size=14), tickvals=grade),
        yaxis=dict(
            tickfont=dict(size=14),
            tickformat=".1f%",  # Format y-axis as percentage
            range=[0, max(percentage) * 1.2],
        ),
        bargap=0.05,  # Reduce whitespace between bars
        margin=dict(t=80),
    )

    output_path = Path("docs/figures/grade_distribution.png")
    output_path.parent.mkdir(parents=True, exist_ok=True)  # Ensure directory exists
    fig.write_image(output_path, scale=2)


@app.command()
def student_writing():
    # Time values from 0 to 1
    time = np.linspace(0, 1, 100)

    # Define the progress curves
    bad_student_progress = 1 / (1 + np.exp(-25 * (time - 0.90)))
    good_student_progress = 1 / (1 + np.exp(-15 * (time - 0.6)))

    # Create figure with secondary y-axis for stress level
    fig = make_subplots(specs=[[{"secondary_y": True}]])

    # Add progress curves
    fig.add_trace(
        go.Scatter(
            x=time,
            y=bad_student_progress,
            mode="lines",
            name="Bad Student (Last Minute)",
            line=dict(color=CORAL, width=4),
            hovertemplate="<b>Bad Student</b><br>Time: %{x:.1%}<br>Progress: %{y:.1%}<extra></extra>",
        ),
        secondary_y=False,
    )

    fig.add_trace(
        go.Scatter(
            x=time,
            y=good_student_progress,
            mode="lines",
            name="Good Student (Gradual)",
            line=dict(color=RED, width=4),
            hovertemplate="<b>Good Student</b><br>Time: %{x:.1%}<br>Progress: %{y:.1%}<extra></extra>",
        ),
        secondary_y=False,
    )

    # Add shapes and annotations (same as above)
    fig.add_shape(
        type="line",
        x0=1.0,
        y0=0,
        x1=1.0,
        y1=1,
        line=dict(color=INK, width=2, dash="dash"),
    )
    fig.add_shape(
        type="rect",
        x0=0.8,
        y0=0,
        x1=1.0,
        y1=1,
        fillcolor=RED,
        opacity=0.1,
        line_width=0,
    )

    # Update layout
    fig.update_layout(
        title=dict(
            text="<b>Report Writing Progress Over Time</b>",
            x=0.5,
            font=dict(size=22, family="Arial"),
        ),
        xaxis=dict(
            title="Time",
            range=[0, 1],
            dtick=0.2,
            tickformat=",.0%",
            gridcolor=GRID,
        ),
        yaxis=dict(
            title="Progress",
            range=[0, 1],
            dtick=0.2,
            tickformat=",.0%",
            gridcolor=GRID,
        ),
        plot_bgcolor="white",
        paper_bgcolor="white",
        legend=dict(
            x=0.02,
            y=0.98,
            bgcolor="rgba(255,255,255,0.9)",
            bordercolor=GRID,
            borderwidth=1,
        ),
        width=900,
        height=600,
    )

    # Add annotations (same annotations as previous version)
    annotations = [
        dict(
            x=0.97,
            y=0.1,
            text="DEADLINE",
            showarrow=False,
            textangle=-90,
            font=dict(color=INK, size=12, weight="bold"),
            bgcolor="white",
        ),
        dict(
            x=0.9,
            y=0.5,
            text="PANIC ZONE",
            showarrow=False,
            textangle=-90,
            font=dict(color=INK, size=14, weight="bold"),
            bgcolor="white",
        ),
        dict(
            x=0.3,
            y=0.7,
            text="Steady Progress",
            showarrow=False,
            font=dict(color=RED, size=12, weight="bold"),
            bgcolor="white",
        ),
        dict(
            x=0.88,
            y=0.2,
            text="Last Minute Rush!",
            showarrow=True,
            arrowhead=2,
            ax=50,
            ay=-30,
            font=dict(color=INK, size=12, weight="bold"),
            bgcolor="white",
        ),
    ]

    for annotation in annotations:
        fig.add_annotation(annotation)

    output_path = Path("docs/figures/student_writing.png")
    output_path.parent.mkdir(parents=True, exist_ok=True)  # Ensure directory exists
    fig.write_image(output_path, scale=2)


@app.command()
def fish_model():
    # Adapted from the "fish model" by Jakob E. Bardram (2007)
    head_end, body_end = 1 / 3, 5 / 6

    fig = go.Figure()

    # Upper half is theoretical work, lower half is empirical work
    parts = [
        ([0, head_end, head_end], [0, 1, 0], PINK),  # head
        ([0, head_end, head_end], [0, -1, 0], CORAL),
        ([head_end, head_end, body_end], [0, 1, 0], PALE),  # body
        ([head_end, head_end, body_end], [0, -1, 0], "#f39b92"),
        ([body_end, 1, 1], [0, 0.75, 0], PINK),  # tail
        ([body_end, 1, 1], [0, -0.75, 0], CORAL),
    ]
    for x, y, color in parts:
        fig.add_trace(
            go.Scatter(
                x=x + [x[0]],
                y=y + [y[0]],
                fill="toself",
                fillcolor=color,
                line=dict(color="white", width=1),
                mode="lines",
                hoverinfo="skip",
            )
        )

    # Time axis, the line between head and body, and the milestones
    fig.add_shape(
        type="line", x0=-0.03, x1=1.05, y0=0, y1=0, line=dict(color=INK, width=2)
    )
    fig.add_shape(
        type="line",
        x0=head_end,
        x1=head_end,
        y0=-1.05,
        y1=1.05,
        line=dict(color=INK, width=3),
    )
    milestones = [
        (0, "white", "Start"),
        (head_end, "white", "Scope fixed"),
        (body_end, "white", "Stop experiments"),
        (1, "white", "Hand-in"),
    ]
    for x, color, label in milestones:
        fig.add_trace(
            go.Scatter(
                x=[x],
                y=[0],
                mode="markers",
                marker=dict(size=18, color=color, line=dict(color=INK, width=1.5)),
                hoverinfo="skip",
            )
        )
        fig.add_annotation(
            x=x,
            y=0,
            text=f"<b>{label}</b>",
            showarrow=False,
            yshift=-22,
            font=dict(size=13),
            bgcolor="white",
        )

    text_annotations = [
        (head_end / 2, 0.22, "<b>OPEN-MINDED</b>", 20),
        ((head_end + body_end) / 2, 0.22, "<b>FOCUSED</b>", 20),
        (
            head_end / 2,
            1.3,
            "Read related work<br>Explore ideas<br>Define research question",
            14,
        ),
        (
            (head_end + body_end) / 2,
            1.3,
            "Develop the method<br>Start writing chapters<br>Refine the story",
            14,
        ),
        ((body_end + 1) / 2, 1.3, "Write the<br>thesis", 14),
        (
            head_end / 2,
            -1.3,
            "Explore the data<br>Reproduce baselines<br>Quick prototypes",
            14,
        ),
        (
            (head_end + body_end) / 2,
            -1.3,
            "Build the system<br>Run experiments<br>Analyse results",
            14,
        ),
        ((body_end + 1) / 2, -1.3, "Polish figures<br>and results", 14),
        (-0.1, 0.6, "<b>Theoretical<br>work</b>", 15),
        (-0.1, -0.6, "<b>Empirical<br>work</b>", 15),
        (head_end / 2, -1.85, "<b>Head</b>: ~1/3", 16),
        ((head_end + body_end) / 2, -1.85, "<b>Body</b>: ~1/2", 16),
        ((body_end + 1) / 2, -1.85, "<b>Tail</b>: ~1/6", 16),
    ]
    for x, y, text, size in text_annotations:
        fig.add_annotation(x=x, y=y, text=text, showarrow=False, font=dict(size=size))

    fig.update_layout(
        showlegend=False,
        xaxis=dict(range=[-0.2, 1.08], visible=False),
        yaxis=dict(range=[-2.0, 1.75], visible=False),
        plot_bgcolor="white",
        paper_bgcolor="white",
        width=1000,
        height=650,
        margin=dict(l=10, r=10, t=10, b=10),
    )

    output_path = Path("docs/figures/fish_model.png")
    output_path.parent.mkdir(parents=True, exist_ok=True)  # Ensure directory exists
    fig.write_image(output_path, scale=2)


@app.command()
def ppp_model():
    # Three fish chasing each other clockwise, with the nose as the arrowhead.
    # Written as SVG and placed inline in meetings.md, so it gets the fonts and
    # dark mode of the site, see "Cycles" in docs/stylesheets/extra.css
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

    svg = [
        '<svg class="cycle" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 570" '
        'role="img" aria-label="The PPP cycle: progress, problems, plan, and back to '
        'progress at the next meeting" font-family="sans-serif" text-anchor="middle">'
    ]
    for i, (label, color, text_color) in enumerate(parts):
        red = ' class="cycle__red"' if color == RED else ""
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
        f'<text class="cycle__title" x="300" y="302" font-size="40" font-weight="700" fill="{INK}">PPP cycle</text>',
        f'<text class="cycle__note" x="300" y="334" font-size="23" fill="{INK}">every meeting</text>',
        "</svg>",
    ]

    output_path = Path("docs/figures/ppp_model.svg")
    output_path.parent.mkdir(parents=True, exist_ok=True)  # Ensure directory exists
    output_path.write_text("\n".join(svg) + "\n")


@app.command()
def scientific_method():
    # A ring of arrows, written as inline SVG like the PPP cycle above. The
    # hypothesis is red because that is where the research question belongs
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

    svg = [
        '<svg class="cycle" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 600" '
        'role="img" aria-label="The scientific method as a cycle: observation, question, '
        'hypothesis, experiment, result, conclusion, and back to observation" '
        'font-family="sans-serif" text-anchor="middle">'
    ]
    outer, inner = radius + half_width, radius - half_width
    for i, (label, color, text_color) in enumerate(steps):
        red = ' class="cycle__red"' if color == RED else ""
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
        f'<text class="cycle__title" x="300" y="293" font-size="40" font-weight="700" fill="{INK}">The scientific</text>',
        f'<text class="cycle__title" x="300" y="335" font-size="40" font-weight="700" fill="{INK}">method</text>',
        "</svg>",
    ]

    output_path = Path("docs/figures/scientific_method.svg")
    output_path.parent.mkdir(parents=True, exist_ok=True)  # Ensure directory exists
    output_path.write_text("\n".join(svg) + "\n")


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
