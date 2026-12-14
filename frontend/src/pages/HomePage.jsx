import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import Button from '../components/common/Button.jsx'
import ErrorMessage from '../components/common/ErrorMessage.jsx'
import Loader from '../components/common/Loader.jsx'
import ProductGrid from '../components/product/ProductGrid.jsx'
import useChat from '../hooks/useChat.js'
import { getCategories, getPopularProducts } from '../services/productService.js'

export default function HomePage() {
  const [popular, setPopular] = useState([])
  const [categories, setCategories] = useState([])
  const [copilotQuery, setCopilotQuery] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const { setIsOpen, sendMessage } = useChat()
  const navigate = useNavigate()

  useEffect(() => {
    let active = true
    Promise.all([getPopularProducts(6), getCategories()])
      .then(([popRes, catRes]) => {
        if (!active) return
        setPopular(popRes.items || [])
        setCategories(catRes || [])
      })
      .catch((err) => active && setError(err.message))
      .finally(() => active && setLoading(false))
    return () => {
      active = false
    }
  }, [])

  const handleCopilotSubmit = async (e) => {
    e.preventDefault()
    if (!copilotQuery.trim()) return
    setIsOpen(true)
    const msg = copilotQuery
    setCopilotQuery('')
    await sendMessage(msg)
  }

  return (
    <div className="space-y-10">
      <section className="rounded-2xl bg-gradient-to-br from-indigo-700 via-indigo-600 to-violet-700 px-6 py-10 text-white shadow-md sm:px-10">
        <div className="max-w-2xl space-y-4">
          <span className="inline-block rounded-full bg-white/15 px-3 py-1 text-xs font-semibold">
            ✨ AI-Powered Shopping Assistant
          </span>
          <h1 className="text-3xl font-bold tracking-tight sm:text-4xl">
            Find the right gear faster with Shopping Copilot
          </h1>
          <p className="text-sm text-indigo-100 sm:text-base">
            Describe what you need in plain English, compare specs side by side, or browse our curated catalog.
          </p>

          <form onSubmit={handleCopilotSubmit} className="flex flex-col gap-2 pt-2 sm:flex-row">
            <input
              type="text"
              value={copilotQuery}
              onChange={(e) => setCopilotQuery(e.target.value)}
              placeholder="Try: 'waterproof trail shoes under 3000'"
              className="flex-1 rounded-xl bg-white px-4 py-3 text-sm text-gray-900 placeholder:text-gray-400 focus:outline-none"
            />
            <Button type="submit" size="lg" className="bg-amber-400 text-gray-900 hover:bg-amber-300">
              Ask Copilot
            </Button>
          </form>
        </div>
      </section>

      {categories.length > 0 && (
        <section className="space-y-3">
          <div className="flex items-center justify-between">
            <h2 className="text-xl font-bold text-gray-900">Shop by Category</h2>
            <Link to="/products" className="text-sm font-medium text-indigo-600 hover:underline">
              View all →
            </Link>
          </div>
          <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
            {categories.map((cat) => (
              <button
                key={cat.name}
                type="button"
                onClick={() => navigate(`/products?category=${encodeURIComponent(cat.name)}`)}
                className="flex items-center justify-between rounded-xl border border-gray-200 bg-white p-4 text-left transition hover:border-indigo-300 hover:shadow-sm"
              >
                <span className="font-semibold text-gray-900">{cat.name}</span>
                <span className="rounded-full bg-indigo-50 px-2.5 py-0.5 text-xs font-medium text-indigo-700">
                  {cat.count}
                </span>
              </button>
            ))}
          </div>
        </section>
      )}

      <section className="space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="text-xl font-bold text-gray-900">Popular Picks</h2>
          <Link to="/products" className="text-sm font-medium text-indigo-600 hover:underline">
            Browse full catalog →
          </Link>
        </div>
        {loading && <Loader />}
        {error && <ErrorMessage message={error} />}
        {!loading && !error && <ProductGrid products={popular} />}
      </section>
    </div>
  )
}
