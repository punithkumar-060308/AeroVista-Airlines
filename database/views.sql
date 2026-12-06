-- Airline Reservation System - Database Views
USE airline_reservation;

-- 1. Flight Schedule with Airline and Airport Names
CREATE OR REPLACE VIEW vw_flight_schedule AS
SELECT
    f.flight_id,
    f.flight_number,
    al.name AS airline_name,
    al.code AS airline_code,
    ac.model AS aircraft_model,
    orig.iata_code AS origin_iata,
    orig.city AS origin_city,
    orig.name AS origin_airport,
    dest.iata_code AS destination_iata,
    dest.city AS destination_city,
    dest.name AS destination_airport,
    f.departure_time,
    f.arrival_time,
    f.base_fare,
    f.status
FROM flights f
JOIN airlines al ON f.airline_id = al.airline_id
JOIN aircraft ac ON f.aircraft_id = ac.aircraft_id
JOIN airports orig ON f.origin_airport_id = orig.airport_id
JOIN airports dest ON f.destination_airport_id = dest.airport_id;

-- 2. Available Seats per Flight
CREATE OR REPLACE VIEW vw_flight_seat_availability AS
SELECT
    f.flight_id,
    f.flight_number,
    COUNT(fs.flight_seat_id) AS total_seats,
    SUM(CASE WHEN fs.status = 'AVAILABLE' THEN 1 ELSE 0 END) AS available_seats,
    SUM(CASE WHEN fs.status = 'BOOKED' THEN 1 ELSE 0 END) AS booked_seats,
    MIN(CASE WHEN fs.status = 'AVAILABLE' THEN fs.fare ELSE NULL END) AS lowest_available_fare
FROM flights f
LEFT JOIN flight_seats fs ON f.flight_id = fs.flight_id
GROUP BY f.flight_id, f.flight_number;

-- 3. Passenger Booking & Payment Summary
CREATE OR REPLACE VIEW vw_passenger_booking_summary AS
SELECT
    b.booking_id,
    b.booking_reference,
    b.booking_date,
    b.total_amount,
    b.status AS booking_status,
    p.passenger_id,
    p.name AS passenger_name,
    p.email AS passenger_email,
    COUNT(t.ticket_id) AS ticket_count,
    MAX(pay.payment_status) AS payment_status,
    MAX(pay.transaction_reference) AS transaction_reference,
    c.refund_amount,
    c.cancellation_date
FROM bookings b
JOIN passengers p ON b.passenger_id = p.passenger_id
LEFT JOIN tickets t ON b.booking_id = t.booking_id
LEFT JOIN payments pay ON b.booking_id = pay.booking_id
LEFT JOIN cancellations c ON b.booking_id = c.booking_id
GROUP BY
    b.booking_id,
    b.booking_reference,
    b.booking_date,
    b.total_amount,
    b.status,
    p.passenger_id,
    p.name,
    p.email,
    c.refund_amount,
    c.cancellation_date;
