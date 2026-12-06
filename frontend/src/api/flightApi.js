import { apiClient } from "./client";

export async function listAirports(query = "") {
  const params = query ? { q: query } : {};
  const { data } = await apiClient.get("/airports", { params });
  return data;
}

export async function searchFlights(params) {
  const cleanParams = Object.fromEntries(
    Object.entries(params).filter(([, v]) => v !== "" && v !== null && v !== undefined)
  );
  const { data } = await apiClient.get("/flights", { params: cleanParams });
  return data;
}

export async function getFlight(flightId) {
  const { data } = await apiClient.get(`/flights/${flightId}`);
  return data;
}

export async function getFlightSeats(flightId) {
  const { data } = await apiClient.get(`/flights/${flightId}/seats`);
  return data;
}

export async function getLiveRadar({ limit = 8, origin = "", destination = "" } = {}) {
  const params = { limit };
  if (origin) params.origin = origin;
  if (destination) params.destination = destination;
  const { data } = await apiClient.get("/flights/live-radar", { params });
  return data;
}
