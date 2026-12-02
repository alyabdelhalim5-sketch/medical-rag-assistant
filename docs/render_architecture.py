"""Render a clean system architecture diagram to docs/architecture.png."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

OUT_PATH = Path(__file__).resolve().parent / "architecture.png"


def draw_box(ax, x, y, w, h, title, subtitle, facecolor="#f8fafc", edgecolor="#0f4c5c", title_color="#0f172a"):
    box = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.005,rounding_size=0.02",
        facecolor=facecolor,
        edgecolor=edgecolor,
        linewidth=1.8,
    )
    ax.add_patch(box)
    ax.text(
        x + w / 2,
        y + h * 0.65,
        title,
        ha="center",
        va="center",
        fontsize=10.5,
        fontweight="bold",
        color=title_color,
        family="DejaVu Sans",
    )
    ax.text(
        x + w / 2,
        y + h * 0.30,
        subtitle,
        ha="center",
        va="center",
        fontsize=8.3,
        color="#334155",
        family="DejaVu Sans",
    )


def draw_arrow(ax, start, end, label="", color="#334155", rad=0.0):
    arrow = FancyArrowPatch(
        start,
        end,
        arrowstyle="-|>,head_length=7,head_width=4.5",
        connectionstyle=f"arc3,rad={rad}",
        linewidth=1.6,
        color=color,
    )
    ax.add_patch(arrow)
    if label:
        mx = (start[0] + end[0]) / 2
        my = (start[1] + end[1]) / 2 + 0.025
        ax.text(
            mx,
            my,
            label,
            ha="center",
            va="bottom",
            fontsize=8,
            color="#0f4c5c",
            fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none", alpha=0.85),
        )


def main() -> None:
    fig, ax = plt.subplots(figsize=(14, 8.2), dpi=200)
    ax.set_xlim(0, 1.0)
    ax.set_ylim(0, 1.0)
    ax.axis("off")
    fig.patch.set_facecolor("#ffffff")

    ax.text(
        0.5,
        0.955,
        "Medical RAG Assistant — System Architecture",
        ha="center",
        va="center",
        fontsize=16,
        fontweight="bold",
        color="#0f4c5c",
    )
    ax.text(
        0.5,
        0.92,
        "Local, Privacy-Preserving Educational Medical Document Assistant (ChromaDB + SentenceTransformers + Ollama + FastAPI + Streamlit)",
        ha="center",
        va="center",
        fontsize=9.5,
        color="#475569",
    )

    # Top Zone: Offline Pipeline
    offline_panel = FancyBboxPatch(
        (0.03, 0.56),
        0.94,
        0.31,
        boxstyle="round,pad=0.015,rounding_size=0.02",
        facecolor="#f0fdfa",
        edgecolor="#0d9488",
        linewidth=1.5,
        linestyle="--",
    )
    ax.add_patch(offline_panel)
    ax.text(
        0.045,
        0.845,
        "OFFLINE INGESTION & INDEXING PIPELINE  (notebooks/rag_pipeline.ipynb)",
        fontsize=9.5,
        fontweight="bold",
        color="#0f766e",
    )

    draw_box(ax, 0.05, 0.63, 0.16, 0.16, "1. Medical Corpus", "15 NIH/CDC/FDA/First-Aid\nPDFs (432 pages)", "#ffffff", "#0d9488")
    draw_box(ax, 0.25, 0.63, 0.16, 0.16, "2. Extract & Clean", "pypdf + medical text\nnormalizer (407 pages)", "#ffffff", "#0d9488")
    draw_box(ax, 0.45, 0.63, 0.16, 0.16, "3. Chunk & Metadata", "750 chars / 150 overlap\n1,258 page-cited chunks", "#ffffff", "#0d9488")
    draw_box(ax, 0.65, 0.63, 0.14, 0.16, "4. Embeddings", "all-MiniLM-L6-v2\n(384-dim CPU)", "#ffffff", "#0d9488")
    draw_box(ax, 0.82, 0.63, 0.13, 0.16, "5. ChromaDB", "Persisted Vector Store\n+ rag_config.json", "#e0f2fe", "#0284c7")

    draw_arrow(ax, (0.21, 0.71), (0.25, 0.71))
    draw_arrow(ax, (0.41, 0.71), (0.45, 0.71))
    draw_arrow(ax, (0.61, 0.71), (0.65, 0.71))
    draw_arrow(ax, (0.79, 0.71), (0.82, 0.71))

    # Bottom Zone: Online Runtime Application
    online_panel = FancyBboxPatch(
        (0.03, 0.07),
        0.94,
        0.43,
        boxstyle="round,pad=0.015,rounding_size=0.02",
        facecolor="#f8fafc",
        edgecolor="#1e40af",
        linewidth=1.5,
    )
    ax.add_patch(online_panel)
    ax.text(
        0.045,
        0.475,
        "ONLINE RUNTIME APPLICATION  (FastAPI + Streamlit + Local Ollama)",
        fontsize=9.5,
        fontweight="bold",
        color="#1e3a8a",
    )

    draw_box(ax, 0.05, 0.24, 0.12, 0.16, "User", "Medical Question\n& Conversation", "#ffffff", "#475569")
    draw_box(ax, 0.22, 0.24, 0.17, 0.16, "Streamlit UI", "frontend/app.py\nChat, Citations, Disclaimers", "#eff6ff", "#2563eb")
    draw_box(ax, 0.44, 0.24, 0.18, 0.16, "FastAPI Backend", "GET /health · POST /query\nCORS, Pydantic, Startup Load", "#ecfdf5", "#059669")
    draw_box(ax, 0.68, 0.30, 0.26, 0.14, "RetrievalService", "Embeds query -> Top-K ChromaDB\ncosine similarity >= 0.25", "#ffffff", "#0284c7")
    draw_box(ax, 0.68, 0.10, 0.26, 0.14, "GenerationService + Ollama", "qwen2.5:1.5b (http://127.0.0.1:11434)\nSafety Policy, Emergency Check, Refusal", "#fef3c7", "#d97706")

    draw_arrow(ax, (0.175, 0.32), (0.215, 0.32), "Ask")
    draw_arrow(ax, (0.395, 0.32), (0.435, 0.32), "HTTP JSON")
    draw_arrow(ax, (0.625, 0.35), (0.675, 0.37), "Query")
    draw_arrow(ax, (0.81, 0.295), (0.81, 0.245), "Top-K Context")
    draw_arrow(ax, (0.675, 0.17), (0.53, 0.235), "Cited Answer", rad=-0.12)
    draw_arrow(ax, (0.885, 0.62), (0.82, 0.445), "Loaded once at startup", color="#0284c7", rad=-0.06)

    plt.tight_layout()
    plt.savefig(OUT_PATH, dpi=200, bbox_inches="tight")
    print(f"Saved architecture diagram: {OUT_PATH}")


if __name__ == "__main__":
    main()
