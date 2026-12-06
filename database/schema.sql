-- Airline Reservation System - MySQL 8.x Schema
-- Baseline 11-entity relational schema with constraints, indexes, and InnoDB engine.

CREATE DATABASE IF NOT EXISTS airline_reservation
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE airline_reservation;

-- 1. Airlines
CREATE TABLE IF NOT EXISTS airlines (
    airline_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    code VARCHAR(10) NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_airlines_code UNIQUE (code)
) ENGINE=InnoDB;

-- 2. Airports
CREATE TABLE IF NOT EXISTS airports (
    airport_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    iata_code CHAR(3) NOT NULL,
    city VARCHAR(100) NOT NULL,
    country VARCHAR(100) NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_airports_iata UNIQUE (iata_code),
    INDEX idx_airports_city (city)
) ENGINE=InnoDB;

-- 3. Aircraft
CREATE TABLE IF NOT EXISTS aircraft (
    aircraft_id INT AUTO_INCREMENT PRIMARY KEY,
    airline_id INT NOT NULL,
    model VARCHAR(100) NOT NULL,
    registration_no VARCHAR(30) NOT NULL,
    total_seats INT NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_aircraft_registration UNIQUE (registration_no),
    CONSTRAINT fk_aircraft_airline FOREIGN KEY (airline_id)
        REFERENCES airlines (airline_id) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT chk_aircraft_total_seats CHECK (total_seats > 0),
    INDEX idx_aircraft_airline (airline_id)
) ENGINE=InnoDB;

-- 4. Flights
CREATE TABLE IF NOT EXISTS flights (
    flight_id INT AUTO_INCREMENT PRIMARY KEY,
    flight_number VARCHAR(20) NOT NULL,
    airline_id INT NOT NULL,
    aircraft_id INT NOT NULL,
    origin_airport_id INT NOT NULL,
    destination_airport_id INT NOT NULL,
    departure_time DATETIME NOT NULL,
    arrival_time DATETIME NOT NULL,
    base_fare DECIMAL(10, 2) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'SCHEDULED',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_flights_airline FOREIGN KEY (airline_id)
        REFERENCES airlines (airline_id) ON DELETE RESTRICT,
    CONSTRAINT fk_flights_aircraft FOREIGN KEY (aircraft_id)
        REFERENCES aircraft (aircraft_id) ON DELETE RESTRICT,
    CONSTRAINT fk_flights_origin FOREIGN KEY (origin_airport_id)
        REFERENCES airports (airport_id) ON DELETE RESTRICT,
    CONSTRAINT fk_flights_destination FOREIGN KEY (destination_airport_id)
        REFERENCES airports (airport_id) ON DELETE RESTRICT,
    CONSTRAINT chk_flights_airports CHECK (origin_airport_id <> destination_airport_id),
    CONSTRAINT chk_flights_times CHECK (arrival_time > departure_time),
    CONSTRAINT chk_flights_base_fare CHECK (base_fare > 0),
    CONSTRAINT chk_flights_status CHECK (status IN ('SCHEDULED', 'BOARDING', 'DEPARTED', 'ARRIVED', 'CANCELLED', 'DELAYED')),
    INDEX idx_flights_search (origin_airport_id, destination_airport_id, departure_time),
    INDEX idx_flights_airline (airline_id),
    INDEX idx_flights_number (flight_number)
) ENGINE=InnoDB;

-- 5. Passengers (Users & Admins)
CREATE TABLE IF NOT EXISTS passengers (
    passenger_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    email VARCHAR(255) NOT NULL,
    phone VARCHAR(30) NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'PASSENGER',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_passengers_email UNIQUE (email),
    CONSTRAINT chk_passengers_role CHECK (role IN ('PASSENGER', 'ADMIN'))
) ENGINE=InnoDB;

-- 6. Physical Seats on Aircraft
CREATE TABLE IF NOT EXISTS seats (
    seat_id INT AUTO_INCREMENT PRIMARY KEY,
    aircraft_id INT NOT NULL,
    seat_number VARCHAR(10) NOT NULL,
    cabin_class VARCHAR(20) NOT NULL DEFAULT 'ECONOMY',
    CONSTRAINT uq_seats_aircraft_number UNIQUE (aircraft_id, seat_number),
    CONSTRAINT fk_seats_aircraft FOREIGN KEY (aircraft_id)
        REFERENCES aircraft (aircraft_id) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT chk_seats_cabin_class CHECK (cabin_class IN ('ECONOMY', 'BUSINESS', 'FIRST')),
    INDEX idx_seats_aircraft (aircraft_id)
) ENGINE=InnoDB;

