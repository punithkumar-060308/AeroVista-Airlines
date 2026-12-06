-- Airline Reservation System - Triggers
-- Used only for clearly defined database-side invariants (not hiding application workflows).
USE airline_reservation;

DELIMITER //

-- Prevent issuing a ticket on a flight_seat that does not belong to the ticket's flight
DROP TRIGGER IF EXISTS trg_tickets_validate_flight_seat //
CREATE TRIGGER trg_tickets_validate_flight_seat
BEFORE INSERT ON tickets
FOR EACH ROW
BEGIN
    DECLARE v_seat_flight_id INT;
    SELECT flight_id INTO v_seat_flight_id
    FROM flight_seats
    WHERE flight_seat_id = NEW.flight_seat_id;

    IF v_seat_flight_id IS NULL OR v_seat_flight_id <> NEW.flight_id THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Ticket flight_id must match the flight_seat flight_id.';
    END IF;
END //

-- Prevent booking cancellation if booking is already cancelled
DROP TRIGGER IF EXISTS trg_cancellations_prevent_duplicate //
CREATE TRIGGER trg_cancellations_prevent_duplicate
BEFORE INSERT ON cancellations
FOR EACH ROW
BEGIN
    DECLARE v_status VARCHAR(25);
    SELECT status INTO v_status
    FROM bookings
    WHERE booking_id = NEW.booking_id;

    IF v_status = 'CANCELLED' THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Cannot create cancellation record for an already cancelled booking.';
    END IF;
END //

DELIMITER ;
