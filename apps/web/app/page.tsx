const LABS = [
  { href: "/labs/quick-sort", label: "Quick Sort", category: "Sorting" },
  { href: "/labs/merge-sort", label: "Merge Sort", category: "Sorting" },
  { href: "/labs/stack", label: "Stack", category: "Data Structure" },
  { href: "/labs/graph-traversal", label: "BFS / DFS", category: "Graph Traversal" },
  { href: "/labs/dijkstra", label: "Dijkstra", category: "Shortest Path" },
  { href: "/labs/mst", label: "Prim / Kruskal", category: "MST" },
  { href: "/labs/floyd-warshall", label: "Floyd-Warshall", category: "Shortest Path" },
  { href: "/labs/knapsack", label: "0/1 Knapsack", category: "Dynamic Programming" },
  { href: "/labs/n-queens", label: "N-Queens", category: "Backtracking" },
  { href: "/labs/benchmark", label: "Benchmark Engine", category: "Compare Algorithms" },
];

export default function HomePage() {
  return (
    <main className="min-h-screen flex flex-col items-center px-6 py-16">
      <h1 className="font-heading text-4xl font-bold text-text-primary mb-3">
        AlgoMind X
      </h1>
      <p className="font-body text-text-secondary max-w-md text-center mb-10">
        Visualize, benchmark, compare, and get AI-powered recommendations
        for algorithms.
      </p>

      <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-3 max-w-3xl w-full">
        {LABS.map((lab) => (
          <a
            key={lab.href}
            href={lab.href}
            className="rounded-md border border-border bg-bg-secondary hover:bg-bg-tertiary px-4 py-3 transition-colors"
          >
            <p className="text-text-primary text-sm font-body">{lab.label}</p>
            <p className="text-text-secondary text-xs font-mono mt-0.5">{lab.category}</p>
          </a>
        ))}
      </div>
    </main>
  );
}
