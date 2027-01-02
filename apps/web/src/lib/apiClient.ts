/**
 * Loopback-only Connected Mode API client.
 * Session tokens are held strictly in memory and never persisted to browser storage.
 */

const LOOPBACK_HOSTS = new Set(["127.0.0.1", "localhost", "[::1]"]);

export function validateLoopbackBaseUrl(baseUrl: string): string {
  const parsed = new URL(baseUrl);
  if (parsed.protocol !== "http:" && parsed.protocol !== "https:") {
    throw new Error(`Unsupported API protocol: ${parsed.protocol}`);
  }
  if (!LOOPBACK_HOSTS.has(parsed.hostname.toLowerCase())) {
    throw new Error(
      `Refusing non-loopback local engine URL (${parsed.hostname}); only loopback hosts are allowed.`,
    );
  }
  return baseUrl.replace(/\/+$/, "");
}

export class LocalEngineClient {
  private readonly baseUrl: string;
  private readonly token: string;

  constructor(baseUrl: string, sessionToken: string) {
    this.baseUrl = validateLoopbackBaseUrl(baseUrl);
    this.token = sessionToken.trim();
  }

  private headers(): Record<string, string> {
    const h: Record<string, string> = { "Content-Type": "application/json" };
    if (this.token) {
      h.Authorization = `Bearer ${this.token}`;
    }
    return h;
  }

  async checkHealth(): Promise<{ status: string; version: string; mode: string }> {
    const res = await fetch(`${this.baseUrl}/health`, { method: "GET" });
    if (!res.ok) {
      throw new Error(`Health check failed with HTTP ${res.status}`);
    }
    return res.json() as Promise<{ status: string; version: string; mode: string }>;
  }

  async getCapabilities(): Promise<Record<string, unknown>> {
    const res = await fetch(`${this.baseUrl}/capabilities`, {
      method: "GET",
      headers: this.headers(),
    });
    if (!res.ok) {
      throw new Error(`Capabilities request failed with HTTP ${res.status}`);
    }
    return res.json() as Promise<Record<string, unknown>>;
  }

  async listInvestigations(): Promise<unknown[]> {
    const res = await fetch(`${this.baseUrl}/investigations`, {
      method: "GET",
      headers: this.headers(),
    });
    if (!res.ok) {
      throw new Error(`List investigations failed with HTTP ${res.status}`);
    }
    return res.json() as Promise<unknown[]>;
  }

  async listRepositories(): Promise<unknown[]> {
    const res = await fetch(`${this.baseUrl}/repositories`, {
      method: "GET",
      headers: this.headers(),
    });
    if (!res.ok) {
      throw new Error(`List repositories failed with HTTP ${res.status}`);
    }
    return res.json() as Promise<unknown[]>;
  }

  async getInvestigation(id: string): Promise<Record<string, unknown>> {
    const res = await fetch(`${this.baseUrl}/investigations/${encodeURIComponent(id)}`, {
      method: "GET",
      headers: this.headers(),
    });
    if (!res.ok) {
      throw new Error(`Get investigation failed with HTTP ${res.status}`);
    }
    return res.json() as Promise<Record<string, unknown>>;
  }
}
