"use client";

import Link from "next/link";
import { useState, type FormEvent } from "react";

import { Alert, AlertDescription } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { useDebugSearch } from "@/hooks/use-tickets";

export function SearchLab() {
  const [query, setQuery] = useState("");
  const [limit, setLimit] = useState("5");
  const [threshold, setThreshold] = useState("");
  const search = useDebugSearch();

  const onSubmit = (e: FormEvent) => {
    e.preventDefault();
    const text = query.trim();
    if (!text) return;
    const t = threshold.trim() === "" ? undefined : Number(threshold);
    search.mutate({
      query: text,
      limit: Math.min(20, Math.max(1, Number(limit) || 5)),
      threshold: t !== undefined && t >= 0 && t <= 1 ? t : undefined,
    });
  };

  const data = search.data;

  return (
    <div className="grid gap-6">
      <form onSubmit={onSubmit} className="grid gap-4">
        <div className="grid gap-2">
          <Label htmlFor="query">Query</Label>
          <Textarea
            id="query"
            rows={3}
            maxLength={2000}
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="e.g. Login fails after password change"
          />
        </div>
        <div className="flex flex-wrap items-end gap-4">
          <div className="grid gap-2">
            <Label htmlFor="limit">Top-k (1–20)</Label>
            <Input
              id="limit"
              type="number"
              min={1}
              max={20}
              className="w-24"
              value={limit}
              onChange={(e) => setLimit(e.target.value)}
            />
          </div>
          <div className="grid gap-2">
            <Label htmlFor="threshold">Threshold (0–1, optional)</Label>
            <Input
              id="threshold"
              type="number"
              step="0.01"
              min={0}
              max={1}
              className="w-40"
              placeholder="server default"
              value={threshold}
              onChange={(e) => setThreshold(e.target.value)}
            />
          </div>
          <Button type="submit" disabled={search.isPending || !query.trim()}>
            {search.isPending ? "Searching…" : "Search"}
          </Button>
        </div>
      </form>

      {search.error && (
        <Alert variant="destructive">
          <AlertDescription>{search.error.message}</AlertDescription>
        </Alert>
      )}

      {data && (
        <div className="grid gap-3">
          <p className="text-xs text-muted-foreground">
            Model {data.embedding_model} · threshold {data.threshold} ·{" "}
            {data.results.length} result(s)
          </p>
          {data.results.length === 0 && (
            <p className="text-sm">
              No resolved tickets with embeddings were found.
            </p>
          )}
          {data.results.map((m, i) => (
            <Card key={m.id} className={m.above_threshold ? "" : "opacity-60"}>
              <CardHeader>
                <CardTitle className="flex items-center justify-between gap-2 text-base">
                  <Link
                    href={`/tickets/${m.id}`}
                    className="underline-offset-4 hover:underline"
                  >
                    {i + 1}. {m.title}
                  </Link>
                  <span className="flex shrink-0 gap-2">
                    <Badge variant={m.above_threshold ? "default" : "outline"}>
                      {m.above_threshold ? "above" : "below"} threshold
                    </Badge>
                    <Badge variant="secondary">
                      sim {m.similarity.toFixed(3)}
                    </Badge>
                    <Badge variant="outline">dist {m.distance.toFixed(3)}</Badge>
                  </span>
                </CardTitle>
              </CardHeader>
              <CardContent className="grid gap-2 text-sm">
                <p className="whitespace-pre-wrap text-muted-foreground">
                  {m.description}
                </p>
                {m.resolution && (
                  <p className="whitespace-pre-wrap">
                    <span className="font-medium">Resolution: </span>
                    {m.resolution}
                  </p>
                )}
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
