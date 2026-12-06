-- Airline Reservation System - Stored Procedures
USE airline_reservation;

DELIMITER //

-- Search available flights by origin IATA, destination IATA, and travel date
DROP PROCEDURE IF EXISTS sp_search_available_flights //
CREATE PROCEDURE sp_search_available_flights(
    IN p_origin_iata CHAR(3),
    IN p_destination_iata CHAR(3),
    IN p_travel_date DATE,
    IN p_passenger_count INT
)
BEGIN
    SELECT
        f.flight_id,
        f.flight_number,
        al.name AS airline_name,
        al.code AS airline_code,
        orig.iata_code AS origin_iata,
        orig.city AS origin_city,
        dest.iata_code AS destination_iata,
        dest.city AS destination_city,
        f.departure_time,
        f.arrival_time,
        f.base_fare,
        f.status,
        COUNT(fs.flight_seat_id) AS available_seats
    FROM flights f
    JOIN airlines al ON f.airline_id = al.airline_id
    JOIN airports orig ON f.origin_airport_id = orig.airport_id
    JOIN airports dest ON f.destination_airport_id = dest.airport_id
    JOIN flight_seats fs ON f.flight_id = fs.flight_id AND fs.status = 'AVAILABLE'
    WHERE orig.iata_code = UPPER(p_origin_iata)
      AND dest.iata_code = UPPER(p_destination_iata)
      AND DATE(f.departure_time) = p_travel_date
      AND f.status IN ('SCHEDULED', 'DELAYED')
      AND f.departure_time > NOW()
    GROUP BY
        f.flight_id, f.flight_number, al.name, al.code,
        orig.iata_code, orig.city, dest.iata_code, dest.city,
        f.departure_time, f.arrival_time, f.base_fare, f.status
    HAVING available_seats >= p_passenger_count
    ORDER BY f.departure_time ASC;
END //

-- Get full booking summary by booking reference
DROP PROCEDURE IF EXISTS sp_get_booking_summary //
CREATE PROCEDURE sp_get_booking_summary(
    IN p_booking_reference VARCHAR(20)
)
BEGIN
    SELECT *
    FROM vw_passenger_booking_summary
    WHERE booking_reference = p_booking_reference;

    SELECT
        t.ticket_id,
        t.ticket_number,
        t.passenger_name,
        t.fare,
        t.status,
        s.seat_number,
        s.cabin_class,
        f.flight_number,
        f.departure_time,
        f.arrival_time
    FROM tickets t
    JOIN bookings b ON t.booking_id = b.booking_id
    JOIN flight_seats fs ON t.flight_seat_id = fs.flight_seat_id
    JOIN seats s ON fs.seat_id = s.seat_id
    JOIN flights f ON t.flight_id = f.flight_id
    WHERE b.booking_reference = p_booking_reference;
END //

DELIMITER ;
