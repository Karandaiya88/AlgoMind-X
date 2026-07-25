"""
Tests for services/report/generator.py.

Since PDF byte-content isn't meaningfully assertable line-by-line, these
tests verify: (1) valid PDF structure (starts with the %PDF header), (2)
non-trivial size (a real report, not an empty/broken document), and (3)
the summary logic picks correct fastest/most-efficient algorithms.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from services.report.generator import _build_summary_text, generate_benchmark_report_pdf

SAMPLE_RESULTS = [
    {
        "algorithm_id": "quick-sort",
        "time_ms": 1.234,
        "memory_kb": 12.5,
        "comparisons": 500,
        "result_correct": True,
        "error": None,
    },
    {
        "algorithm_id": "merge-sort",
        "time_ms": 0.987,
        "memory_kb": 20.1,
        "comparisons": 480,
        "result_correct": True,
        "error": None,
    },
]


class TestReportPDF:
    def test_pdf_has_valid_header(self):
        pdf_bytes = generate_benchmark_report_pdf(input_size=100, results=SAMPLE_RESULTS)
        assert pdf_bytes.startswith(b"%PDF")

    def test_pdf_is_non_trivial_size(self):
        pdf_bytes = generate_benchmark_report_pdf(input_size=100, results=SAMPLE_RESULTS)
        assert len(pdf_bytes) > 1000  # a real rendered document, not empty

    def test_pdf_generation_with_single_result(self):
        pdf_bytes = generate_benchmark_report_pdf(input_size=50, results=[SAMPLE_RESULTS[0]])
        assert pdf_bytes.startswith(b"%PDF")


class TestSummaryLogic:
    def test_identifies_fastest_algorithm(self):
        summary = _build_summary_text(SAMPLE_RESULTS)
        assert "merge-sort" in summary  # faster (0.987ms < 1.234ms)

    def test_identifies_most_memory_efficient(self):
        summary = _build_summary_text(SAMPLE_RESULTS)
        assert "quick-sort" in summary  # less memory (12.5 < 20.1)

    def test_handles_no_valid_results(self):
        broken = [
            {"algorithm_id": "x", "time_ms": 1, "memory_kb": 1, "comparisons": 1, "result_correct": False, "error": None}
        ]
        summary = _build_summary_text(broken)
        assert "No algorithm" in summary

    def test_handles_single_algorithm_winning_both(self):
        single_winner = [
            {"algorithm_id": "quick-sort", "time_ms": 1.0, "memory_kb": 5.0, "comparisons": 10, "result_correct": True, "error": None},
            {"algorithm_id": "merge-sort", "time_ms": 2.0, "memory_kb": 8.0, "comparisons": 12, "result_correct": True, "error": None},
        ]
        summary = _build_summary_text(single_winner)
        assert "both the fastest" in summary
        assert "most memory-efficient" in summary
        assert summary.count("quick-sort") == 1  # named once, not once per metric
