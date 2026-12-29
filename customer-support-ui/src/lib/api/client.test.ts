import { afterEach, describe, expect, it, vi } from "vitest";

import { apiFetch, ApiError, toApiError } from "./client";

describe("toApiError", () => {
  it("uses a string detail as the message", () => {
    const error = toApiError(404, { detail: "Ticket abc not found" });
    expect(error.message).toBe("Ticket abc not found");
    expect(error.isNotFound).toBe(true);
  });

  it("maps FastAPI 422 items to field errors", () => {
    const error = toApiError(422, {
      detail: [
        {
          loc: ["body", "title"],
          msg: "String should have at least 1 character",
        },
      ],
    });
    expect(error.fieldErrors).toEqual([
      { field: "title", message: "String should have at least 1 character" },
    ]);
    expect(error.message).toBe("String should have at least 1 character");
  });

  it("falls back to a generic message", () => {
    expect(toApiError(500, null).message).toBe("Request failed (500)");
  });
});

describe("apiFetch", () => {
  afterEach(() => vi.unstubAllGlobals());

  it("throws ApiError with status 0 when the network fails", async () => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError("failed")));
    await expect(apiFetch("/tickets")).rejects.toMatchObject({ status: 0 });
  });

  it("throws the normalized error on a non-2xx response", async () => {
    vi.stubGlobal(
      "fetch",
      vi
        .fn()
        .mockResolvedValue(
          new Response(JSON.stringify({ detail: "nope" }), { status: 404 }),
        ),
    );
    await expect(apiFetch("/tickets/x")).rejects.toBeInstanceOf(ApiError);
  });
});
