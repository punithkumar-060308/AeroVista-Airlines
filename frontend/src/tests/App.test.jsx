import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { SearchForm } from "../components/SearchForm";
import { SeatMap } from "../components/SeatMap";

describe("SearchForm", () => {
  it("validates same origin and destination", async () => {
    const user = userEvent.setup();
    const onSearch = vi.fn();
    const airports = [
      { airport_id: 1, iata_code: "BLR", city: "Bengaluru" },
      { airport_id: 2, iata_code: "DEL", city: "New Delhi" },
    ];

    render(<SearchForm airports={airports} onSearch={onSearch} />);

    await user.selectOptions(screen.getByLabelText(/Origin/i), "BLR");
    await user.selectOptions(screen.getByLabelText(/Destination/i), "BLR");
    await user.click(screen.getByRole("button", { name: /Search Flights/i }));

    expect(
      screen.getByText(/Origin and destination airports must be different/i)
    ).toBeInTheDocument();
    expect(onSearch).not.toHaveBeenCalled();
  });
});

describe("SeatMap", () => {
  it("renders available and booked seats and only allows clicking available seats", async () => {
    const user = userEvent.setup();
    const onToggle = vi.fn();
    const seats = [
      { flight_seat_id: 1, seat_number: "1A", cabin_class: "BUSINESS", status: "AVAILABLE", fare: 8000 },
      { flight_seat_id: 2, seat_number: "1B", cabin_class: "BUSINESS", status: "BOOKED", fare: 8000 },
    ];

    render(
      <MemoryRouter>
        <SeatMap seats={seats} selectedIds={[]} onToggleSeat={onToggle} />
      </MemoryRouter>
    );

    const availBtn = screen.getByRole("button", { name: /Seat 1A/i });
    const bookedBtn = screen.getByRole("button", { name: /Seat 1B/i });

    expect(availBtn).toBeEnabled();
    expect(bookedBtn).toBeDisabled();

    await user.click(availBtn);
    expect(onToggle).toHaveBeenCalledTimes(1);
  });
});
