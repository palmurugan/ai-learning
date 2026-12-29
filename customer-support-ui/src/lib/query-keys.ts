export const ticketKeys = {
  all: ["tickets"] as const,
  lists: () => [...ticketKeys.all, "list"] as const,
  list: (status?: string) => [...ticketKeys.lists(), status ?? "all"] as const,
  detail: (id: string) => [...ticketKeys.all, "detail", id] as const,
  suggestions: (id: string) => [...ticketKeys.all, "suggestions", id] as const,
  search: (query: string) => [...ticketKeys.all, "search", query] as const,
};
