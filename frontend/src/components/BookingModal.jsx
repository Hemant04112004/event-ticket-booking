import { useEffect, useState } from 'react';
import { X } from 'lucide-react';
import api from '../services/api';

export default function BookingModal({ event, onClose, onBooked }) {
  const [tickets, setTickets] = useState(1);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (event) {
      setTickets(1);
      setError('');
    }
  }, [event]);

  if (!event) return null;

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      await api.post(`/events/${event.id}/book`, { tickets: Number(tickets) });
      onBooked();
      onClose();
    } catch (err) {
      setError(err.response?.data?.detail || 'Booking failed.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 px-4 backdrop-blur-xs">
      <div className="w-full max-w-md rounded-2xl bg-white p-6 shadow-xl">
        <div className="mb-4 flex items-center justify-between">
          <h3 className="text-lg font-bold text-slate-900">Book Tickets</h3>
          <button onClick={onClose} className="cursor-pointer text-slate-400 hover:text-slate-600">
            <X className="h-5 w-5" />
          </button>
        </div>

        <div className="mb-5 rounded-xl bg-slate-50 p-4">
          <p className="font-bold text-slate-900">{event.name}</p>
          <p className="mt-1 text-sm text-slate-600">{event.venue}</p>
          <p className="mt-1 text-sm text-slate-500">{new Date(event.date_time).toLocaleString()}</p>
        </div>

        {error && (
          <div className="mb-4 rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="mb-1 block text-sm font-medium text-slate-700">Number of tickets</label>
            <input
              type="number"
              min="1"
              max={event.seats_available}
              required
              value={tickets}
              onChange={(e) => setTickets(e.target.value)}
              className="w-full rounded-lg border border-slate-300 px-3.5 py-2 focus:outline-none focus:ring-2 focus:ring-indigo-500"
            />
            <p className="mt-1 text-xs text-slate-500">
              {event.seats_available} seats available
            </p>
          </div>

          <div className="flex items-center justify-between rounded-lg border border-slate-200 p-3">
            <span className="text-sm text-slate-600">Total</span>
            <span className="text-xl font-bold text-slate-900">
              ₹{(Number(tickets || 0) * event.ticket_price).toFixed(2)}
            </span>
          </div>

          <div className="flex gap-3">
            <button
              type="button"
              onClick={onClose}
              className="flex-1 cursor-pointer rounded-lg border border-slate-300 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={loading}
              className="flex-1 cursor-pointer rounded-lg bg-indigo-600 py-2 text-sm font-semibold text-white hover:bg-indigo-700 disabled:opacity-50"
            >
              {loading ? 'Booking...' : 'Confirm Booking'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
