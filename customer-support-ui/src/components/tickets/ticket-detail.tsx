"use client";

import Link from "next/link";
import { useState } from "react";

import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Button, buttonVariants } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { useTicket } from "@/hooks/use-tickets";
import { ApiError } from "@/lib/api/client";
import { formatDateTime } from "@/lib/format";
import { ResolutionForm } from "./resolution-form";
import { StatusBadge } from "./status-badge";
import { SuggestionCard } from "./suggestion-card";

export function TicketDetail({ id }: { id: string }) {
  const { data: ticket, isPending, error, refetch } = useTicket(id);
  const [prefill, setPrefill] = useState<{ text: string } | null>(null);

  if (isPending) {
    return (
      <div className="grid gap-4" aria-label="Loading ticket">
        <Skeleton className="h-8 w-2/3" />
        <Skeleton className="h-40 w-full" />
      </div>
    );
  }

  if (error) {
    const notFound = error instanceof ApiError && error.isNotFound;
    return (
      <Alert variant="destructive">
        <AlertTitle>
          {notFound ? "Ticket not found" : "Could not load ticket"}
        </AlertTitle>
        <AlertDescription>
          {error.message}{" "}
          {notFound ? (
            <Link href="/tickets" className="underline">
              Back to tickets
            </Link>
          ) : (
            <Button variant="link" size="sm" onClick={() => refetch()}>
              Retry
            </Button>
          )}
        </AlertDescription>
      </Alert>
    );
  }

  return (
    <div className="grid gap-6">
      <div className="grid gap-2">
        <div className="flex items-start justify-between gap-4">
          <h1 className="text-2xl font-semibold tracking-tight">
            {ticket.title}
          </h1>
          <StatusBadge status={ticket.status} />
        </div>
        <p className="text-xs text-muted-foreground">
          Created {formatDateTime(ticket.created_at)}
          {ticket.resolved_at &&
            ` · Resolved ${formatDateTime(ticket.resolved_at)}`}
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Description</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="whitespace-pre-wrap text-sm">{ticket.description}</p>
        </CardContent>
      </Card>

      {ticket.status === "open" && (
        <SuggestionCard
          ticketId={ticket.id}
          onUse={(text) => setPrefill({ text })}
        />
      )}

      <Card>
        <CardHeader>
          <CardTitle>Resolution</CardTitle>
          <CardDescription>
            {ticket.status === "open"
              ? "Describe how this ticket was resolved to close it."
              : "This ticket is resolved and its resolution is final."}
          </CardDescription>
        </CardHeader>
        <CardContent>
          {ticket.status === "open" ? (
            <ResolutionForm ticketId={ticket.id} prefill={prefill} />
          ) : (
            <p className="whitespace-pre-wrap text-sm">{ticket.resolution}</p>
          )}
        </CardContent>
      </Card>

      <Link
        href="/tickets"
        className={buttonVariants({ variant: "ghost", className: "w-fit" })}
      >
        ← All tickets
      </Link>
    </div>
  );
}
