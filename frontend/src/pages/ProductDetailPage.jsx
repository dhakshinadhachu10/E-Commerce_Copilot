import { useCallback, useEffect, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import Button from '../components/common/Button.jsx'
import ErrorMessage from '../components/common/ErrorMessage.jsx'
import Loader from '../components/common/Loader.jsx'
import ProductGrid from '../components/product/ProductGrid.jsx'
import ReviewForm from '../components/review/ReviewForm.jsx'
import ReviewList from '../components/review/ReviewList.jsx'
import ReviewSummary from '../components/review/ReviewSummary.jsx'
import useAuth from '../hooks/useAuth.js'
import useCart from '../hooks/useCart.js'
import * as authService from '../services/authService.js'
import { getProduct, getSimilarProducts } from '../services/productService.js'
import { createReview, deleteReview, getProductReviews } from '../services/reviewService.js'
import formatPrice from '../utils/formatPrice.js'

export default function ProductDetailPage() {
  const { id } = useParams()
  const navigate = useNavigate()
  const { user, isAuthenticated, refreshWishlist } = useAuth()
  const { addItem, compareIds, toggleCompare } = useCart()

  const [product, setProduct] = useState(null)
  const [similar, setSimilar] = useState([])
  const [reviewsData, setReviewsData] = useState({ items: [], summary: null })
  const [error, setError] = useState('')
  const [actionMsg, setActionMsg] = useState('')
  const [qty, setQty] = useState(1)
  const [busy, setBusy] = useState(false)

  const loadReviews = useCallback(async () => {
    try {
      const data = await getProductReviews(id)
      setReviewsData(data)
    } catch {
      // Non-critical if reviews fail to load
    }
  }, [id])

  useEffect(() => {
    let active = true
    setProduct(null)
    setError('')
    setActionMsg('')
    getProduct(id)
      .then((data) => {
        if (!active) return
        setProduct(data)
        getSimilarProducts(id, 3)
          .then((res) => active && setSimilar(res.items || []))
          .catch(() => {})
      })
      .catch((err) => active && setError(err.message))
    loadReviews()
    return () => {
      active = false
    }
  }, [id, loadReviews])

  if (error) return <ErrorMessage message={error} />
  if (!product) return <Loader />

  const inWishlist = user?.wishlist?.includes(product.id)
  const isCompared = compareIds.includes(product.id)

  const handleAddToCart = async () => {
    if (!isAuthenticated) {
      navigate('/login')
      return
    }
    setBusy(true)
    setActionMsg('')
    try {
      await addItem(product.id, qty)
      setActionMsg('Added to your cart!')
    } catch (err) {
      setActionMsg(err.message)
    } finally {
      setBusy(false)
    }
  }

  const handleWishlistToggle = async () => {
    if (!isAuthenticated) {
      navigate('/login')
      return
    }
    if (inWishlist) {
      await authService.removeFromWishlist(product.id)
    } else {
      await authService.addToWishlist(product.id)
    }
    await refreshWishlist()
  }

  const handleReviewSubmit = async (payload) => {
    setBusy(true)
    try {
      await createReview(product.id, payload)
      await loadReviews()
    } finally {
      setBusy(false)
    }
  }

  const handleDeleteReview = async (reviewId) => {
    await deleteReview(reviewId)
    await loadReviews()
  }

  return (
    <div className="space-y-10">
      <article className="grid gap-8 rounded-2xl border border-gray-200 bg-white p-6 md:grid-cols-2">
        <div className="h-80 overflow-hidden rounded-xl bg-gray-100">
          {product.image_url ? (
            <img src={product.image_url} alt={product.title} className="h-full w-full object-cover" />
          ) : (
            <div className="flex h-full items-center justify-center text-5xl text-gray-300">📦</div>
          )}
        </div>

        <div className="flex flex-col justify-between space-y-4">
          <div className="space-y-3">
            <p className="text-sm font-medium text-indigo-600">
              {product.brand} · {product.category}
            </p>
            <h1 className="text-3xl font-bold text-gray-900">{product.title}</h1>
            <p className="text-sm leading-relaxed text-gray-600">{product.description}</p>
            <p className="text-2xl font-bold text-gray-900">{formatPrice(product.price)}</p>
            <p className={`text-sm font-medium ${product.stock > 0 ? 'text-emerald-600' : 'text-red-500'}`}>
              {product.stock > 0 ? `${product.stock} units in stock` : 'Currently out of stock'}
            </p>

            {Object.keys(product.specs || {}).length > 0 && (
              <dl className="grid grid-cols-2 gap-2 rounded-xl bg-gray-50 p-3 text-xs">
                {Object.entries(product.specs).map(([k, v]) => (
                  <div key={k}>
                    <dt className="font-medium text-gray-500">{k}</dt>
                    <dd className="font-semibold text-gray-900">{String(v)}</dd>
                  </div>
                ))}
              </dl>
            )}
          </div>

          <div className="space-y-3 pt-2">
            <div className="flex flex-wrap items-center gap-3">
              <input
                type="number"
                min={1}
                max={Math.max(1, product.stock)}
                value={qty}
                onChange={(e) => setQty(Math.max(1, Number(e.target.value)))}
                className="w-20 rounded-lg border border-gray-300 px-3 py-2 text-sm"
              />
              <Button disabled={product.stock <= 0 || busy} onClick={handleAddToCart}>
                Add to Cart
              </Button>
              <Button variant="secondary" onClick={handleWishlistToggle}>
                {inWishlist ? '♥ Wishlisted' : '♡ Wishlist'}
              </Button>
              <Button variant="secondary" onClick={() => toggleCompare(product.id)}>
                {isCompared ? 'Compared ✓' : 'Compare'}
              </Button>
            </div>
            {actionMsg && <p className="text-sm font-medium text-indigo-600">{actionMsg}</p>}
          </div>
        </div>
      </article>

      <section className="space-y-4">
        <h2 className="text-xl font-bold text-gray-900">Customer Reviews</h2>
        <ReviewSummary summary={reviewsData.summary} />
        <ReviewList reviews={reviewsData.items} onDelete={handleDeleteReview} />
        {isAuthenticated ? (
          <ReviewForm onSubmit={handleReviewSubmit} submitting={busy} />
        ) : (
          <p className="text-sm text-gray-500">Sign in to write a review.</p>
        )}
      </section>

      {similar.length > 0 && (
        <section className="space-y-4">
          <h2 className="text-xl font-bold text-gray-900">Similar Recommendations</h2>
          <ProductGrid products={similar} />
        </section>
      )}
    </div>
  )
}
