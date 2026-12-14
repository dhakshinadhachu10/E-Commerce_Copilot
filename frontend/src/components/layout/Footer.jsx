import { Link } from 'react-router-dom'

export default function Footer() {
  return (
    <footer className="mt-16 border-t border-gray-200 bg-white">
      <div className="mx-auto flex max-w-6xl flex-col items-center justify-between gap-4 px-4 py-6 text-sm text-gray-500 sm:flex-row">
        <p>© {new Date().getFullYear()} Shopping Copilot — AI-Powered Ecommerce Storefront</p>
        <div className="flex gap-4">
          <Link to="/products" className="hover:text-indigo-600">
            Catalog
          </Link>
          <Link to="/compare" className="hover:text-indigo-600">
            Compare
          </Link>
          <Link to="/cart" className="hover:text-indigo-600">
            Cart
          </Link>
        </div>
      </div>
    </footer>
  )
}
