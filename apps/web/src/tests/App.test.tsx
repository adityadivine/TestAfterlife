import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { App } from "../app/App";

describe("TestAfterlife Workbench", () => {
  it("renders editorial landing page with historical trace preview", () => {
    render(<App />);
    expect(
      screen.getByRole("heading", { name: "Deleted tests still have something to say." }),
    ).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Open Workspace" })).toBeInTheDocument();
  });

  it("navigates to Survival Matrix and inspects cell evidence without raw abbreviations", () => {
    render(<App />);
    fireEvent.click(screen.getByRole("link", { name: "Open Survival Matrix" }));
    expect(screen.getByRole("heading", { name: "Behavioural Survival Matrix" })).toBeInTheDocument();
    expect(screen.getByLabelText("Cell Evidence Inspector")).toBeInTheDocument();
    expect(screen.queryByText("API-")).not.toBeInTheDocument();
    expect(screen.queryByText("FIX-")).not.toBeInTheDocument();
    fireEvent.click(screen.getAllByRole("button", { name: /Untested/i })[0]);
    expect(screen.getByText(/Never interpolated/i)).toBeInTheDocument();
  });

  it("filters Test Graveyard and inspects deleted test assertions", () => {
    render(<App />);
    fireEvent.click(screen.getByRole("link", { name: "Test Graveyard" }));
    const input = screen.getByLabelText("Filter graveyard");
    fireEvent.change(input, { target: { value: "legacy_csv" } });
    expect(screen.getAllByText(/test_legacy_csv_format/i).length).toBeGreaterThan(0);
  });

  it("toggles dark and light theme inside workspace", () => {
    render(<App />);
    fireEvent.click(screen.getByRole("link", { name: "Settings" }));
    const btn = screen.getByRole("button", { name: /Theme:/i });
    fireEvent.click(btn);
    expect(document.documentElement.getAttribute("data-theme")).toBe("light");
  });

  it("opens Documentation page from navbar and explains features", () => {
    render(<App />);
    fireEvent.click(screen.getByRole("link", { name: "Documentation" }));
    expect(screen.getByRole("heading", { name: "Documentation" })).toBeInTheDocument();
    expect(screen.getByRole("heading", { name: "Behavioural Survival Matrix" })).toBeInTheDocument();
    expect(screen.getByRole("heading", { name: "Assertion Archaeology" })).toBeInTheDocument();
  });
});
