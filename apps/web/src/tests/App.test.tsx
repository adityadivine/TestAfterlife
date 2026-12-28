import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { App } from "../app/App";

describe("App shell", () => {
  it("renders product title and tagline", () => {
    render(<App />);
    expect(screen.getByRole("heading", { name: "TestAfterlife" })).toBeInTheDocument();
    expect(screen.getByText(/Deleted tests still have something to say/i)).toBeInTheDocument();
  });
});
