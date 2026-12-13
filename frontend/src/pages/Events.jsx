
import React, { useState, useEffect } from "react";
import { Link, useNavigate } from "react-router-dom";
import api from "../api";

function Events() {
  const navigate = useNavigate();

  const [events, setEvents] = useState([]);
  const [search, setSearch] = useState("");
  const [category, setCategory] = useState("All");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [bookingMessage, setBookingMessage] = useState("");
  const [bookingEventId, setBookingEventId] = useState(null);

  const fetchEvents = async () => {
    try {
      setError("");
      const response = await api.get("events/");
      const data = Array.isArray(response.data)
        ? response.data
        : response.data.results || response.data.events || [];

      setEvents(data);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Failed to load events. Please try again."
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchEvents();
  }, []);

  const categories = [
    "All",
    ...new Set(events.map((event) => event.category).filter(Boolean)),
  ];

  const filteredEvents = events.filter((event) => {
    const eventName = event.name || "";
    const venue = event.venue || "";

    const matchesSearch =
      eventName.toLowerCase().includes(search.toLowerCase()) ||
      venue.toLowerCase().includes(search.toLowerCase());

    const matchesCategory =
      category === "All" || event.category === category;

    return matchesSearch && matchesCategory;
  });

  const handleLogout = () => {
    localStorage.removeItem("access");
    localStorage.removeItem("refresh");
    localStorage.removeItem("role");
    localStorage.removeItem("username");
    localStorage.removeItem("is_staff");
    navigate("/login");
  };

  const handleBookTickets = async (event) => {
    setBookingMessage("");

    const token = localStorage.getItem("access");

    if (!token) {
      setBookingMessage("Please login before booking tickets.");
      return;
    }

    const input = window.prompt(
      `How many tickets do you want for ${event.name}?`
    );

    if (input === null) return;

    const ticketCount = Number(input);

    if (!Number.isInteger(ticketCount) || ticketCount <= 0) {
      setBookingMessage("Please enter a valid positive whole number.");
      return;
    }

    if (ticketCount > Number(event.available_seats)) {
      setBookingMessage("Not enough seats are available.");
      return;
    }

    try {
      setBookingEventId(event.id);

      await api.post(
        "bookings/",
        {
          event: event.id,
          ticket_count: ticketCount,
        },
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      setBookingMessage("Tickets booked successfully!");
      await fetchEvents();
    } catch (err) {
      const errorData = err.response?.data;
      setBookingMessage(
        errorData?.detail ||
        errorData?.error ||
        (errorData ? JSON.stringify(errorData) : "Booking failed.")
      );
    } finally {
      setBookingEventId(null);
    }
  };

  return (
    <div className="min-h-screen bg-gray-100 px-6 py-10">
      <div className="max-w-7xl mx-auto">

        <nav className="flex flex-wrap justify-between items-center gap-4 mb-10 bg-white p-4 rounded-lg shadow">
          <h2 className="text-xl font-bold text-blue-700">
            Event Booking
          </h2>

          <div className="flex flex-wrap gap-4 items-center">
            <Link to="/events" className="text-blue-600 font-semibold">
              Events
            </Link>
            <Link to="/my-bookings" className="text-gray-700 hover:text-blue-600">
              My Bookings
            </Link>
            <Link to="/login" className="text-gray-700 hover:text-blue-600">
                          Login
            </Link>
            <button
              onClick={handleLogout}
              className="bg-red-600 text-white px-4 py-2 rounded hover:bg-red-700"
            >
              Logout
            </button>
          </div>
        </nav>

        <h1 className="text-3xl md:text-4xl font-bold text-gray-800 mb-2">
          Upcoming Events
        </h1>

        <p className="text-gray-500 mb-8">
          Discover exciting events and book your tickets.
        </p>

        <div className="flex flex-col md:flex-row gap-4 mb-8">
          <input
            type="text"
            placeholder="Search by event name or venue..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="flex-1 px-4 py-3 border border-gray-300 rounded-lg bg-white"
          />

          <select
            value={category}
            onChange={(e) => setCategory(e.target.value)}
            className="px-4 py-3 border border-gray-300 rounded-lg bg-white"
          >
            {categories.map((item) => (
              <option key={item} value={item}>
                {item}
              </option>
            ))}
          </select>
        </div>

        {bookingMessage && (
          <p className="mb-6 text-center bg-blue-50 text-blue-700 p-3 rounded-lg">
            {bookingMessage}
          </p>
        )}

        {loading && (
          <p className="text-center text-blue-600 py-10">
            Loading events...
          </p>
        )}

        {!loading && error && (
          <p className="text-center text-red-600 bg-red-50 p-4 rounded-lg">
            {error}
          </p>
        )}

        {!loading && !error && (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {filteredEvents.length > 0 ? (
              filteredEvents.map((event) => {
                const eventDate = event.date_time
                  ? new Date(event.date_time)
                  : null;

                return (
                  <div
                    key={event.id}
                    className="bg-white rounded-xl shadow-md p-6 hover:shadow-lg transition"
                  >
                    <span className="inline-block bg-blue-100 text-blue-700 text-sm font-medium px-3 py-1 rounded-full mb-4">
                      {event.category || "General"}
                    </span>

                    <h2 className="text-xl font-bold text-gray-800 mb-4">
                      {event.name}
                    </h2>

                    <div className="space-y-3 text-gray-600">
                      <p>
                        <strong>Venue:</strong> {event.venue}
                      </p>

                      <p>
                        <strong>Date:</strong>{" "}
                        {eventDate
                          ? eventDate.toLocaleDateString()
                          : "N/A"}
                      </p>

                      <p>
                        <strong>Time:</strong>{" "}
                        {eventDate
                          ? eventDate.toLocaleTimeString([], {
                              hour: "2-digit",
                              minute: "2-digit",
                            })
                          : "N/A"}
                      </p>

                      <p>
                        <strong>Ticket Price:</strong> ₹{event.ticket_price}
                      </p>

                      <p>
                        <strong>Available Seats:</strong>{" "}
                        {event.available_seats}
                      </p>
                    </div>

                    <button
                      type="button"
                      onClick={() => handleBookTickets(event)}
                      disabled={
                        bookingEventId === event.id ||
                        Number(event.available_seats) <= 0
                      }
                      className="w-full mt-6 bg-blue-600 text-white py-3 rounded-lg font-semibold hover:bg-blue-700 disabled:opacity-50"
                    >
                      {bookingEventId === event.id
                        ? "Booking..."
                        : Number(event.available_seats) <= 0
                        ? "Sold Out"
                        : "Book Tickets"}
                    </button>
                  </div>
                );
              })
            ) : (
              <div className="col-span-full text-center py-12">
                <h2 className="text-xl font-semibold text-gray-700">
                  No events found
                </h2>
                <p className="text-gray-500 mt-2">
                  Try changing your search or category filter.
                </p>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

export default Events;
