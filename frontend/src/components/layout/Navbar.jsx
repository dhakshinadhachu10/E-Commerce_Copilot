import { Link, NavLink } from 'react-router-dom'
import useAuth from '../../hooks/useAuth.js'
import useCart from '../../hooks/useCart.js'
import useChat from '../../hooks/useChat.js'

export default function Navbar() {
  const { user, isAuthenticated, isAdmin, logout } = useAuth()
  const { cart, compareIds } = useCart()
  const { isOpen, setIsOpen } = useChat()

  const navLinkClass = ({ isActive }) =>
    `rounded-md px-2.5 py-1.5 text-sm font-medium transition ${
      isActive ? 'bg-indigo-800 text-white' : 'text-indigo-100 hover:bg-indigo-600 hover:text-white'
    }`

  return (
    <header className="sticky top-0 z-40 bg-indigo-700 text-white shadow-sm">
      <nav className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-3 px-4 py-3">
        <div className="flex items-center gap-6">
          <Link to="/" className="flex items-center gap-2 text-lg font-bold tracking-tight">
            <span>🛍️</span>
            <span>Shopping Copilot</span>
          </Link>
          <div className="hidden items-center gap-1 sm:flex">
            <NavLink to="/" end className={navLinkClass}>
              Home
            </NavLink>
            <NavLink to="/products" className={navLinkClass}>
              Catalog
            </NavLink>
            <NavLink to="/compare" className={navLinkClass}>
              Compare{compareIds.length > 0 ? ` (${compareIds.length})` : ''}
            </NavLink>
            {isAuthenticated && (
              <>
                <NavLink to="/wishlist" className={navLinkClass}>
                  Wishlist
                </NavLink>
                <NavLink to="/orders" className={navLinkClass}>
                  Orders
                </NavLink>
              </>
            )}
            {isAdmin && (
              <NavLink to="/admin" className={navLinkClass}>
                Admin
              </NavLink>
            )}
          </div>
        </div>

        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={() => setIsOpen(!isOpen)}
            className="rounded-lg bg-white/15 px-3 py-1.5 text-sm font-medium text-white hover:bg-white/25"
          >
            ✨ AI Copilot
          </button>

          <Link
            to="/cart"
            className="relative rounded-lg bg-indigo-800 px-3 py-1.5 text-sm font-medium hover:bg-indigo-900"
          >
            Cart
            {cart.item_count > 0 && (
              <span className="ml-1.5 rounded-full bg-amber-400 px-1.5 py-0.5 text-xs font-bold text-gray-900">
                {cart.item_count}
              </span>
            )}
          </Link>

          {isAuthenticated ? (
            <div className="flex items-center gap-2">
              <span className="hidden text-xs text-indigo-100 md:inline">Hi, {user.name}</span>
              <button
                type="button"
                onClick={logout}
                className="rounded-lg border border-indigo-400 px-2.5 py-1 text-xs font-medium hover:bg-indigo-600"
              >
                Logout
              </button>
            </div>
          ) : (
            <div className="flex items-center gap-1.5">
              <Link
                to="/login"
                className="rounded-lg px-2.5 py-1.5 text-sm font-medium text-indigo-100 hover:bg-indigo-600"
              >
                Login
              </Link>
              <Link
                to="/register"
                className="rounded-lg bg-white px-3 py-1.5 text-sm font-semibold text-indigo-700 hover:bg-indigo-50"
              >
                Sign Up
              </Link>
            </div>
          )}
        </div>
      </nav>
    </header>
  )
}
