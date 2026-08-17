import { describe, expect, it } from "vitest";
import { render, screen } from "@testing-library/react";
import { Badge } from "@/components/ui/badge";

describe("Badge", () => {
  it("renders its children", () => {
    render(<Badge>Confirmed</Badge>);
    expect(screen.getByText("Confirmed")).toBeInTheDocument();
  });

  it("applies a custom className alongside variant classes", () => {
    render(<Badge className="bg-success-tint text-success">Resolved</Badge>);
    const badge = screen.getByText("Resolved");
    expect(badge.className).toContain("bg-success-tint");
    expect(badge.className).toContain("text-success");
  });
});
