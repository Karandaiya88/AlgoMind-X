import type { BenchmarkAlgorithmResult } from "@/lib/benchmarkApi";

export async function downloadBenchmarkReport(
  inputSize: number,
  results: BenchmarkAlgorithmResult[]
): Promise<void> {
  const res = await fetch(`/api/backend/reports/benchmark/export`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ input_size: inputSize, results }),
  });

  if (!res.ok) {
    throw new Error(`Report generation failed: ${res.status}`);
  }

  const blob = await res.blob();
  const url = window.URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = "algomind-x-benchmark-report.pdf";
  document.body.appendChild(link);
  link.click();
  link.remove();
  window.URL.revokeObjectURL(url);
}
