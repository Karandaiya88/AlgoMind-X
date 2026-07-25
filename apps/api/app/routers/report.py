"""
Reports API — v1 scope: generate a benchmark PDF report on demand.

Scope note (docs/API-spec.md Section 7, docs/Phases.md Phase 9): the full
design has POST /reports/generate (returns a report_id) + GET
/reports/{id}/export + GET /reports/{id}/share, all backed by a persisted
`reports` table (docs/Architecture.md Section 6). That requires Auth +
a real database layer — Phase 10, not built yet. This v1 endpoint
collapses generate+export into one call and streams the PDF directly;
nothing is persisted or shareable via link yet. Upgrading to the full
persisted/shareable design is additive once Phase 10 lands — the PDF
generation logic itself (services/report/generator.py) doesn't change.
"""

from fastapi import APIRouter
from fastapi.responses import Response

from app.schemas.report import ReportGenerateRequest
from services.report.generator import generate_benchmark_report_pdf

router = APIRouter()


@router.post("/benchmark/export")
def export_benchmark_report(request: ReportGenerateRequest):
    results = [r.model_dump() for r in request.results]
    pdf_bytes = generate_benchmark_report_pdf(request.input_size, results)

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=algomind-x-benchmark-report.pdf"},
    )
