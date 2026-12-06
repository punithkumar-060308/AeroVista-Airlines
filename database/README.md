# Database Scripts

This directory contains the MySQL 8.x reference and DBMS demonstration scripts for the Airline Reservation System.

## Files

- `schema.sql`: Creates `airline_reservation` database and all 11 InnoDB tables with primary keys, foreign keys (`ON DELETE RESTRICT`), `UNIQUE` constraints, `CHECK` constraints, `DECIMAL(10,2)` monetary columns, and search/join indexes.
- `views.sql`: Defines `vw_flight_schedule`, `vw_flight_seat_availability`, and `vw_passenger_booking_summary`.
- `procedures.sql`: Defines `sp_search_available_flights` and `sp_get_booking_summary`.
- `triggers.sql`: Defines `trg_tickets_validate_flight_seat` and `trg_cancellations_prevent_duplicate`.
- `seed.sql`: Inserts development airlines, airports, aircraft, physical seats, future flights, and flight seat inventory.

## Execution Order

```bash
mysql -u root -p < database/schema.sql
mysql -u root -p < database/views.sql
mysql -u root -p < database/procedures.sql
mysql -u root -p < database/triggers.sql
mysql -u root -p < database/seed.sql
```

Note: Demo user/admin accounts are seeded via the backend seed script (`backend/app/db/seed.py`) so passwords are hashed with bcrypt/Argon2 at runtime.
