/**
 * PromptLine — a REPL-style status line, styled like a terminal prompt.
 * Reused across every visualizer's status text (docs/Design.md — the
 * "trace" motif is the throughline connecting all lab pages).
 */
export default function PromptLine({ children }: { children: React.ReactNode }) {
  return (
    <div className="text-center font-mono text-sm text-fog my-4 h-5 flex items-center justify-center gap-2">
      <span className="text-signal">›</span>
      <span>{children}</span>
      <span className="inline-block w-2 h-4 bg-signal/70 animate-blink" />
    </div>
  );
}
