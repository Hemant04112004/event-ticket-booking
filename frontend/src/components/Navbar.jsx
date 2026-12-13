import { Link, useNavigate } from 'react-router-dom';
import { Ticket, LogOut, ShieldCheck, Calendar, BookmarkCheck } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export default function Navbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <nav className="bg-slate-900 text-white shadow-md">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
        <Link to="/" className="flex items-center gap-2 text-xl font-bold text-indigo-400">
          <Ticket className="w-6 h-6" />
          <span>EventPass</span>
        </Link>

        {user ? (
          <div className="flex items-center gap-6">
            <Link
              to="/"
              className="flex items-center gap-1.5 text-sm font-medium text-slate-200 hover:text-white transition"
            >
              <Calendar className="w-4 h-4" />
              Upcoming Events
            </Link>
            <Link
              to="/bookings"
              className="flex items-center gap-1.5 text-sm font-medium text-slate-200 hover:text-white transition"
            >
              <BookmarkCheck className="w-4 h-4" />
              My Bookings
            </Link>
            {user.isAdmin && (
              <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-amber-500/20 text-amber-300 border border-amber-500/30">
                <ShieldCheck className="w-3.5 h-3.5" />
                Admin
              </span>
            )}
            <button
              onClick={handleLogout}
              className="flex items-center gap-1.5 bg-slate-800 hover:bg-slate-700 px-3 py-1.5 rounded-lg text-sm font-medium transition cursor-pointer"
            >
              <LogOut className="w-4 h-4" />
              Logout
            </button>
          </div>
        ) : (
          <div className="flex items-center gap-4">
            <Link to="/login" className="text-sm font-medium text-slate-200 hover:text-white">
              Login
            </Link>
            <Link
              to="/register"
              className="bg-indigo-600 hover:bg-indigo-500 px-4 py-1.5 rounded-lg text-sm font-medium transition"
            >
              Register
            </Link>
          </div>
        )}
      </div>
    </nav>
  );
}
