export type TicketStatus = "open" | "resolved";

export interface Ticket {
  id: string;
  title: string;
  description: string;
  resolution: string | null;
  status: TicketStatus;
  created_at: string;
  updated_at: string;
  resolved_at: string | null;
}

export interface TicketPage {
  items: Ticket[];
  total: number;
  limit: number;
  offset: number;
}

export interface TicketCreate {
  title: string;
  description: string;
}

export interface ResolutionUpdate {
  resolution: string;
}

export interface SimilarTicket {
  id: string;
  title: string;
  description: string;
  resolution: string | null;
  similarity: number;
  resolved_at: string | null;
}

export interface Suggestion {
  suggestion_id: string | null;
  suggested_resolution: string | null;
  confidence: "high" | "medium" | "low" | null;
  matches: SimilarTicket[];
  generation_error: boolean;
}

export type SuggestionFeedback = "accepted" | "rejected";

export interface DebugMatch extends SimilarTicket {
  distance: number;
  above_threshold: boolean;
}

export interface DebugSearch {
  query: string;
  embedding_model: string;
  threshold: number;
  results: DebugMatch[];
}
