import { useEffect, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import Button from '../components/common/Button.jsx'
import ErrorMessage from '../components/common/ErrorMessage.jsx'
import Loader from '../components/common/Loader.jsx'
import FilterPanel from '../components/product/FilterPanel.jsx'
import ProductGrid from '../components/product/ProductGrid.jsx'
import SearchBar from '../components/product/SearchBar.jsx'
import useDebounce from '../hooks/useDebounce.js'
import useProducts from '../hooks/useProducts.js'
import { getCategories, semanticSearch } from '../services/productService.js'

export default function ProductListPage() {
  const [searchParams] = useSearchParams()
  const [search, setSearch] = useState(searchParams.get('q') || '')
  const [categories, setCategories] = useState([])
  const [filters, setFilters] = useState({
    category: searchParams.get('category') || '',
    min_price: '',
    max_price: '',
    sort_by: 'title_asc',
    page: 1,
    page_size: 12,
  })
  const [aiMode, setAiMode] = useState(false)
  const [aiState, setAiState] = useState({ items: [], loading: false, error: '', meta: null })

  const debouncedSearch = useDebounce(search.trim())

  useEffect(() => {
    getCategories()
      .then(setCategories)
      .catch(() => {})
  }, [])

  const { products, total, loading, error } = useProducts({
    q: debouncedSearch,
    category: filters.category,
    min_price: filters.min_price,
    max_price: filters.max_price,
    sort_by: filters.sort_by,
    page: filters.page,
    page_size: filters.page_size,
  })

  useEffect(() => {
    if (!aiMode || !debouncedSearch) {
      setAiState({ items: [], loading: false, error: '', meta: null })
      return
    }
    let active = true
    setAiState((prev) => ({ ...prev, loading: true, error: '' }))
    semanticSearch({
      query: debouncedSearch,
      category: filters.category || undefined,
      max_price: filters.max_price ? Number(filters.max_price) : undefined,
      limit: 12,
    })
      .then((res) => {
        if (!active) return
        setAiState({
          items: res.items.map((r) => r.product),
          loading: false,
          error: '',
          meta: { intent: res.parsed_intent, entities: res.extracted_entities },
        })
      })
      .catch((err) => active && setAiState({ items: [], loading: false, error: err.message, meta: null }))
    return () => {
      active = false
    }
  }, [aiMode, debouncedSearch, filters.category, filters.max_price])

  const resetFilters = () => {
    setSearch('')
    setFilters({ category: '', min_price: '', max_price: '', sort_by: 'title_asc', page: 1, page_size: 12 })
  }

  const displayedProducts = aiMode && debouncedSearch ? aiState.items : products
  const isLoading = aiMode && debouncedSearch ? aiState.loading : loading
  const activeError = aiMode && debouncedSearch ? aiState.error : error
  const totalPages = Math.max(1, Math.ceil(total / filters.page_size))

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center">
        <div className="flex-1">
          <SearchBar value={search} onChange={setSearch} />
        </div>
        <Button
          variant={aiMode ? 'primary' : 'secondary'}
          onClick={() => setAiMode((prev) => !prev)}
        >
          {aiMode ? '✨ AI Semantic Search: ON' : '✨ AI Semantic Search'}
        </Button>
      </div>

      {aiMode && aiState.meta && (
        <div className="rounded-lg border border-indigo-200 bg-indigo-50 px-4 py-2 text-xs text-indigo-800">
          Parsed intent: <strong>{aiState.meta.intent}</strong>
          {Object.keys(aiState.meta.entities || {}).length > 0 && (
            <> · Entities: {JSON.stringify(aiState.meta.entities)}</>
          )}
        </div>
      )}

      <div className="grid gap-6 md:grid-cols-[240px_1fr]">
        <aside>
          <FilterPanel
            categories={categories}
            filters={filters}
            onChange={setFilters}
            onReset={resetFilters}
          />
        </aside>

        <div className="space-y-4">
          {isLoading && <Loader />}
          {activeError && <ErrorMessage message={activeError} />}
          {!isLoading && !activeError && <ProductGrid products={displayedProducts} />}

          {!aiMode && total > filters.page_size && (
            <div className="flex items-center justify-center gap-3 pt-2">
              <Button
                variant="secondary"
                size="sm"
                disabled={filters.page <= 1}
                onClick={() => setFilters((f) => ({ ...f, page: f.page - 1 }))}
              >
                Previous
              </Button>
              <span className="text-sm text-gray-600">
                Page {filters.page} of {totalPages}
              </span>
              <Button
                variant="secondary"
                size="sm"
                disabled={filters.page >= totalPages}
                onClick={() => setFilters((f) => ({ ...f, page: f.page + 1 }))}
              >
                Next
              </Button>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
