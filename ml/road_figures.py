"""Public summaries contain no source pixels or case-level identifiers."""

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw

from ml.road_source import folder, sha

DOCS = Path(__file__).resolve().parents[1] / "docs" / "vision"
INK = "#143551"
TEAL = "#037b76"
ORANGE = "#bd4a28"


def dashboard(report):
    overall = report["overall"]
    fig, axes = plt.subplots(2, 2, figsize=(14, 9), facecolor="#f8f9f5")
    fig.subplots_adjust(
        left=0.075, right=0.96, top=0.81, bottom=0.15, hspace=0.56, wspace=0.25
    )
    fig.text(
        0.07,
        0.92,
        "India  /  Road damage annotation audit",
        fontsize=24,
        weight="bold",
        color=INK,
    )
    fig.text(
        0.07,
        0.867,
        "RDD2022 v1    •    600 training-source photographs    •    Six filename windows    •    No Kolkata-specific inference",
        fontsize=12,
        color=INK,
    )
    ax, b, c, d = axes.ravel()
    codes = list(overall["boxes"])
    x = np.arange(len(codes))
    for shift, name, title, color in [
        (-0.19, "boxes", "Boxes", TEAL),
        (0.19, "image_support", "Images", INK),
    ]:
        bars = ax.bar(
            x + shift,
            [overall[name][k] for k in codes],
            width=0.38,
            label=title,
            color=color,
        )
        ax.bar_label(bars, fontsize=8, padding=2)
    ax.set(
        xticks=x,
        xticklabels=codes,
        ylim=(0, 305),
        title="A   /   Source codes · multiple labels can coexist",
    )
    ax.legend(frameon=False, loc="upper left", ncol=2)
    obj = dict(
        sorted(overall["objects_per_image"].items(), key=lambda pair: int(pair[0]))
    )
    bars = b.bar(
        [str(i) for i in obj],
        list(obj.values()),
        color=[ORANGE if str(i) == "0" else TEAL for i in obj],
    )
    b.bar_label(bars, padding=2, fontsize=9)
    b.set(
        title="B   /   Boxes per image · empty does not mean normal",
        ylabel="Images",
        xlabel="Observed box counts",
        ylim=(0, 360),
    )
    bars = c.bar(
        ["<1%", "1–5%", "5–10%", "10–25%", "25–100%"],
        overall["box_area_bins"],
        color=TEAL,
    )
    c.bar_label(bars, padding=3)
    c.set(
        title="C   /   Box area as a share of the frame", ylabel="Boxes", ylim=(0, 310)
    )
    fields = {
        "720 × 720 RGB": report["resolutions"]["720x720"],
        "Contains EXIF": report["exif"],
        "Multi-code": overall["multi_class"],
        "Quarantined": report["splits"]["quarantine"]["images"],
    }
    bars = d.barh(
        range(len(fields)), list(fields.values()), color=[INK, INK, TEAL, ORANGE]
    )
    d.set(
        yticks=[], xlim=(0, 700), title="D   /   Resolution and quality checks · images"
    )
    for i, (name, value) in enumerate(fields.items()):
        d.text(
            10 if value > 250 else value + 80,
            i,
            name,
            va="center",
            color="white" if value > 250 else INK,
        )
    d.bar_label(bars, padding=4)
    d.invert_yaxis()
    for panel in axes.ravel():
        panel.spines[["top", "right"]].set_visible(False)
        panel.title.set_color(INK)
        panel.title.set_fontweight("bold")
    fig.text(
        0.07,
        0.054,
        "Arya et al. • RDD2022 v1 • doi:10.6084/m9.figshare.21431547.v1 • Aggregate counts only. D00, D10, D20 and D40 are the challenge codes.",
        color=INK,
    )
    return fig


def private_preview():
    """In-memory overlay for a training image only. Never save in a notebook."""
    root = folder()
    train = json.loads((root / "train.json").read_text())
    r = next(
        r
        for r in train
        if r["split"] == "train" and any(b[0] == "D40" for b in r["boxes"])
    )
    with Image.open(root / "raw" / (r["id"] + ".jpg")) as source:
        image = source.convert("RGB")
    if sha(image.tobytes()) != r["pixel_hash"]:
        raise ValueError("Image changed")
    image.info.clear()
    pen = ImageDraw.Draw(image)
    for label, x, y, u, v in r["boxes"]:
        pen.rectangle((x, y, u, v), outline="yellow", width=3)
        pen.text((x, y), label, fill="white", stroke_width=2, stroke_fill="black")
    return image


if __name__ == "__main__":
    figure = dashboard(json.loads((DOCS / "summary.json").read_text()))
    figure.savefig(DOCS / "road_audit.png", dpi=145)
    plt.close(figure)
