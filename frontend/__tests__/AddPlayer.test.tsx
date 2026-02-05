import "@testing-library/jest-dom";
import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import AddPlayer from "../src/app/(dashboard)/add-player/page";

// Mock fetch
global.fetch = jest.fn();

// Suppress expected router errors in tests
const originalError = console.error;
beforeAll(() => {
  console.error = jest.fn();
});

afterAll(() => {
  console.error = originalError;
});

describe("AddPlayer", () => {
  beforeEach(() => {
    (global.fetch as jest.Mock).mockClear();
  });

  it("renders the add player form", () => {
    render(<AddPlayer />);
    expect(screen.getByText("Create New NBA Player")).toBeInTheDocument();
    expect(screen.getByLabelText("Name:")).toBeInTheDocument();
    expect(screen.getByLabelText("Position:")).toBeInTheDocument();
    expect(screen.getByLabelText("Team:")).toBeInTheDocument();
  });

  it("submits form with player data", async () => {
    (global.fetch as jest.Mock).mockResolvedValueOnce({
      ok: true,
      json: async () => ({ success: true }),
    });

    render(<AddPlayer />);
    
    const nameInput = screen.getByLabelText("Name:");
    const positionInput = screen.getByLabelText("Position:");
    const teamInput = screen.getByLabelText("Team:");
    const submitButton = screen.getByText("Create Player");

    fireEvent.change(nameInput, { target: { value: "Test Player" } });
    fireEvent.change(positionInput, { target: { value: "Guard" } });
    fireEvent.change(teamInput, { target: { value: "Test Team" } });
    fireEvent.click(submitButton);

    await waitFor(() => {
      expect(global.fetch).toHaveBeenCalledWith(
        expect.stringContaining("/api/players"),
        expect.objectContaining({
          method: "POST",
          headers: { "Content-Type": "application/json" },
        })
      );
    });
  });

  it("displays error message on failed submission", async () => {
    (global.fetch as jest.Mock).mockResolvedValueOnce({
      ok: false,
      status: 404,
    });

    render(<AddPlayer />);
    
    const nameInput = screen.getByLabelText("Name:");
    const positionInput = screen.getByLabelText("Position:");
    const teamInput = screen.getByLabelText("Team:");
    const submitButton = screen.getByText("Create Player");

    fireEvent.change(nameInput, { target: { value: "Test Player" } });
    fireEvent.change(positionInput, { target: { value: "Guard" } });
    fireEvent.change(teamInput, { target: { value: "Test Team" } });
    fireEvent.click(submitButton);

    await waitFor(() => {
      expect(screen.getByText(/Error 404/i)).toBeInTheDocument();
    });
  });
});
