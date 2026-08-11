import TopBar from "@/components/ui/TopBar";

interface LabEntry {
  href: string;
  label: string;
  category: string;
  complexity: string;
}

// Real Big-O complexity, not decorative numbering — see docs/Design.md
// ("ComplexityBadge" section). Grouped by category the way a DAA textbook
// table of contents would be.
const GROUPS: { section: string; entries: LabEntry[] }[] = [
  {
    section: "Sorting",
    entries: [
      { href: "/labs/quick-sort", label: "Quick Sort", category: "Divide & Conquer", complexity: "O(n log n)" },
      { href: "/labs/merge-sort", label: "Merge Sort", category: "Divide & Conquer", complexity: "O(n log n)" },
    ],
  },
  {
    section: "Data Structures",
    entries: [
      { href: "/labs/stack", label: "Stack", category: "LIFO Operations", complexity: "O(1)" },
    ],
  },
  {
    section: "Graph — Traversal",
    entries: [
      { href: "/labs/graph-traversal", label: "BFS / DFS", category: "Reachability", complexity: "O(V + E)" },
    ],
  },
  {
    section: "Graph — Shortest Path",
    entries: [
      { href: "/labs/dijkstra", label: "Dijkstra", category: "Single Source", complexity: "O((V+E) log V)" },
      { href: "/labs/floyd-warshall", label: "Floyd-Warshall", category: "All Pairs", complexity: "O(V³)" },
    ],
  },
  {
    section: "Graph — MST",
    entries: [
      { href: "/labs/mst", label: "Prim / Kruskal", category: "Minimum Spanning Tree", complexity: "O(E log V)" },
    ],
  },
  {
    section: "Dynamic Programming",
    entries: [
      { href: "/labs/knapsack", label: "0/1 Knapsack", category: "Optimal Substructure", complexity: "O(n·W)" },
    ],
  },
  {
    section: "Backtracking",
    entries: [
      { href: "/labs/n-queens", label: "N-Queens", category: "Constraint Satisfaction", complexity: "O(N!)" },
    ],
  },
  {
    section: "Analysis",
    entries: [
      { href: "/labs/benchmark", label: "Benchmark Engine", category: "Empirical Comparison", complexity: "—" },
    ],
  },
];

export default function HomePage() {
  return (
    <>
      <TopBar />
      <main className="min-h-screen px-6 py-20">
      <div className="max-w-2xl mx-auto">
        {/* Hero */}
        <div className="mb-16">
          <p className="font-mono text-signal text-xs uppercase tracking-widest mb-3">
            Vol. I — Design &amp; Analysis of Algorithms
          </p>
          <h1 className="font-display text-5xl text-chalk mb-4">
            <span className="italic">AlgoMind</span>{" "}
            <span className="font-mono text-signal not-italic">X</span>
          </h1>
          <p className="font-body text-fog text-base leading-relaxed max-w-md">
            Watch algorithms think. Every entry below traces its own
            execution step by step — then compare, benchmark, and decide
            which one actually earns its keep.
          </p>
        </div>

        {/* Lab Index */}
        <div>
          {GROUPS.map((group) => (
            <div key={group.section} className="mb-10">
              <p className="font-mono text-xs text-dust uppercase tracking-widest mb-2 pb-2 border-b border-rule">
                {group.section}
              </p>
              <div>
                {group.entries.map((entry) => (
                  <a
                    key={entry.href}
                    href={entry.href}
                    className="group flex items-center gap-4 py-3 border-b border-rule/60 hover:border-signal/40 transition-colors"
                  >
                    <span className="inline-flex items-center justify-center border border-signal/40 text-signal font-mono text-xs px-2 py-1 rounded-sm tracking-tight whitespace-nowrap w-28 text-center shrink-0">
                      {entry.complexity}
                    </span>
                    <span className="flex-1 min-w-0">
                      <span className="block font-display text-lg text-chalk group-hover:text-signal transition-colors">
                        {entry.label}
                      </span>
                      <span className="block font-mono text-xs text-fog">
                        {entry.category}
                      </span>
                    </span>
                    <span className="font-mono text-fog group-hover:text-signal group-hover:translate-x-1 transition-all">
                      →
                    </span>
                  </a>
                ))}
              </div>
            </div>
          ))}
        </div>
      </div>
    </main>
    </>
  );
}
