
import React, { useState, useEffect, useCallback } from "react";
import { Link, useNavigate } from "react-router-dom";
import api from "../api";

function MyBookings() {
  const navigate = useNavigate();

  const [bookings, setBookings] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [cancellingId, setCancellingId] = useState(null);

  const fetchBookings = useCallback(async () => {
    const token = localStorage.getItem("access");

    if (!token) {
      setError("Please login to view your bookings.");
      setLoading(false);
      return;
    }

    try {
      setError("");

      const response = await api.get("bookings/me/", {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      });

      const data = response.data;
      setBookings(
        Array.isArray(data)
          ? data
          : data.results || data.bookings || []
      );
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Failed to load bookings. Please try again."
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchBookings();
  }, [fetchBookings]);

  const handleLogout = () => {
    localStorage.removeItem("access");
    localStorage.removeItem("refresh");
    localStorage.removeItem("role");
    localStorage.removeItem("username");
    localStorage.removeItem("is_staff");
    navigate("/login");
  };

  const handleCancelBooking = async (bookingId) => {
    const confirmed = window.confirm(
      "Are you sure you want to cancel this booking?"
    );

    if (!confirmed) return;

    const token = localStorage.getItem("access");

    if (!token) {
      setMessage("Please login before cancelling a booking.");
      return;
    }

    try {
      setMessage("");
      setCancellingId(bookingId);

      await api.post(
        `bookings/${bookingId}/cancel/`,
        {},
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      setMessage("Booking cancelled successfully!");
      await fetchBookings();
    } catch (err) {
      setMessage(
        err.response?.data?.detail ||
        "Failed to cancel booking. Please try again."
      );
    } finally {
      setCancellingId(null);
    }
  };

  return (
    <div className="min-h-screen bg-gray-100 p-6">
      <div className="max-w-5xl mx-auto">

        <nav className="flex flex-wrap justify-between items-center gap-4 mb-8 bg-white p-4 rounded-lg shadow">
          <h2 className="text-xl font-bold text-blue-700">
            Event Booking
          </h2>

          <div className="flex flex-wrap gap-4 items-center">
            <Link to="/events" className="text-gray-700 hover:text-blue-600">
              Events
            </Link>
            <Link to="/my-bookings" className="text-blue-600 font-semibold">
              My Bookings
            </Link>
            <Link to="/admin" className="text-gray-700 hover:text-blue-600">
              Admin
            </Link>
            <button
              onClick={handleLogout}
              className="bg-red-600 text-white px-4 py-2 rounded hover:bg-red-700"
            >
              Logout
            </button>
          </div>
        </nav>

        <h1 className="text-3xl font-bold text-center mb-8">
          My Bookings
        </h1>

        {message && (
          <p className="text-center mb-4 text-blue-700 bg-blue-50 p-3 rounded">
            {message}
          </p>
        )}

        {loading && (
          <p className="text-center mt-10">
            Loading your bookings...
          </p>
        )}

        {!loading && error && (
          <p className="text-center mt-10 text-red-600">
            {error}
          </p>
        )}

        {!loading && !error && (
          bookings.length === 0 ? (
            <p className="text-center text-gray-600">
              You haven't booked any tickets yet.
            </p>
          ) : (
            <div className="space-y-4">
              {bookings.map((booking) => (
                <div
                  key={booking.id}
                  className="bg-white p-6 rounded-lg shadow"
                >
                  <h2 className="text-xl font-semibold mb-3">
                    {booking.event_name ||
                      booking.event?.name ||
                      "Event"}
                  </h2>

                  <p>Tickets: {booking.ticket_count}</p>
                  <p>Total Price: ₹{booking.total_price}</p>

                  <p>
                    Booking Date:{" "}
                    {booking.booked_at
                      ? new Date(booking.booked_at).toLocaleString()
                      : "N/A"}
                  </p>

                  <p>
                    Status:{" "}
                    <span
                      className={`font-semibold ${
                        booking.status === "CANCELLED"
                          ? "text-red-600"
                          : "text-green-600"
                      }`}
                    >
                      {booking.status}
                    </span>
                  </p>

                  {booking.status === "CONFIRMED" && (
                    <button
                      onClick={() => handleCancelBooking(booking.id)}
                      disabled={cancellingId === booking.id}
                      className="mt-4 bg-red-600 text-white px-4 py-2 rounded hover:bg-red-700 disabled:opacity-50"
                    >
                      {cancellingId === booking.id
                        ? "Cancelling..."
                        : "Cancel Booking"}
                    </button>
                  )}
                </div>
              ))}
            </div>
          )
        )}
      </div>
    </div>
  );
}

export default MyBookings;
