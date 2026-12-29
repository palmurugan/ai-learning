import { z } from "zod";

// Mirrors the backend limits in support_rag/schemas/ticket.py.
export const TITLE_MAX_LENGTH = 255;

export const ticketCreateSchema = z.object({
  title: z.string().trim().min(1, "Title is required").max(TITLE_MAX_LENGTH),
  description: z.string().trim().min(1, "Description is required"),
});

export const resolutionUpdateSchema = z.object({
  resolution: z.string().trim().min(1, "Resolution is required"),
});
