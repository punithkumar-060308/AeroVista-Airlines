import { apiClient } from "./client";

export async function listAdminAirlines() {
  const { data } = await apiClient.get("/admin/airlines");
  return data;
}

export async function listAdminAircraft() {
  const { data } = await apiClient.get("/admin/aircraft");
  return data;
}

export async function listAdminFlights() {
  const { data } = await apiClient.get("/admin/flights");
  return data;
}

export async function createAdminFlight(payload) {
  const { data } = await apiClient.post("/admin/flights", payload);
  return data;
}

export async function updateAdminFlightStatus(flightId, status) {
  const { data } = await apiClient.patch(`/admin/flights/${flightId}/status`, { status });
  return data;
}

export async function listAdminBookings() {
  const { data } = await apiClient.get("/admin/bookings");
  return data;
}

export async function generateAiFlights(count = 8) {
  const { data } = await apiClient.post(`/admin/flights/generate-ai?count=${count}`);
  return data;
}

export async function syncLiveFlights(limit = 6) {
  const { data } = await apiClient.post(`/admin/flights/sync-live?limit=${limit}`);
  return data;
}
