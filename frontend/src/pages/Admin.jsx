import React, { useState, useEffect, useCallback } from "react";
import { Link, useNavigate } from "react-router-dom";
import api from "../api";

const initialFormData = {
  eventCode: "",
  name: "",
  venue: "",
  category: "",
  date: "",
  time: "",
  price: "",
  availableSeats: "",
};

const categories = ["conference", "concert", "sports", "theatre"];

function Admin() {
  const navigate = useNavigate();

  const [events, setEvents] = useState([]);
  const [formData, setFormData] = useState(initialFormData);
  const [editingId, setEditingId] = useState(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [busyId, setBusyId] = useState(null);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const getToken = () => localStorage.getItem("access");

  const getErrorMessage = (err) => {
    if (err.response?.status === 401) {
      return "Session expired. Please login again.";
    }

    if (err.response?.status === 403) {
      return "Access denied. Admin permissions are required.";
    }

    const data = err.response?.data;

    if (data && typeof data === "object") {
      return Object.entries(data)
        .map(
          ([field, messages]) =>
            `${field}: ${
              Array.isArray(messages) ? messages.join(", ") : messages
            }`,
        )
        .join(" | ");
    }

    return "Something went wrong. Please try again.";
  };

  const logout = () => {
    localStorage.removeItem("access");
    localStorage.removeItem("refresh");
    localStorage.removeItem("role");
    localStorage.removeItem("username");

    navigate("/login");
  };

  const fetchEvents = useCallback(async () => {
    try {
      setLoading(true);
      setError("");

      const response = await api.get("events/");

      const data = response.data;

      setEvents(Array.isArray(data) ? data : data.results || data.events || []);
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchEvents();
  }, [fetchEvents]);

  const handleChange = (e) => {
    setFormData((previous) => ({
      ...previous,
      [e.target.name]: e.target.value,
    }));
  };

  const prepareEventData = () => ({
    event_code: formData.eventCode,
    name: formData.name,
    venue: formData.venue,
    category: formData.category,
    date_time: `${formData.date}T${formData.time}:00`,
    ticket_price: Number(formData.price),
    available_seats: Number(formData.availableSeats),
  });

  const handleSubmit = async (e) => {
    e.preventDefault();

    setMessage("");
    setError("");

    const token = getToken();

    if (!token) {
      setError("Please login before creating or managing events.");
      return;
    }

    try {
      setSaving(true);

      const eventData = prepareEventData();

      const config = {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      };

      if (editingId !== null) {
        await api.patch(`events/${editingId}/`, eventData, config);

        setMessage("Event updated successfully!");
      } else {
        await api.post("events/", eventData, config);

        setMessage("Event created successfully!");
      }

      setEditingId(null);
      setFormData(initialFormData);

      await fetchEvents();
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setSaving(false);
    }
  };

  const handleEdit = (event) => {
    setMessage("");
    setError("");

    const dateTime = event.date_time || "";
    const [date = "", time = ""] = dateTime.split("T");

    setEditingId(event.id);

    setFormData({
      eventCode: event.event_code || "",
      name: event.name || "",
      venue: event.venue || "",
      category: event.category || "",
      date: date,
      time: time.slice(0, 5),
      price: event.ticket_price ?? "",
      availableSeats: event.available_seats ?? "",
    });

    window.scrollTo({
      top: 0,
      behavior: "smooth",
    });
  };

  const handleCancelEdit = () => {
    setEditingId(null);
    setFormData(initialFormData);
    setMessage("");
    setError("");
  };

  const handleDelete = async (eventId) => {
    if (!window.confirm("Are you sure you want to delete this event?")) {
      return;
    }

    const token = getToken();

    if (!token) {
      setError("Please login first.");
      return;
    }

    try {
      setBusyId(eventId);
      setMessage("");
      setError("");

      await api.delete(`events/${eventId}/`, {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      });

      setMessage("Event deleted successfully!");

      if (editingId === eventId) {
        handleCancelEdit();
      }

      await fetchEvents();
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setBusyId(null);
    }
  };

  const handleAddSeats = async (eventId) => {
    const input = window.prompt(
      "How many additional seats do you want to add?",
    );

    if (input === null) return;

    const seats = Number(input);

    if (!Number.isInteger(seats) || seats <= 0) {
      setError("Enter a valid positive whole number.");
      return;
    }

    const token = getToken();

    if (!token) {
      setError("Please login first.");
      return;
    }

    try {
      setBusyId(eventId);
      setMessage("");
      setError("");

      await api.post(
        `events/${eventId}/add-seats/`,
        { seats },
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        },
      );

      setMessage(`${seats} seats added successfully!`);

      await fetchEvents();
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setBusyId(null);
    }
  };

  return (
    <div className="min-h-screen bg-gray-100 p-6">
      <div className="max-w-7xl mx-auto">
        {/* Navigation */}
        <nav className="bg-white rounded-xl shadow p-4 mb-6 flex flex-wrap items-center justify-between gap-4">
          <h2 className="text-xl font-bold text-blue-700">Event Booking</h2>

          <div className="flex flex-wrap items-center gap-4">
            <Link to="/events" className="text-gray-700 hover:text-blue-600">
              Events
            </Link>

            <Link
              to="/my-bookings"
              className="text-gray-700 hover:text-blue-600"
            >
              My Bookings
            </Link>

            
            <Link to="/login" className="text-gray-700 hover:text-blue-600">
              Login
            </Link>

            <Link to="/register" className="text-gray-700 hover:text-blue-600">
              Register
            </Link>

            <button
              onClick={logout}
              className="bg-red-600 text-white px-4 py-2 rounded-lg hover:bg-red-700"
            >
              Logout
            </button>
          </div>
        </nav>

        <h1 className="text-3xl font-bold text-gray-800 mb-2">
          Admin Dashboard
        </h1>

        <p className="text-gray-600 mb-8">
          Manage your events and ticket availability.
        </p>

        {message && (
          <div className="bg-green-100 text-green-700 p-3 rounded-lg mb-4">
            {message}
          </div>
        )}

        {error && (
          <div className="bg-red-100 text-red-700 p-3 rounded-lg mb-4">
            {error}
          </div>
        )}

        {/* Create / Edit Event */}
        <div className="bg-white rounded-xl shadow p-6 mb-10">
          <h2 className="text-2xl font-semibold mb-6">
            {editingId !== null ? "Edit Event" : "Create Event"}
          </h2>

          <form onSubmit={handleSubmit}>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
              <input
                type="text"
                name="eventCode"
                placeholder="Event Code"
                value={formData.eventCode}
                onChange={handleChange}
                className="border rounded-lg p-3 w-full"
                required
              />

              <input
                type="text"
                name="name"
                placeholder="Event Name"
                value={formData.name}
                onChange={handleChange}
                className="border rounded-lg p-3 w-full"
                required
              />

              <input
                type="text"
                name="venue"
                placeholder="Venue"
                value={formData.venue}
                onChange={handleChange}
                className="border rounded-lg p-3 w-full"
                required
              />

              <select
                name="category"
                value={formData.category}
                onChange={handleChange}
                required
                className="w-full border rounded-lg px-3 py-3"
              >
                <option value="CONFERENCE">Conference</option>
                <option value="CONCERT">Concert</option>
                <option value="SPORTS">Sports</option>
                <option value="THEATRE">Theatre</option>
              </select>
              <div>
                <label className="block text-sm text-gray-600 mb-1">
                  Event Date
                </label>

                <input
                  type="date"
                  name="date"
                  value={formData.date}
                  onChange={handleChange}
                  className="border rounded-lg p-3 w-full"
                  required
                />
              </div>

              <div>
                <label className="block text-sm text-gray-600 mb-1">
                  Event Time
                </label>

                <input
                  type="time"
                  name="time"
                  value={formData.time}
                  onChange={handleChange}
                  className="border rounded-lg p-3 w-full"
                  required
                />
              </div>

              <input
                type="number"
                name="price"
                placeholder="Ticket Price"
                min="0"
                step="0.01"
                value={formData.price}
                onChange={handleChange}
                className="border rounded-lg p-3 w-full"
                required
              />

              <input
                type="number"
                name="availableSeats"
                placeholder="Available Seats"
                min="0"
                value={formData.availableSeats}
                onChange={handleChange}
                className="border rounded-lg p-3 w-full"
                required
              />
            </div>

            <div className="flex flex-wrap gap-3 mt-6">
              <button
                type="submit"
                disabled={saving}
                className="bg-blue-600 text-white px-6 py-3 rounded-lg hover:bg-blue-700 disabled:opacity-50"
              >
                {saving
                  ? "Saving..."
                  : editingId !== null
                    ? "Update Event"
                    : "Create Event"}
              </button>

              {editingId !== null && (
                <button
                  type="button"
                  onClick={handleCancelEdit}
                  className="bg-gray-500 text-white px-6 py-3 rounded-lg hover:bg-gray-600"
                >
                  Cancel Edit
                </button>
              )}
            </div>
          </form>
        </div>

        {/* Manage Events */}
        <div className="bg-white rounded-xl shadow p-6">
          <h2 className="text-2xl font-semibold mb-6">Manage Events</h2>

          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="bg-gray-100">
                  <th className="p-3 border">Event Code</th>
                  <th className="p-3 border">Event Name</th>
                  <th className="p-3 border">Venue</th>
                  <th className="p-3 border">Date</th>
                  <th className="p-3 border">Price</th>
                  <th className="p-3 border">Seats</th>
                  <th className="p-3 border">Actions</th>
                </tr>
              </thead>

              <tbody>
                {loading ? (
                  <tr>
                    <td colSpan="7" className="p-4 text-center">
                      Loading events...
                    </td>
                  </tr>
                ) : events.length === 0 ? (
                  <tr>
                    <td colSpan="7" className="p-4 text-center">
                      No events available.
                    </td>
                  </tr>
                ) : (
                  events.map((event) => (
                    <tr key={event.id} className="hover:bg-gray-50">
                      <td className="p-3 border">
                        {event.event_code || "N/A"}
                      </td>

                      <td className="p-3 border">{event.name || "N/A"}</td>

                      <td className="p-3 border">{event.venue || "N/A"}</td>

                      <td className="p-3 border">
                        {event.date_time
                          ? new Date(event.date_time).toLocaleString()
                          : "N/A"}
                      </td>

                      <td className="p-3 border">₹{event.ticket_price}</td>

                      <td className="p-3 border">{event.available_seats}</td>

                      <td className="p-3 border">
                        <div className="flex flex-wrap gap-2">
                          <button
                            type="button"
                            onClick={() => handleEdit(event)}
                            disabled={busyId === event.id}
                            className="bg-yellow-500 text-white px-3 py-1 rounded hover:bg-yellow-600"
                          >
                            Edit
                          </button>

                          <button
                            type="button"
                            onClick={() => handleDelete(event.id)}
                            disabled={busyId === event.id}
                            className="bg-red-600 text-white px-3 py-1 rounded hover:bg-red-700"
                          >
                            Delete
                          </button>

                          <button
                            type="button"
                            onClick={() => handleAddSeats(event.id)}
                            disabled={busyId === event.id}
                            className="bg-green-600 text-white px-3 py-1 rounded hover:bg-green-700"
                          >
                            Add Seats
                          </button>
                        </div>
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
}

export default Admin;
