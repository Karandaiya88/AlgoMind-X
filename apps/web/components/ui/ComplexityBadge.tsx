/**
 * ComplexityBadge — the signature structural device (docs/Design.md).
 *
 * Used in place of generic "01 / 02 / 03" numbering throughout the app.
 * The label IS the content: real Big-O complexity, not decoration —
 * appropriate for a DAA audience where complexity class is the single
 * most load-bearing fact about any algorithm.
 */
export default function ComplexityBadge({ notation }: { notation: string }) {
  return (
    <span className="inline-flex items-center justify-center border border-signal/40 text-signal font-mono text-xs px-2 py-1 rounded-sm tracking-tight whitespace-nowrap">
      {notation}
    </span>
  );
}
