"""Offline aggregate charts, never individual NYC points."""

import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Rectangle

INK = "#14354a"
TEAL = "#097d76"
GOLD = "#d36a36"
RAMP = LinearSegmentedColormap.from_list(
    "estuary", ["#dfefe7", "#77c1ae", "#18877f", "#153753"]
)


def canvas(title, subtitle, credit):
    sns.set_theme(
        style="white",
        font_scale=0.94,
        rc={"text.color": INK, "axes.labelcolor": INK, "axes.titleweight": "bold"},
    )
    fig = plt.figure(figsize=(13, 8), facecolor="#fafbf8")
    fig.text(0.055, 0.92, title, fontsize=23, weight="bold")
    fig.text(0.055, 0.875, subtitle, fontsize=12)
    fig.text(0.055, 0.034, credit, fontsize=9, color="#416075")
    return fig


def kolkata_chart(wards):
    fig = canvas(
        "Kolkata  /  Historical ward boundaries",
        "141 wards   ·   Wards 142–144 unavailable   ·   For historical reference only",
        "DataMeet Trust, Pune chapter  /  CC BY-SA 2.5 India  /  Adapted and projected to UTM 45N  /  Not for municipal routing",
    )
    ax = fig.add_axes([0.025, 0.105, 0.52, 0.72])
    wards.plot(column="area_km2", cmap=RAMP, edgecolor="white", linewidth=0.52, ax=ax)
    ax.set_axis_off()
    x, y, _, _ = wards.total_bounds
    ax.plot([x, x + 3000], [y, y], color=INK, lw=3)
    ax.text(x, y + 400, "3 km", fontsize=10)
    ax.text(0.05, 0.95, "N ↑", transform=ax.transAxes, weight="bold")
    bar = fig.add_axes([0.12, 0.113, 0.31, 0.014])
    fig.colorbar(ax.collections[0], cax=bar, orientation="horizontal").set_label(
        "Ward area (km²)", labelpad=1
    )
    hist = fig.add_axes([0.61, 0.46, 0.34, 0.31])
    sns.histplot(wards.area_km2, bins="fd", color=TEAL, ax=hist)
    hist.axvline(wards.area_km2.median(), color=GOLD, lw=2, label="Median")
    hist.set(title="Distribution of ward areas", xlabel="Area (km²)", ylabel="Wards")
    hist.legend(frameon=False)
    box = fig.add_axes([0.61, 0.19, 0.34, 0.11])
    sns.boxplot(x=wards.area_km2, color="#80cdb8", ax=box, fliersize=4)
    box.set(xlabel="Area (km²)", title="Points beyond 1.5 × IQR whiskers")
    for axis in [hist, box]:
        sns.despine(ax=axis)
    return fig


def nyc_chart(audit, closure, grid):
    fig = canvas(
        "New York City  /  International benchmark",
        "1–14 June 2024   ·   Three selected categories   ·   Count of requests, without population adjustment",
        "NYC Open Data  /  311 Service Requests (erm2-nwe9)  /  Rounded coordinates aggregated to 0.05° cells  /  Cells under 10 omitted",
    )
    ax = fig.add_axes([0.07, 0.17, 0.39, 0.60])
    scale = plt.Normalize(10, max(11, grid.reports.max()))
    for row in grid.itertuples():
        ax.add_patch(
            Rectangle(
                (row.lon_grid / 20, row.lat_grid / 20),
                0.05,
                0.05,
                facecolor=RAMP(scale(row.reports)),
                edgecolor="white",
            )
        )
    ax.autoscale_view()
    ax.set_aspect(1 / np.cos(np.deg2rad(40.7)))
    ax.set(
        title="Reports per displayed grid cell", xlabel="Longitude", ylabel="Latitude"
    )
    fig.colorbar(
        plt.cm.ScalarMappable(norm=scale, cmap=RAMP),
        cax=fig.add_axes([0.13, 0.105, 0.28, 0.012]),
        orientation="horizontal",
    )
    daily = fig.add_axes([0.56, 0.63, 0.39, 0.15])
    counts = audit.groupby("day").size()
    daily.plot(range(1, len(counts) + 1), counts, color=TEAL, marker="o", ms=4)
    daily.set(title="Daily submissions  /  June", xticks=range(1, len(counts) + 1))
    cat = fig.add_axes([0.62, 0.39, 0.33, 0.13])
    freq = audit.complaint_type.value_counts().sort_values()
    bars = cat.barh(freq.index.astype(str), freq, color=TEAL)
    cat.bar_label(bars, padding=3)
    cat.set(title="Reports by category", xticks=[], xlim=(0, freq.max() * 1.25))
    duration = fig.add_axes([0.56, 0.135, 0.39, 0.14])
    duration.hist(np.log1p(closure.hours), bins=32, color=INK)
    ticks = np.array([0, 1, 6, 24, 168, 720, 4320, 17520])
    duration.set(
        title="Eligible closures  /  hours on log(1 + hours) scale",
        xticks=np.log1p(ticks),
        xticklabels=[str(i) for i in ticks],
    )
    for axis in [daily, cat, duration, ax]:
        sns.despine(ax=axis)
    return fig
