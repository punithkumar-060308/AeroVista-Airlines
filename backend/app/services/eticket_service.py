from fpdf import FPDF

from app.schemas.booking import BookingResponse


def build_eticket_pdf(booking: BookingResponse) -> bytes:
    """Generate an IRCTC-style Electronic Reservation Slip (E-Ticket) PDF."""
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    # Header Banner
    pdf.set_fill_color(11, 17, 32)
    pdf.rect(10, 10, 190, 24, "F")
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 16)
    pdf.set_xy(15, 14)
    pdf.cell(120, 8, "AeroVista Airlines - Electronic Reservation Slip")
    pdf.set_font("Helvetica", "", 10)
    pdf.set_xy(15, 23)
    pdf.cell(120, 6, "E-Ticket / Boarding Confirmation (Simulated Payment)")

    pdf.set_xy(145, 15)
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(50, 7, f"PNR: {booking.booking_reference}", align="R")
    pdf.set_xy(145, 22)
    pdf.set_font("Helvetica", "", 9)
    pdf.cell(50, 6, f"Status: {booking.status}", align="R")

    pdf.set_text_color(15, 23, 42)
    pdf.set_y(42)

    # Journey Details Box
    pdf.set_fill_color(238, 242, 255)
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(190, 8, "  Journey & Flight Details", fill=True, ln=1)

    pdf.set_font("Helvetica", "", 10)
    dep_str = (
        booking.departure_time.strftime("%d %b %Y, %I:%M %p")
        if booking.departure_time
        else "-"
    )
    arr_str = (
        booking.arrival_time.strftime("%d %b %Y, %I:%M %p")
        if booking.arrival_time
        else "-"
    )
    booked_str = booking.booking_date.strftime("%d %b %Y, %I:%M %p")

    pdf.ln(2)
    pdf.cell(95, 7, f"Flight Number: {booking.flight_number or '-'}")
    pdf.cell(95, 7, f"Route: {booking.origin_iata or '-'} -> {booking.destination_iata or '-'}", ln=1)
    pdf.cell(95, 7, f"Departure: {dep_str}")
    pdf.cell(95, 7, f"Arrival: {arr_str}", ln=1)
    pdf.cell(95, 7, f"Booked On: {booked_str}")
    pdf.cell(95, 7, f"Total Paid: INR {booking.total_amount}", ln=1)

    if booking.payments:
        pay = booking.payments[0]
        pdf.cell(
            190,
            7,
            f"Payment Ref: {pay.transaction_reference} ({pay.payment_method} - {pay.payment_status})",
            ln=1,
        )

    pdf.ln(4)

    # Passenger & Seat Table
    pdf.set_fill_color(238, 242, 255)
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(190, 8, "  Passenger & Seat Details", fill=True, ln=1)
    pdf.ln(2)

    pdf.set_fill_color(241, 245, 249)
    pdf.set_font("Helvetica", "B", 9)
    pdf.cell(42, 8, "Ticket #", border=1, fill=True)
    pdf.cell(56, 8, "Passenger Name", border=1, fill=True)
    pdf.cell(22, 8, "Seat", border=1, fill=True, align="C")
    pdf.cell(28, 8, "Class", border=1, fill=True, align="C")
    pdf.cell(22, 8, "Fare (INR)", border=1, fill=True, align="R")
    pdf.cell(20, 8, "Status", border=1, fill=True, align="C", ln=1)

    pdf.set_font("Helvetica", "", 9)
    for t in booking.tickets:
        pdf.cell(42, 8, t.ticket_number, border=1)
        pdf.cell(56, 8, t.passenger_name[:28], border=1)
        pdf.cell(22, 8, t.seat_number, border=1, align="C")
        pdf.cell(28, 8, t.cabin_class, border=1, align="C")
        pdf.cell(22, 8, f"{t.fare}", border=1, align="R")
        pdf.cell(20, 8, t.status, border=1, align="C", ln=1)

    if booking.cancellation:
        pdf.ln(5)
        pdf.set_fill_color(254, 226, 226)
        pdf.set_font("Helvetica", "B", 10)
        pdf.cell(190, 8, "  Cancellation & Refund Details", fill=True, ln=1)
        pdf.set_font("Helvetica", "", 9)
        pdf.cell(
            190,
            7,
            f"Reason: {booking.cancellation.reason} | Refund: INR {booking.cancellation.refund_amount} ({booking.cancellation.status})",
            ln=1,
        )

    pdf.ln(8)
    pdf.set_font("Helvetica", "I", 8)
    pdf.set_text_color(100, 116, 139)
    pdf.multi_cell(
        190,
        5,
        "Important: Please arrive at the airport at least 2 hours prior to departure with a valid government-issued photo ID. "
        "You can check live PNR status anytime at /pnr-status using your PNR reference above.",
    )

    return bytes(pdf.output())
