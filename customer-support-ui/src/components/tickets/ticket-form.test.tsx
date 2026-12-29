import "@testing-library/jest-dom/vitest";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { Activity } from "react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { TicketForm } from "./ticket-form";

const push = vi.fn();
const createTicket = vi.fn();
const searchTickets = vi.fn();

vi.mock("next/navigation", () => ({
  useRouter: () => ({ push }),
}));

vi.mock("@/lib/api/tickets", () => ({
  createTicket: (...args: unknown[]) => createTicket(...args),
  searchTickets: (...args: unknown[]) => searchTickets(...args),
}));

vi.mock("sonner", () => ({
  toast: { success: vi.fn(), error: vi.fn() },
}));

function renderForm(mode: "visible" | "hidden", queryClient: QueryClient) {
  return (
    <QueryClientProvider client={queryClient}>
      <Activity mode={mode}>
        <TicketForm />
      </Activity>
    </QueryClientProvider>
  );
}

describe("TicketForm", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    createTicket.mockResolvedValue({
      id: "ticket-1",
      title: "Login fails",
      description: "Cannot login after password reset",
      status: "open",
      resolution: null,
      created_at: "2026-12-29T00:00:00Z",
      resolved_at: null,
    });
    searchTickets.mockResolvedValue([
      {
        id: "resolved-1",
        title: "Password reset loop",
        description: "Old issue",
        resolution: "Cleared session cookies",
        similarity: 0.91,
        resolved_at: "2026-12-28T00:00:00Z",
      },
    ]);
  });

  it("resets form inputs and similar matches when revisited after submit", async () => {
    const user = userEvent.setup();
    const queryClient = new QueryClient({
      defaultOptions: { queries: { retry: false } },
    });

    const { rerender } = render(renderForm("visible", queryClient));

    const titleInput = screen.getByLabelText("Title") as HTMLInputElement;
    const descriptionInput = screen.getByLabelText(
      "Description",
    ) as HTMLTextAreaElement;

    await user.type(titleInput, "Login fails");
    await user.type(descriptionInput, "Cannot login after password reset");

    await screen.findByText("Password reset loop");

    await user.click(screen.getByRole("button", { name: "Create ticket" }));

    await waitFor(() => {
      expect(push).toHaveBeenCalledWith("/tickets/ticket-1");
    });

    // Simulate Next.js Cache Components hiding and restoring the route via <Activity>.
    rerender(renderForm("hidden", queryClient));
    rerender(renderForm("visible", queryClient));

    expect(screen.getByLabelText("Title")).toHaveValue("");
    expect(screen.getByLabelText("Description")).toHaveValue("");
    expect(screen.getByText("0/255")).toBeInTheDocument();
    expect(screen.queryByText("Password reset loop")).not.toBeInTheDocument();

    // Typing a new ticket after returning must not briefly re-show the previous ticket's matches.
    await user.type(screen.getByLabelText("Title"), "Billing question");
    await user.type(
      screen.getByLabelText("Description"),
      "Need invoice copy for last month",
    );
    expect(screen.queryByText("Password reset loop")).not.toBeInTheDocument();
  });
});
