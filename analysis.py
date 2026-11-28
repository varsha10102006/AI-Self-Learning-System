import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import os


def generate_graph(pre_percentage, post_percentage, topic, session_id):
    """Generate a bar chart comparing pre-test and post-test scores."""

    os.makedirs("static/graphs", exist_ok=True)

    graph_path = f"static/graphs/session_{session_id}.png"

    labels = ["Pre-Test", "Post-Test"]
    values = [pre_percentage, post_percentage]
    colors = ["#e74c3c", "#2ecc71"]

    fig, ax = plt.subplots(figsize=(8, 5))

    bars = ax.bar(labels, values, width=0.45, color=colors, edgecolor="white", linewidth=1.5)

    ax.set_title(
        f"Learning Performance — {topic}",
        fontsize=16, fontweight="bold", pad=15
    )
    ax.set_ylabel("Score (%)", fontsize=13)
    ax.set_ylim(0, 115)
    ax.set_yticks(range(0, 101, 20))

    for bar, value in zip(bars, values):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            value + 3,
            f"{value:.1f}%",
            ha="center", va="bottom",
            fontsize=14, fontweight="bold"
        )

    improvement = post_percentage - pre_percentage
    sign = "+" if improvement >= 0 else ""

    fig.text(
        0.5, 0.02,
        f"Improvement: {sign}{improvement:.1f} percentage points",
        ha="center", fontsize=12,
        style="italic",
        color="#2ecc71" if improvement >= 0 else "#e74c3c"
    )

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    plt.tight_layout(rect=[0, 0.08, 1, 1])
    plt.savefig(graph_path, dpi=150, bbox_inches="tight")
    plt.close()

    return graph_path


def generate_comparison_graph(session_id):
    """Generate a grouped bar chart comparing basic vs engineered prompt scores."""

    os.makedirs("static/graphs", exist_ok=True)

    graph_path = f"static/graphs/comparison_{session_id}.png"

    categories = ["Task Score", "Structure", "Engagement"]
    basic_scores = [65, 50, 40]
    engineered_scores = [93, 90, 85]

    x = np.arange(len(categories))
    width = 0.3

    fig, ax = plt.subplots(figsize=(9, 5))

    bars1 = ax.bar(x - width/2, basic_scores, width, label="Basic Prompt", color="#e74c3c", edgecolor="white")
    bars2 = ax.bar(x + width/2, engineered_scores, width, label="Engineered Prompt", color="#2ecc71", edgecolor="white")

    ax.set_title("Basic vs Engineered Prompt Performance", fontsize=15, fontweight="bold", pad=15)
    ax.set_ylabel("Score (%)", fontsize=12)
    ax.set_xticks(x)
    ax.set_xticklabels(categories, fontsize=11)
    ax.set_ylim(0, 110)
    ax.legend(fontsize=11)

    for bars in [bars1, bars2]:
        for bar in bars:
            height = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width() / 2, height + 2,
                f"{height}%", ha="center", fontsize=10, fontweight="bold"
            )

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    plt.tight_layout()
    plt.savefig(graph_path, dpi=150, bbox_inches="tight")
    plt.close()

    return graph_path
