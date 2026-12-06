-- Airline Reservation System - Development Seed Data
-- Safe to run on a fresh development database. Never run against production.
USE airline_reservation;

INSERT IGNORE INTO airlines (airline_id, name, code) VALUES
(1, 'AeroVista Airways', 'AV'),
(2, 'SkyLine Express', 'SL'),
(3, 'Horizon Jet', 'HJ');

INSERT IGNORE INTO airports (airport_id, name, iata_code, city, country) VALUES
(1, 'Kempegowda International Airport', 'BLR', 'Bengaluru', 'India'),
(2, 'Indira Gandhi International Airport', 'DEL', 'New Delhi', 'India'),
(3, 'Chhatrapati Shivaji Maharaj International Airport', 'BOM', 'Mumbai', 'India'),
(4, 'Rajiv Gandhi International Airport', 'HYD', 'Hyderabad', 'India'),
(5, 'Chennai International Airport', 'MAA', 'Chennai', 'India');

INSERT IGNORE INTO aircraft (aircraft_id, airline_id, model, registration_no, total_seats) VALUES
(1, 1, 'Airbus A320neo', 'VT-AVA', 72),
(2, 2, 'Boeing 737 MAX 8', 'VT-SLB', 72),
(3, 3, 'Airbus A321neo', 'VT-HJC', 72);

-- Sample physical seats (12 rows x 6 seats = 72 seats per aircraft; Rows 1-2 = BUSINESS, Rows 3-12 = ECONOMY)
INSERT IGNORE INTO seats (aircraft_id, seat_number, cabin_class)
SELECT a.aircraft_id, CONCAT(r.row_num, c.col_letter), IF(r.row_num <= 2, 'BUSINESS', 'ECONOMY')
FROM aircraft a
CROSS JOIN (
    SELECT 1 AS row_num UNION SELECT 2 UNION SELECT 3 UNION SELECT 4
    UNION SELECT 5 UNION SELECT 6 UNION SELECT 7 UNION SELECT 8
    UNION SELECT 9 UNION SELECT 10 UNION SELECT 11 UNION SELECT 12
) r
CROSS JOIN (SELECT 'A' AS col_letter UNION SELECT 'B' UNION SELECT 'C' UNION SELECT 'D' UNION SELECT 'E' UNION SELECT 'F') c;

-- Upcoming sample flights (relative to current timestamp so they are always in the future)
INSERT IGNORE INTO flights (flight_id, flight_number, airline_id, aircraft_id, origin_airport_id, destination_airport_id, departure_time, arrival_time, base_fare, status) VALUES
(1, 'AV-101', 1, 1, 1, 2, DATE_ADD(NOW(), INTERVAL 2 DAY), DATE_ADD(DATE_ADD(NOW(), INTERVAL 2 DAY), INTERVAL 165 MINUTE), 5200.00, 'SCHEDULED'),
(2, 'SL-204', 2, 2, 1, 3, DATE_ADD(NOW(), INTERVAL 2 DAY), DATE_ADD(DATE_ADD(NOW(), INTERVAL 2 DAY), INTERVAL 105 MINUTE), 4100.00, 'SCHEDULED'),
(3, 'HJ-305', 3, 3, 2, 3, DATE_ADD(NOW(), INTERVAL 3 DAY), DATE_ADD(DATE_ADD(NOW(), INTERVAL 3 DAY), INTERVAL 130 MINUTE), 4800.00, 'SCHEDULED'),
(4, 'AV-108', 1, 1, 1, 2, DATE_ADD(NOW(), INTERVAL 4 DAY), DATE_ADD(DATE_ADD(NOW(), INTERVAL 4 DAY), INTERVAL 165 MINUTE), 5500.00, 'SCHEDULED');

-- Populate flight_seats for all flights (Business = 1.6x base_fare, Economy = 1.0x base_fare)
INSERT IGNORE INTO flight_seats (flight_id, seat_id, status, fare)
SELECT
    f.flight_id,
    s.seat_id,
    'AVAILABLE',
    IF(s.cabin_class = 'BUSINESS', ROUND(f.base_fare * 1.60, 2), f.base_fare)
FROM flights f
JOIN seats s ON f.aircraft_id = s.aircraft_id;
