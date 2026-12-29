import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { App } from "../app/App";

describe("TestAfterlife Workbench", () => {
  it("renders landing page with static mode and synthetic demo badge", () => {
    render(<App />);
    expect(screen.getByRole("heading", { name: "TestAfterlife" })).toBeInTheDocument();
    expect(screen.getByText("Static Mode")).toBeInTheDocument();
    expect(screen.getByText(/Synthetic Demo Data/i)).toBeInTheDocument();
  });

  it("navigates to Survival Matrix and inspects cell evidence", () => {
    render(<App />);
    fireEvent.click(screen.getByRole("link", { name: "Survival Matrix" }));
    expect(screen.getByRole("heading", { name: "Behavioural Survival Matrix" })).toBeInTheDocument();
    fireEvent.click(screen.getAllByRole("button", { name: "UNTESTED" })[0]);
    expect(screen.getByText(/Cell Evidence Inspection/i)).toBeInTheDocument();
  });

  it("filters Test Graveyard by query", () => {
    render(<App />);
    fireEvent.click(screen.getByRole("link", { name: "Test Graveyard" }));
    const input = screen.getByLabelText("Filter graveyard");
    fireEvent.change(input, { target: { value: "legacy_csv" } });
    expect(screen.getByText(/test_legacy_csv_format/i)).toBeInTheDocument();
  });

  it("navigates to Resurrection Lab and Recommendations", () => {
    render(<App />);
    fireEvent.click(screen.getByRole("link", { name: "Resurrection Lab" }));
    expect(screen.getByRole("heading", { name: "Resurrection Laboratory" })).toBeInTheDocument();
    fireEvent.click(screen.getByRole("link", { name: "Recommendations" }));
    expect(screen.getByRole("heading", { name: "Restoration Recommendations" })).toBeInTheDocument();
  });

  it("renders AI Assistant workspace with offline disclosure", () => {
    render(<App />);
    fireEvent.click(screen.getByRole("link", { name: "AI Assistant" }));
    expect(
      screen.getByRole("heading", { name: "AI Investigation Assistant (Optional)" }),
    ).toBeInTheDocument();
    expect(screen.getByText(/Local Ollama unavailable in Static Mode/i)).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Explain deletion" }));
    expect(screen.getByText(/Workflow Preview/i)).toBeInTheDocument();
  });
});
