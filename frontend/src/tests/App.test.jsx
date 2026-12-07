import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { beforeEach, describe, expect, it, vi } from "vitest";
import apiClient from "../api/client";
import { AuthProvider } from "../context/AuthContext";
import { CreateRequestPage } from "../pages/CreateRequestPage";
import { RequestListPage } from "../pages/RequestListPage";

vi.mock("../api/client", () => ({
  default: {
    get: vi.fn(),
    post: vi.fn(),
    put: vi.fn(),
    patch: vi.fn(),
    delete: vi.fn(),
    interceptors: {
      request: { use: vi.fn() },
      response: { use: vi.fn() },
    },
  },
}));

function renderWithProviders(ui) {
  localStorage.setItem("smartfix_token", "fake-jwt-token");
  localStorage.setItem(
    "smartfix_user",
    JSON.stringify({
      user_id: "EMP106",
      name: "Vikram",
      email: "vikram@smartfix.com",
      role: "Employee",
      department: "Software Development",
    })
  );
  return render(
    <AuthProvider>
      <MemoryRouter>{ui}</MemoryRouter>
    </AuthProvider>
  );
}

describe("SmartFix Frontend Automated Tests", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    localStorage.clear();
  });

  it("TC16: displays validation errors when submitting empty service request form", async () => {
    const user = userEvent.setup();
    renderWithProviders(<CreateRequestPage />);

    await user.click(screen.getByRole("button", { name: /submit request/i }));

    expect(await screen.findByText("Asset ID is required.")).toBeInTheDocument();
    expect(screen.getByText("Issue title must contain at least 5 characters.")).toBeInTheDocument();
    expect(screen.getByText("Description must contain at least 10 characters.")).toBeInTheDocument();
    expect(screen.getByText("Please select a valid priority.")).toBeInTheDocument();
    expect(screen.getByText("Service request submission failed.")).toBeInTheDocument();
  });

  it("TC17: renders service request list from API response", async () => {
    apiClient.get.mockResolvedValueOnce({
      data: {
        total: 2,
        page: 1,
        limit: 10,
        total_pages: 1,
        items: [
          {
            request_id: "SR101",
            employee_id: "EMP101",
            employee_name: "Rahul",
            asset_id: "LAP101",
            asset_type: "Laptop",
            title: "Laptop not starting",
            priority: "High",
            status: "Open",
            engineer_id: null,
          },
          {
            request_id: "SR102",
            employee_id: "EMP102",
            employee_name: "Priya",
            asset_id: "MON102",
            asset_type: "Monitor",
            title: "Display flickering",
            priority: "Medium",
            status: "In Progress",
            engineer_id: "ENG201",
          },
        ],
      },
    });

    renderWithProviders(<RequestListPage />);

    await waitFor(() => {
      expect(screen.getByText("SR101")).toBeInTheDocument();
      expect(screen.getByText("Laptop not starting")).toBeInTheDocument();
      expect(screen.getByText("SR102")).toBeInTheDocument();
      expect(screen.getByText("Display flickering")).toBeInTheDocument();
    });
  });

  it("TC18: renders loading and error states when API call fails", async () => {
    apiClient.get.mockRejectedValueOnce({
      response: { data: { detail: "Backend service unavailable." } },
    });

    renderWithProviders(<RequestListPage />);
    expect(screen.getByText(/loading service requests/i)).toBeInTheDocument();

    expect(await screen.findByText("Backend service unavailable.")).toBeInTheDocument();
  });
});
