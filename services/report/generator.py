"""
Report Generator — v1 scope: PDF export of a Benchmark Engine run.

Scope note (docs/PRD.md Section 8.4, docs/Phases.md Phase 9): the full
product vision includes reports from any Run/Benchmark/Prediction source,
with persistence (a `reports` table) and shareable read-only links
(docs/API-spec.md Section 7). Persistence and sharing require Auth + a
real database layer, which is Phase 10 — not built yet. This v1 version
generates a PDF directly from benchmark result data passed in the request
and returns it immediately; nothing is stored server-side. Upgrading to
persisted, shareable reports is a drop-in extension once Phase 10 lands.

Also note: reports don't yet include an "AI recommendation + reasoning"
section (docs/PRD.md Section 8.4) because the AI Engine itself hasn't
been built (it's a separate, not-yet-started piece of Phase 6/8 scope,
distinct from the Benchmark Engine). The "Summary" section below is a
simple rule-based observation over the benchmark numbers, not an AI
Engine output — labeled as such in the PDF so it's never mistaken for
the AI Engine's (future) explainable recommendation.
"""

from __future__ import annotations

import io
from datetime import datetime, timezone

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


def _build_summary_text(results: list[dict]) -> str:
    """
    Rule-based observation over the benchmark numbers — NOT an AI Engine
    recommendation. Picks the fastest and most memory-efficient algorithm
    among those that produced a correct result.
    """
    valid = [r for r in results if r["result_correct"] and not r["error"]]
    if not valid:
        return "No algorithm in this run produced a verified-correct result."

    fastest = min(valid, key=lambda r: r["time_ms"])
    most_efficient = min(valid, key=lambda r: r["memory_kb"])

    if fastest["algorithm_id"] == most_efficient["algorithm_id"]:
        return (
            f"{fastest['algorithm_id']} was both the fastest "
            f"({fastest['time_ms']:.3f} ms) and most memory-efficient "
            f"({fastest['memory_kb']:.2f} KB) in this run."
        )
    return (
        f"{fastest['algorithm_id']} was fastest ({fastest['time_ms']:.3f} ms). "
        f"{most_efficient['algorithm_id']} used the least peak memory "
        f"({most_efficient['memory_kb']:.2f} KB)."
    )


def generate_benchmark_report_pdf(input_size: int, results: list[dict]) -> bytes:
    """
    Builds a PDF report from a benchmark run's results.

    `results` is the list of per-algorithm dicts as returned by
    services/benchmark/engine.py's BenchmarkRunResult.to_dict()["results"].
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=letter,
        topMargin=0.75 * inch, bottomMargin=0.75 * inch,
        leftMargin=0.75 * inch, rightMargin=0.75 * inch,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "AlgoMindTitle", parent=styles["Title"], textColor=colors.HexColor("#0B0E14"),
    )
    meta_style = ParagraphStyle(
        "AlgoMindMeta", parent=styles["Normal"], textColor=colors.HexColor("#5A6472"), fontSize=9,
    )
    section_style = ParagraphStyle(
        "AlgoMindSection", parent=styles["Heading2"], textColor=colors.HexColor("#0B0E14"),
        spaceBefore=16, spaceAfter=8,
    )
    body_style = styles["Normal"]

    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    elements = [
        Paragraph("AlgoMind X — Benchmark Report", title_style),
        Paragraph(f"Generated {generated_at} · Input size: {input_size}", meta_style),
        Spacer(1, 0.2 * inch),
        Paragraph("Results", section_style),
    ]

    table_data = [["Algorithm", "Time (ms)", "Memory (KB)", "Comparisons", "Correct"]]
    for r in results:
        status = "Error" if r["error"] else ("✓" if r["result_correct"] else "✗")
        table_data.append(
            [
                r["algorithm_id"],
                f"{r['time_ms']:.3f}",
                f"{r['memory_kb']:.2f}",
                str(r["comparisons"]),
                status,
            ]
        )

    table = Table(table_data, hAlign="LEFT")
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#12161F")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F5F7FA")]),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#232936")),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    elements.append(table)

    elements.append(Paragraph("Summary", section_style))
    elements.append(
        Paragraph(
            "<i>Rule-based observation, not an AI Engine recommendation "
            "(the AI Engine is a separate, not-yet-built component).</i>",
            meta_style,
        )
    )
    elements.append(Spacer(1, 0.05 * inch))
    elements.append(Paragraph(_build_summary_text(results), body_style))

    doc.build(elements)
    return buffer.getvalue()
