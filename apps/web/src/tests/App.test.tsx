import { fireEvent, render, screen } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { App } from "../app/App";

describe("TestAfterlife Product Experience", () => {
  beforeEach(() => {
    window.location.hash = "#/";
    window.scrollTo = vi.fn();
    document.documentElement.setAttribute("data-theme", "light");
  });

  it("renders full editorial landing page with interactive revision tabs", () => {
    render(<App />);
    expect(
      screen.getByRole("heading", { name: "What did your test suite stop protecting?" }),
    ).toBeInTheDocument();
    expect(screen.getByRole("heading", { name: "How it works" })).toBeInTheDocument();
    expect(
      screen.getByRole("heading", { name: "Evidence and security boundaries" }),
    ).toBeInTheDocument();
    fireEvent.click(screen.getByRole("tab", { name: "v1.0" }));
    expect(screen.getByText(/Revision v1.0/i)).toBeInTheDocument();
  });

  it("renders clean neutral Survival Matrix with Evidence Inspector", () => {
    render(<App />);
    fireEvent.click(screen.getByRole("link", { name: "Launch workspace" }));
    expect(screen.getByRole("heading", { name: "Survival Matrix" })).toBeInTheDocument();
    expect(screen.getByLabelText("Cell Evidence Inspector")).toBeInTheDocument();
    fireEvent.click(screen.getAllByRole("button", { name: /Untested/i })[0]);
    expect(screen.getByText(/Never interpolated/i)).toBeInTheDocument();
  });

  it("opens Documentation and toggles Light/Dark theme", () => {
    render(<App />);
    fireEvent.click(screen.getAllByRole("link", { name: "Documentation" })[0]);
    expect(screen.getByRole("heading", { name: "Documentation" })).toBeInTheDocument();
    fireEvent.click(screen.getByRole("link", { name: "Settings" }));
    fireEvent.click(screen.getByRole("button", { name: /Theme: Light/i }));
    expect(document.documentElement.getAttribute("data-theme")).toBe("dark");
  });

  it("toggles Light/Dark theme with Ctrl+B", () => {
    render(<App />);
    expect(document.documentElement.getAttribute("data-theme")).toBe("light");
    fireEvent.keyDown(window, { key: "b", ctrlKey: true });
    expect(document.documentElement.getAttribute("data-theme")).toBe("dark");
    fireEvent.keyDown(window, { key: "B", ctrlKey: true });
    expect(document.documentElement.getAttribute("data-theme")).toBe("light");
  });

  it("scrolls to landing sections without navigating away under HashRouter", () => {
    const scrollSpy = vi.fn();
    Element.prototype.scrollIntoView = scrollSpy;
    render(<App />);
    fireEvent.click(screen.getByRole("button", { name: "Product" }));
    fireEvent.click(screen.getByRole("button", { name: "How it works" }));
    expect(scrollSpy).toHaveBeenCalledTimes(2);
    expect(
      screen.getByRole("heading", { name: "What did your test suite stop protecting?" }),
    ).toBeInTheDocument();
  });

  it("renders About and Contact pages with maintainer details and Gmail form", () => {
    render(<App />);
    fireEvent.click(screen.getAllByRole("link", { name: "About" })[0]);
    expect(screen.getByRole("heading", { name: "About TestAfterlife" })).toBeInTheDocument();
    fireEvent.click(screen.getAllByRole("link", { name: "Contact us" })[0]);
    expect(screen.getByRole("heading", { name: "Contact us" })).toBeInTheDocument();
    expect(screen.getByLabelText("Contact email form")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "linkedin.com/in/adityadivine" })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "github.com/adityadivine" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Send via Gmail" })).toBeInTheDocument();
  });

  it("renders Connected Mode loopback form on Settings and rejects non-loopback URLs", async () => {
    render(<App />);
    fireEvent.click(screen.getByRole("link", { name: "Launch workspace" }));
    fireEvent.click(screen.getByRole("link", { name: "Settings" }));
    expect(screen.getByLabelText("Local engine connection form")).toBeInTheDocument();
    const urlInput = screen.getByLabelText("Loopback engine URL");
    fireEvent.change(urlInput, { target: { value: "https://example.com" } });
    fireEvent.click(screen.getByRole("button", { name: "Connect local engine" }));
    expect(
      await screen.findByText(/Refusing non-loopback local engine URL/i),
    ).toBeInTheDocument();
  });
});
