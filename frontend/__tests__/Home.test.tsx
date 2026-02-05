import "@testing-library/jest-dom";
import { render } from "@testing-library/react";

describe("Home", () => {
  it("renders the welcome message", async () => {
    // Dynamically import to handle async component
    const Home = (await import("../src/app/(dashboard)/page")).default;
    const element = await Home();
    const { container } = render(element);
    
    expect(container.textContent).toContain("We are thrilled to welcome you to our event");
    expect(container.textContent).toContain("Advanced GitHub Copilot Hands-on Workshop");
  });
});
