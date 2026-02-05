import "@testing-library/jest-dom";
import { render, screen, waitFor } from "@testing-library/react";
import PlayersInfo from "../src/app/(dashboard)/players-info/page";

// Mock fetch
global.fetch = jest.fn();

// Mock Lucide icons
jest.mock('lucide-react', () => ({
  AlertCircle: () => <div data-testid="alert-icon">AlertCircle</div>,
  User: () => <div data-testid="user-icon">User</div>,
  Users: () => <div data-testid="users-icon">Users</div>,
}));

describe("PlayersInfo", () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  it("renders loading state initially", () => {
    (global.fetch as jest.Mock).mockImplementation(() => new Promise(() => {}));
    
    render(<PlayersInfo />);
    
    // Check if loading skeletons are present (they have specific className patterns)
    const skeletons = document.querySelectorAll('[class*="animate-pulse"]');
    expect(skeletons.length).toBeGreaterThan(0);
  });

  it("displays error message on fetch failure", async () => {
    (global.fetch as jest.Mock).mockRejectedValueOnce(new Error("Network error"));

    render(<PlayersInfo />);
    
    await waitFor(() => {
      expect(screen.getByText("Network error: Failed to connect to the server")).toBeInTheDocument();
    }, { timeout: 3000 });
  });

  it("displays players when fetch succeeds", async () => {
    const mockPlayers = [
      {
        id: 1,
        name: "Test Player",
        team: "Test Team",
        position: "Guard",
        height: "6'5\"",
        weight: "200 lbs"
      }
    ];

    (global.fetch as jest.Mock).mockResolvedValueOnce({
      ok: true,
      json: async () => mockPlayers,
    });

    render(<PlayersInfo />);
    
    await waitFor(() => {
      expect(screen.getByText("Test Player")).toBeInTheDocument();
    }, { timeout: 3000 });
  });
});
