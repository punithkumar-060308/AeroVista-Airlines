import { apiClient } from "./client";

export async function createBooking(payload) {
  const { data } = await apiClient.post("/bookings", payload);
  return data;
}

export async function listMyBookings() {
  const { data } = await apiClient.get("/bookings");
  return data;
}

export async function getBooking(bookingId) {
  const { data } = await apiClient.get(`/bookings/${bookingId}`);
  return data;
}

export async function cancelBooking(bookingId, reason) {
  const { data } = await apiClient.post(`/bookings/${bookingId}/cancel`, { reason });
  return data;
}

export async function checkPnrStatus(pnr) {
  const { data } = await apiClient.get(`/bookings/pnr/${encodeURIComponent(pnr.trim())}`);
  return data;
}

export async function downloadEticketPdf(bookingId, pnr) {
  const response = await apiClient.get(`/bookings/${bookingId}/eticket.pdf`, {
    responseType: "blob",
  });
  const blobUrl = window.URL.createObjectURL(new Blob([response.data], { type: "application/pdf" }));
  const link = document.createElement("a");
  link.href = blobUrl;
  link.setAttribute("download", `eticket-${pnr || bookingId}.pdf`);
  document.body.appendChild(link);
  link.click();
  link.remove();
  window.URL.revokeObjectURL(blobUrl);
}
