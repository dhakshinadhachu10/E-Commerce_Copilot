import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import Button from '../components/common/Button.jsx'
import ErrorMessage from '../components/common/ErrorMessage.jsx'
import Loader from '../components/common/Loader.jsx'
import ProductGrid from '../components/product/ProductGrid.jsx'
import useAuth from '../hooks/useAuth.js'
import { getWishlist, removeFromWishlist } from '../services/authService.js'

export default function WishlistPage() {
  const { refreshWishlist } = useAuth()
  const [items, setItems] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const load = async () => {
    setLoading(true)
    try {
      const data = await getWishlist()
      setItems(data.items || [])
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load()
  }, [])

  const handleRemove = async (productId) => {
    const data = await removeFromWishlist(productId)
    setItems(data.items || [])
    await refreshWishlist()
  }

  if (loading) return <Loader />
  if (error) return <ErrorMessage message={error} />

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-gray-900">Your Wishlist</h1>
      {!items.length ? (
        <div className="rounded-2xl border border-dashed border-gray-300 bg-white p-10 text-center">
          <p className="text-gray-500">No saved products yet.</p>
          <Link to="/products" className="mt-4 inline-block">
            <Button>Discover Products</Button>
          </Link>
        </div>
      ) : (
        <div className="space-y-4">
          <ProductGrid products={items} />
          <div className="flex flex-wrap gap-2">
            {items.map((item) => (
              <Button key={item.id} variant="ghost" size="sm" onClick={() => handleRemove(item.id)}>
                Remove {item.title}
              </Button>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
