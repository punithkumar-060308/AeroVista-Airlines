import { Route, Routes } from "react-router-dom";
import { ProtectedRoute } from "../components/ProtectedRoute";
import { AdminDashboardPage } from "../pages/AdminDashboardPage";
import { BookingConfirmationPage } from "../pages/BookingConfirmationPage";
import { BookingDetailsPage } from "../pages/BookingDetailsPage";
import { FlightDetailsPage } from "../pages/FlightDetailsPage";
import { FlightSearchPage } from "../pages/FlightSearchPage";
import { HomePage } from "../pages/HomePage";
import { LoginPage } from "../pages/LoginPage";
import { MyBookingsPage } from "../pages/MyBookingsPage";
import { NotFoundPage } from "../pages/NotFoundPage";
import { PnrStatusPage } from "../pages/PnrStatusPage";
import { RegisterPage } from "../pages/RegisterPage";
import { SeatSelectionPage } from "../pages/SeatSelectionPage";

export function AppRouter() {
  return (
    <Routes>
      <Route path="/" element={<HomePage />} />
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />
      <Route path="/flights" element={<FlightSearchPage />} />
      <Route path="/pnr-status" element={<PnrStatusPage />} />
      <Route path="/flights/:flightId" element={<FlightDetailsPage />} />
      <Route
        path="/flights/:flightId/seats"
        element={
          <ProtectedRoute>
            <SeatSelectionPage />
          </ProtectedRoute>
        }
      />
      <Route
        path="/booking/:bookingId/confirmation"
        element={
          <ProtectedRoute>
            <BookingConfirmationPage />
          </ProtectedRoute>
        }
      />
      <Route
        path="/my-bookings"
        element={
          <ProtectedRoute>
            <MyBookingsPage />
          </ProtectedRoute>
        }
      />
      <Route
        path="/my-bookings/:bookingId"
        element={
          <ProtectedRoute>
            <BookingDetailsPage />
          </ProtectedRoute>
        }
      />
      <Route
        path="/admin"
        element={
          <ProtectedRoute requiredRole="ADMIN">
            <AdminDashboardPage />
          </ProtectedRoute>
        }
      />
      <Route path="*" element={<NotFoundPage />} />
    </Routes>
  );
}