-- 7. Flight Seat Inventory
CREATE TABLE IF NOT EXISTS flight_seats (
    flight_seat_id INT AUTO_INCREMENT PRIMARY KEY,
    flight_id INT NOT NULL,
    seat_id INT NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'AVAILABLE',
    fare DECIMAL(10, 2) NOT NULL,
    CONSTRAINT uq_flight_seats_flight_seat UNIQUE (flight_id, seat_id),
    CONSTRAINT fk_flight_seats_flight FOREIGN KEY (flight_id)
        REFERENCES flights (flight_id) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_flight_seats_seat FOREIGN KEY (seat_id)
        REFERENCES seats (seat_id) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT chk_flight_seats_status CHECK (status IN ('AVAILABLE', 'BOOKED')),
    CONSTRAINT chk_flight_seats_fare CHECK (fare > 0),
    INDEX idx_flight_seats_flight_status (flight_id, status)
) ENGINE=InnoDB;

-- 8. Bookings
CREATE TABLE IF NOT EXISTS bookings (
    booking_id INT AUTO_INCREMENT PRIMARY KEY,
    passenger_id INT NOT NULL,
    booking_reference VARCHAR(20) NOT NULL,
    booking_date DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    total_amount DECIMAL(10, 2) NOT NULL,
    status VARCHAR(25) NOT NULL DEFAULT 'CONFIRMED',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_bookings_reference UNIQUE (booking_reference),
    CONSTRAINT fk_bookings_passenger FOREIGN KEY (passenger_id)
        REFERENCES passengers (passenger_id) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT chk_bookings_total_amount CHECK (total_amount >= 0),
    CONSTRAINT chk_bookings_status CHECK (status IN ('PENDING_PAYMENT', 'CONFIRMED', 'CANCELLED')),
    INDEX idx_bookings_passenger (passenger_id),
    INDEX idx_bookings_date (booking_date)
) ENGINE=InnoDB;

-- 9. Tickets
CREATE TABLE IF NOT EXISTS tickets (
    ticket_id INT AUTO_INCREMENT PRIMARY KEY,
    booking_id INT NOT NULL,
    flight_id INT NOT NULL,
    flight_seat_id INT NOT NULL,
    passenger_name VARCHAR(120) NOT NULL,
    ticket_number VARCHAR(30) NOT NULL,
    fare DECIMAL(10, 2) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'ACTIVE',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_tickets_number UNIQUE (ticket_number),
    CONSTRAINT fk_tickets_booking FOREIGN KEY (booking_id)
        REFERENCES bookings (booking_id) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_tickets_flight FOREIGN KEY (flight_id)
        REFERENCES flights (flight_id) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_tickets_flight_seat FOREIGN KEY (flight_seat_id)
        REFERENCES flight_seats (flight_seat_id) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT chk_tickets_fare CHECK (fare > 0),
    CONSTRAINT chk_tickets_status CHECK (status IN ('ACTIVE', 'CANCELLED')),
    INDEX idx_tickets_booking (booking_id),
    INDEX idx_tickets_flight (flight_id)
) ENGINE=InnoDB;

-- 10. Payments (Simulated Payment Flow)
CREATE TABLE IF NOT EXISTS payments (
    payment_id INT AUTO_INCREMENT PRIMARY KEY,
    booking_id INT NOT NULL,
    amount DECIMAL(10, 2) NOT NULL,
    payment_method VARCHAR(30) NOT NULL,
    payment_status VARCHAR(20) NOT NULL DEFAULT 'SUCCESS',
    transaction_reference VARCHAR(50) NOT NULL,
    is_simulated TINYINT(1) NOT NULL DEFAULT 1,
    paid_at DATETIME NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_payments_tx_ref UNIQUE (transaction_reference),
    CONSTRAINT fk_payments_booking FOREIGN KEY (booking_id)
        REFERENCES bookings (booking_id) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT chk_payments_amount CHECK (amount >= 0),
    CONSTRAINT chk_payments_status CHECK (payment_status IN ('PENDING', 'SUCCESS', 'FAILED', 'REFUNDED')),
    INDEX idx_payments_booking (booking_id)
) ENGINE=InnoDB;

-- 11. Cancellations
CREATE TABLE IF NOT EXISTS cancellations (
    cancellation_id INT AUTO_INCREMENT PRIMARY KEY,
    booking_id INT NOT NULL,
    cancellation_date DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    reason VARCHAR(500) NOT NULL,
    refund_amount DECIMAL(10, 2) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'PROCESSED',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_cancellations_booking UNIQUE (booking_id),
    CONSTRAINT fk_cancellations_booking FOREIGN KEY (booking_id)
        REFERENCES bookings (booking_id) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT chk_cancellations_refund CHECK (refund_amount >= 0),
    CONSTRAINT chk_cancellations_status CHECK (status IN ('PROCESSED', 'REJECTED'))
) ENGINE=InnoDB;
