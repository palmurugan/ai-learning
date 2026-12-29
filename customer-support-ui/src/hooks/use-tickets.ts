"use client";

import {
  useInfiniteQuery,
  useMutation,
  useQuery,
  useQueryClient,
} from "@tanstack/react-query";

import { useEffect, useState } from "react";

import {
  createTicket,
  debugSearch,
  getSuggestions,
  getTicket,
  listTickets,
  resolveTicket,
  searchTickets,
  sendSuggestionFeedback,
} from "@/lib/api/tickets";
import { ticketKeys } from "@/lib/query-keys";
import type {
  ResolutionUpdate,
  SuggestionFeedback,
  TicketCreate,
  TicketPage,
  TicketStatus,
} from "@/types/ticket";

const SEARCH_DEBOUNCE_MS = 500;
const SEARCH_MIN_CHARS = 10;

/** Suggested resolution (and cited past tickets) for an open ticket. */
export function useSuggestions(id: string, enabled: boolean) {
  return useQuery({
    queryKey: ticketKeys.suggestions(id),
    queryFn: () => getSuggestions(id),
    enabled,
    // Each fetch is logged server-side and may call the LLM; don't refetch on focus.
    staleTime: Infinity,
    retry: false,
  });
}

/** Debounced similar-resolved-ticket search for text the user is still typing. */
export function useSimilarSearch(text: string) {
  const trimmed = text.trim();
  const [debounced, setDebounced] = useState("");
  useEffect(() => {
    const delay = trimmed.length >= SEARCH_MIN_CHARS ? SEARCH_DEBOUNCE_MS : 0;
    const handle = setTimeout(() => setDebounced(trimmed), delay);
    return () => clearTimeout(handle);
  }, [trimmed]);

  const query =
    trimmed.length >= SEARCH_MIN_CHARS && debounced.length >= SEARCH_MIN_CHARS
      ? debounced
      : "";
  return useQuery({
    queryKey: ticketKeys.search(query),
    queryFn: () => searchTickets(query),
    enabled: query !== "",
    staleTime: 60_000,
    retry: false,
  });
}

export function useSuggestionFeedback(ticketId: string) {
  return useMutation({
    mutationFn: ({
      suggestionId,
      feedback,
    }: {
      suggestionId: string;
      feedback: SuggestionFeedback;
    }) => sendSuggestionFeedback(ticketId, suggestionId, feedback),
  });
}

export function useTickets(status?: TicketStatus) {
  return useInfiniteQuery({
    queryKey: ticketKeys.list(status),
    queryFn: ({ pageParam }) => listTickets(pageParam, status),
    initialPageParam: 0,
    getNextPageParam: (lastPage: TicketPage) => {
      const next = lastPage.offset + lastPage.items.length;
      return next < lastPage.total ? next : undefined;
    },
  });
}

export function useTicket(id: string) {
  return useQuery({
    queryKey: ticketKeys.detail(id),
    queryFn: () => getTicket(id),
    retry: (count, error) =>
      !(error as { isNotFound?: boolean }).isNotFound && count < 2,
  });
}

export function useCreateTicket() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (payload: TicketCreate) => createTicket(payload),
    onSuccess: (ticket) => {
      queryClient.setQueryData(ticketKeys.detail(ticket.id), ticket);
      queryClient.invalidateQueries({ queryKey: ticketKeys.lists() });
    },
  });
}

export function useResolveTicket(id: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (payload: ResolutionUpdate) => resolveTicket(id, payload),
    onSuccess: (ticket) => {
      queryClient.setQueryData(ticketKeys.detail(id), ticket);
      queryClient.invalidateQueries({ queryKey: ticketKeys.lists() });
    },
    // 409: the ticket was resolved elsewhere; refetch so the page shows its current state.
    onError: () =>
      queryClient.invalidateQueries({ queryKey: ticketKeys.detail(id) }),
  });
}

/** Manual vector-search run for evaluating retrieval quality (not cached across runs). */
export function useDebugSearch() {
  return useMutation({
    mutationFn: (p: { query: string; limit: number; threshold?: number }) =>
      debugSearch(p.query, p.limit, p.threshold),
  });
}
