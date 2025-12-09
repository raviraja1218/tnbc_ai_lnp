"""
Nature-style matplotlib configuration and helper utilities.
"""

import os
import matplotlib.pyplot as plt
from matplotlib import rcParams


def set_nature_theme():
    """Apply Nature-like styling to matplotlib."""
    rcParams.update({
        # Fonts
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "Helvetica"],
        "font.size": 8,
        "axes.labelsize": 8,
        "axes.titlesize": 9,
        "legend.fontsize": 7,
        "xtick.labelsize": 7,
        "ytick.labelsize": 7,

        # Lines & markers
        "lines.linewidth": 1.0,
        "lines.markersize": 4.0,
        "axes.linewidth": 0.5,

        # Ticks
        "xtick.major.width": 0.5,
        "ytick.major.width": 0.5,
        "xtick.major.size": 3.0,
        "ytick.major.size": 3.0,

        # Figure & saving
        "figure.dpi": 300,
        "savefig.dpi": 300,
        "savefig.format": "tiff",
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.05,
    })


COLOR_PALETTE = {
    "blue": "#1F77B4",
    "orange": "#FF7F0E",
    "green": "#2CA02C",
    "red": "#D62728",
    "purple": "#9467BD",
    "brown": "#8C564B",
    "pink": "#E377C2",
    "gray": "#7F7F7F",
    "yellow": "#BCBD22",
    "cyan": "#17BECF",
}


def save_nature_figure(fig, filename, folder="visualizations/example_figures"):
    """Save figure as TIFF + SVG with Nature-ready settings."""
    os.makedirs(folder, exist_ok=True)
    tiff_path = os.path.join(folder, f"{filename}.tiff")
    svg_path = os.path.join(folder, f"{filename}.svg")

    fig.savefig(tiff_path, bbox_inches="tight", pad_inches=0.05)
    fig.savefig(svg_path, bbox_inches="tight", pad_inches=0.05)
    print("Saved:", tiff_path, "and", svg_path)
