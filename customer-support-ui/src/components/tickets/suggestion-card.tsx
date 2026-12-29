"use client";

import { Sparkles } from "lucide-react";
import Link from "next/link";
import { useState } from "react";
import { toast } from "sonner";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { useSuggestionFeedback, useSuggestions } from "@/hooks/use-tickets";
import type { SimilarTicket } from "@/types/ticket";

const percent = (similarity: number) => `${Math.round(similarity * 100)}%`;

function Matches({ matches }: { matches: SimilarTicket[] }) {
  return (
    <ul className="grid gap-1 text-sm">
      {matches.map((match) => (
        <li key={match.id} className="flex items-center justify-between gap-2">
          <Link
            href={`/tickets/${match.id}`}
            className="truncate underline-offset-4 hover:underline"
          >
            {match.title}
          </Link>
          <Badge variant="outline">{percent(match.similarity)} match</Badge>
        </li>
      ))}
    </ul>
  );
}

export function SuggestionCard({
  ticketId,
  onUse,
}: {
  ticketId: string;
  onUse: (resolution: string) => void;
}) {
  const { data, isPending, error } = useSuggestions(ticketId, true);
  const feedback = useSuggestionFeedback(ticketId);
  const [dismissed, setDismissed] = useState(false);

  if (isPending) {
    return (
      <Skeleton
        className="h-28 w-full"
        aria-label="Looking for similar tickets"
      />
    );
  }
  // Suggestions are an optional aid: stay quiet when there is nothing useful to show.
  if (error || dismissed || data.matches.length === 0) return null;

  const { suggestion_id: suggestionId, suggested_resolution: resolution } =
    data;

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <Sparkles className="size-4" />
          Suggested resolution
          {data.confidence && (
            <Badge variant="secondary">{data.confidence} confidence</Badge>
          )}
        </CardTitle>
        <CardDescription>
          {resolution
            ? "Based on similar tickets that were resolved before."
            : data.generation_error
              ? "Could not generate a suggestion, but these resolved tickets look similar."
              : "Similar resolved tickets."}
        </CardDescription>
      </CardHeader>
      <CardContent className="grid gap-4">
        {resolution && (
          <p className="whitespace-pre-wrap text-sm">{resolution}</p>
        )}
        <Matches matches={data.matches} />
        {resolution && (
          <div className="flex gap-2">
            <Button type="button" size="sm" onClick={() => onUse(resolution)}>
              Use this
            </Button>
            <Button
              type="button"
              size="sm"
              variant="ghost"
              disabled={feedback.isPending}
              onClick={() => {
                setDismissed(true);
                if (suggestionId) {
                  feedback.mutate(
                    { suggestionId, feedback: "rejected" },
                    { onError: (e) => toast.error(e.message) },
                  );
                }
              }}
            >
              Not helpful
            </Button>
          </div>
        )}
      </CardContent>
    </Card>
  );
}

export { Matches as SimilarTicketList };
