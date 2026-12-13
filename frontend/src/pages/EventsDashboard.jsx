import { useEffect, useState } from 'react';
import { Calendar, Edit2, MapPin, Plus, PlusCircle, Search, Trash2, Users } from 'lucide-react';
import api from '../services/api';
import { useAuth } from '../context/AuthContext';
import BookingModal from '../components/BookingModal';
import AdminEventModal from '../components/AdminEventModal';

const INITIAL_FILTERS = {
  name: '',
  venue: '',
  category: '',
  min_price: '',
  max_price: '',
  min_date: '',
  max_date: '',
};

export default function EventsDashboard() {
  const { user } = useAuth();
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filters, setFilters] = useState(INITIAL_FILTERS);
  const [selectedEventForBooking, setSelectedEventForBooking] = useState(null);
  const [adminModalOpen, setAdminModalOpen] = useState(false);
  const [editingEvent, setEditingEvent] = useState(null);
  const [toast, setToast] = useState('');

  const showToast = (message) => {
    setToast(message);
    window.setTimeout(() => setToast(''), 3500);
  };

  const fetchEvents = async (activeFilters = filters) => {
    setLoading(true);
    try {
      const hasFilters = Object.values(activeFilters).some((value) => value.trim() !== '');
      if (!hasFilters) {
        const response = await api.get('/events');
        setEvents(response.data);
        return;
      }

      const params = {};
      if (activeFilters.name.trim()) params.name = activeFilters.name.trim();
      if (activeFilters.venue.trim()) params.venue = activeFilters.venue.trim();
      if (activeFilters.category) params.category = activeFilters.category;
      if (activeFilters.min_price !== '') params.min_price = Number(activeFilters.min_price);
      if (activeFilters.max_price !== '') params.max_price = Number(activeFilters.max_price);
      if (activeFilters.min_date) {
        params.min_date = new Date(`${activeFilters.min_date}T00:00:00`).toISOString();
      }
      if (activeFilters.max_date) {
        params.max_date = new Date(`${activeFilters.max_date}T23:59:59.999`).toISOString();
      }

      const response = await api.get('/events/search', { params });
      setEvents(response.data);
    } catch (err) {
      console.error('Failed to load events', err);
      showToast('Failed to fetch events.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    let isMounted = true;
    api.get('/events')
      .then((response) => {
        if (isMounted) setEvents(response.data);
      })
      .catch((err) => {
        console.error('Failed to load events', err);
        if (isMounted) showToast('Failed to fetch events.');
      })
      .finally(() => {
        if (isMounted) setLoading(false);
      });

    return () => {
      isMounted = false;
    };
  }, []);

  const handleSearch = (event) => {
    event.preventDefault();
    fetchEvents(filters);
  };

  const handleCategoryChange = (e) => {
    const updatedFilters = { ...filters, category: e.target.value };
    setFilters(updatedFilters);
    fetchEvents(updatedFilters);
  };

  const handleResetFilters = () => {
    setFilters(INITIAL_FILTERS);
    fetchEvents(INITIAL_FILTERS);
  };

  const handleDeleteEvent = async (eventId) => {
    if (!window.confirm('Delete this event?')) return;
    try {
      await api.delete(`/events/${eventId}`);
      showToast('Event deleted.');
      fetchEvents(filters);
    } catch (err) {
      alert(err.response?.data?.detail || 'Delete failed.');
    }
  };

  const handleAddSeats = async (eventId) => {
    const input = window.prompt('How many seats would you like to add?', '25');
    const seats = Number(input);
    if (!input || !Number.isInteger(seats) || seats < 1) return;
    try {
      await api.post(`/events/${eventId}/add-seats`, { seats });
      showToast(`Added ${seats} seats!`);
      fetchEvents(filters);
    } catch (err) {
      alert(err.response?.data?.detail || 'Failed to add seats.');
    }
  };

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      {toast && (
        <div className="fixed bottom-5 right-5 z-50 rounded-xl bg-emerald-600 px-5 py-3 font-medium text-white shadow-lg">
          {toast}
        </div>
      )}

      <div className="mb-6 flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Upcoming Events</h1>
          <p className="text-sm text-slate-500">Discover concerts, conferences, sports, and theatre shows</p>
        </div>
        {user?.isAdmin && (
          <button
            onClick={() => {
              setEditingEvent(null);
              setAdminModalOpen(true);
            }}
            className="inline-flex cursor-pointer items-center gap-2 rounded-xl bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-indigo-700"
          >
            <Plus className="h-4 w-4" />
            Add Event
          </button>
        )}
      </div>

      <form
        onSubmit={handleSearch}
        className="mb-8 grid grid-cols-1 gap-3 rounded-2xl border border-slate-200 bg-white p-4 shadow-xs sm:grid-cols-2 lg:grid-cols-6"
      >
        <input
          type="text"
          placeholder="Search event name..."
          value={filters.name}
          onChange={(e) => setFilters({ ...filters, name: e.target.value })}
          className="rounded-lg border border-slate-300 px-3 py-2 text-sm"
        />
        <input
          type="text"
          placeholder="Venue..."
          value={filters.venue}
          onChange={(e) => setFilters({ ...filters, venue: e.target.value })}
          className="rounded-lg border border-slate-300 px-3 py-2 text-sm"
        />
        <select
          value={filters.category}
          onChange={handleCategoryChange}
          className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
        >
          <option value="">All Categories</option>
          <option value="concert">Concert</option>
          <option value="conference">Conference</option>
          <option value="sports">Sports</option>
          <option value="theatre">Theatre</option>
        </select>
        <input
          type="number"
          placeholder="Min Price (₹)"
          value={filters.min_price}
          onChange={(e) => setFilters({ ...filters, min_price: e.target.value })}
          className="rounded-lg border border-slate-300 px-3 py-2 text-sm"
        />
        <input
          type="number"
          placeholder="Max Price (₹)"
          value={filters.max_price}
          onChange={(e) => setFilters({ ...filters, max_price: e.target.value })}
          className="rounded-lg border border-slate-300 px-3 py-2 text-sm"
        />
        <input
          type="date"
          aria-label="From date"
          value={filters.min_date}
          onChange={(e) => setFilters({ ...filters, min_date: e.target.value })}
          className="rounded-lg border border-slate-300 px-3 py-2 text-sm"
        />
        <input
          type="date"
          aria-label="To date"
          value={filters.max_date}
          onChange={(e) => setFilters({ ...filters, max_date: e.target.value })}
          className="rounded-lg border border-slate-300 px-3 py-2 text-sm"
        />
        <div className="flex gap-2">
          <button
            type="submit"
            className="flex flex-1 cursor-pointer items-center justify-center gap-1.5 rounded-lg bg-slate-900 text-sm font-medium text-white hover:bg-slate-800"
          >
            <Search className="h-4 w-4" />
            Filter
          </button>
          <button
            type="button"
            onClick={handleResetFilters}
            className="cursor-pointer rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-600 hover:bg-slate-50"
          >
            Reset
          </button>
        </div>
      </form>

      {loading ? (
        <p className="py-12 text-center text-slate-500">Loading events...</p>
      ) : events.length === 0 ? (
        <div className="rounded-2xl border border-slate-200 bg-white p-12 text-center">
          <p className="font-medium text-slate-600">No matching events found.</p>
          <p className="mt-1 text-sm text-slate-400">Try adjusting or resetting your search filters.</p>
          {user?.isAdmin && (
            <p className="mt-1 text-sm text-slate-400">Click &ldquo;Add Event&rdquo; above to create the first event.</p>
          )}
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3">
          {events.map((event) => {
            const eventDate = new Date(`${event.date_time}Z`);
            const isPast = eventDate <= new Date();
            const isSoldOut = event.seats_available <= 0;
            const isDisabled = isPast || isSoldOut;

            return (
              <div
                key={event.id}
                className="flex flex-col justify-between rounded-2xl border border-slate-200 bg-white p-6 shadow-xs transition hover:shadow-md"
              >
                <div>
                  <div className="mb-3 flex items-center justify-between">
                    <span className="rounded-full bg-indigo-50 px-2.5 py-1 text-xs font-bold uppercase tracking-wider text-indigo-700">
                      {event.category}
                    </span>
                    <span className="font-mono text-xs text-slate-400">{event.event_code}</span>
                  </div>
                  <h3 className="mb-2 text-lg font-bold text-slate-900">{event.name}</h3>
                  <div className="mb-4 space-y-1.5 text-sm text-slate-600">
                    <p className="flex items-center gap-2">
                      <MapPin className="h-4 w-4 shrink-0 text-slate-400" />
                      <span>{event.venue}</span>
                    </p>
                    <p className="flex items-center gap-2">
                      <Calendar className="h-4 w-4 shrink-0 text-slate-400" />
                      <span>{eventDate.toLocaleString()}</span>
                    </p>
                    <p className="flex items-center gap-2">
                      <Users className="h-4 w-4 shrink-0 text-slate-400" />
                      {isSoldOut ? (
                        <span className="font-semibold text-red-600">Sold Out</span>
                      ) : (
                        <span>{event.seats_available} seats available</span>
                      )}
                    </p>
                  </div>
                </div>

                <div className="border-t border-slate-100 pt-4">
                  <div className="flex items-center justify-between">
                    <div>
                      <span className="block text-xs text-slate-400">Ticket Price</span>
                      <span className="text-xl font-bold text-slate-900">₹{event.ticket_price}</span>
                    </div>
                    <button
                      disabled={isDisabled}
                      onClick={() => setSelectedEventForBooking(event)}
                      className="cursor-pointer rounded-xl bg-indigo-600 px-4 py-2 text-sm font-semibold text-white transition hover:bg-indigo-700 disabled:cursor-not-allowed disabled:bg-slate-200 disabled:text-slate-400"
                    >
                      {isPast ? 'Event Passed' : isSoldOut ? 'Sold Out' : 'Book'}
                    </button>
                  </div>

                  {user?.isAdmin && (
                    <div className="mt-4 flex items-center justify-between border-t border-slate-100 pt-3 text-xs">
                      <button
                        onClick={() => handleAddSeats(event.id)}
                        className="inline-flex cursor-pointer items-center gap-1 font-medium text-emerald-700 hover:text-emerald-800"
                      >
                        <PlusCircle className="h-3.5 w-3.5" />
                        Add Seats
                      </button>
                      <button
                        onClick={() => {
                          setEditingEvent(event);
                          setAdminModalOpen(true);
                        }}
                        className="inline-flex cursor-pointer items-center gap-1 font-medium text-slate-600 hover:text-indigo-600"
                      >
                        <Edit2 className="h-3.5 w-3.5" />
                        Edit
                      </button>
                      <button
                        onClick={() => handleDeleteEvent(event.id)}
                        className="inline-flex cursor-pointer items-center gap-1 font-medium text-red-600 hover:text-red-700"
                      >
                        <Trash2 className="h-3.5 w-3.5" />
                        Delete
                      </button>
                    </div>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      )}

      <BookingModal
        event={selectedEventForBooking}
        onClose={() => setSelectedEventForBooking(null)}
        onBooked={() => {
          showToast('Tickets booked successfully!');
          fetchEvents(filters);
        }}
      />
      <AdminEventModal
        isOpen={adminModalOpen}
        existingEvent={editingEvent}
        onClose={() => setAdminModalOpen(false)}
        onSaved={() => {
          showToast(editingEvent ? 'Event updated!' : 'Event created!');
          fetchEvents(filters);
        }}
      />
    </div>
  );
}
