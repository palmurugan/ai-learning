import { SearchLab } from "@/components/tickets/search-lab";

export const metadata = { title: "Search lab" };

export default function SearchPage() {
  return (
    <div className="grid gap-6">
      <div className="grid gap-1">
        <h1 className="text-2xl font-semibold tracking-tight">Search lab</h1>
        <p className="text-sm text-muted-foreground">
          Run a vector search against resolved tickets and inspect similarity,
          distance and the threshold cut-off to evaluate retrieval quality.
        </p>
      </div>
      <SearchLab />
    </div>
  );
}
