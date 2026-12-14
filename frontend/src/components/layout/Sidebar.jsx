import { NavLink } from 'react-router-dom'

export default function Sidebar() {
  const linkClass = ({ isActive }) =>
    `block rounded-lg px-3 py-2 text-sm font-medium transition ${
      isActive ? 'bg-indigo-50 text-indigo-700' : 'text-gray-700 hover:bg-gray-100'
    }`

  return (
    <aside className="w-full shrink-0 rounded-xl border border-gray-200 bg-white p-4 md:w-56">
      <p className="mb-3 px-3 text-xs font-semibold uppercase tracking-wider text-gray-400">
        Admin Console
      </p>
      <nav className="space-y-1">
        <NavLink to="/admin" end className={linkClass}>
          Dashboard
        </NavLink>
        <NavLink to="/admin/products" className={linkClass}>
          Manage Products
        </NavLink>
        <NavLink to="/admin/orders" className={linkClass}>
          Manage Orders
        </NavLink>
      </nav>
    </aside>
  )
}
