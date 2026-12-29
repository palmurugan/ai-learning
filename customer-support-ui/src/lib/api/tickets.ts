import type {
  DebugSearch,
  ResolutionUpdate,
  SimilarTicket,
  Suggestion,
  SuggestionFeedback,
  Ticket,
  TicketCreate,
  TicketPage,
  TicketStatus,
} from "@/types/ticket";
import { apiFetch } from "./client";

export const PAGE_SIZE = 20;

export const listTickets = (
  offset: number,
  status?: TicketStatus,
  limit = PAGE_SIZE,
) => {
  const params = new URLSearchParams({
    limit: String(limit),
    offset: String(offset),
  });
  if (status) params.set("status", status);
  return apiFetch<TicketPage>(`/tickets?${params}`);
};

export const getTicket = (id: string) => apiFetch<Ticket>(`/tickets/${id}`);

export const createTicket = (payload: TicketCreate) =>
  apiFetch<Ticket>("/tickets", {
    method: "POST",
    body: JSON.stringify(payload),
  });

export const resolveTicket = (id: string, payload: ResolutionUpdate) =>
  apiFetch<Ticket>(`/tickets/${id}/resolution`, {
    method: "PATCH",
    body: JSON.stringify(payload),
  });

export const getSuggestions = (id: string) =>
  apiFetch<Suggestion>(`/tickets/${id}/suggestions`);

export const searchTickets = (query: string, limit = 5) =>
  apiFetch<SimilarTicket[]>("/tickets/search", {
    method: "POST",
    body: JSON.stringify({ query, limit }),
  });

export const debugSearch = (
  query: string,
  limit: number,
  threshold?: number,
) =>
  apiFetch<DebugSearch>("/tickets/search/debug", {
    method: "POST",
    body: JSON.stringify({ query, limit, threshold }),
  });

export const sendSuggestionFeedback = (
  ticketId: string,
  suggestionId: string,
  feedback: SuggestionFeedback,
) =>
  apiFetch<null>(`/tickets/${ticketId}/suggestions/${suggestionId}/feedback`, {
    method: "POST",
    body: JSON.stringify({ feedback }),
  });
