import { describe, expect, it, vi } from "vitest";
import { LocalEngineClient, validateLoopbackBaseUrl } from "../lib/apiClient";

describe("LocalEngineClient", () => {
  it("rejects non-loopback engine URLs", () => {
    expect(() => validateLoopbackBaseUrl("https://evil.example.com")).toThrow(/non-loopback/i);
    expect(validateLoopbackBaseUrl("http://127.0.0.1:8000/")).toBe("http://127.0.0.1:8000");
  });

  it("sends ephemeral Bearer token on protected calls", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({ deterministic_core: true }),
    });
    vi.stubGlobal("fetch", fetchMock);

    const client = new LocalEngineClient("http://127.0.0.1:8000", "tok-123");
    const caps = await client.getCapabilities();
    expect(caps.deterministic_core).toBe(true);
    expect(fetchMock).toHaveBeenCalledWith(
      "http://127.0.0.1:8000/capabilities",
      expect.objectContaining({
        headers: expect.objectContaining({ Authorization: "Bearer tok-123" }),
      }),
    );

    vi.unstubAllGlobals();
  });
});
