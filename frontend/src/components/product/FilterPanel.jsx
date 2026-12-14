import { SORT_OPTIONS } from '../../utils/constants.js'
import Button from '../common/Button.jsx'

export default function FilterPanel({
  categories = [],
  filters,
  onChange,
  onReset,
}) {
  return (
    <div className="space-y-4 rounded-xl border border-gray-200 bg-white p-4">
      <div className="flex items-center justify-between">
        <h2 className="text-sm font-semibold text-gray-900">Filters</h2>
        <Button variant="ghost" size="sm" onClick={onReset}>
          Reset
        </Button>
      </div>

      <div className="space-y-1.5">
        <label className="block text-xs font-medium text-gray-600">Category</label>
        <select
          value={filters.category || ''}
          onChange={(e) => onChange({ ...filters, category: e.target.value, page: 1 })}
          className="w-full rounded-lg border border-gray-300 bg-white px-2.5 py-2 text-sm"
        >
          <option value="">All Categories</option>
          {categories.map((cat) => (
            <option key={cat.name} value={cat.name}>
              {cat.name} ({cat.count})
            </option>
          ))}
        </select>
      </div>

      <div className="grid grid-cols-2 gap-2">
        <div className="space-y-1">
          <label className="block text-xs font-medium text-gray-600">Min ₹</label>
          <input
            type="number"
            min="0"
            placeholder="0"
            value={filters.min_price || ''}
            onChange={(e) => onChange({ ...filters, min_price: e.target.value, page: 1 })}
            className="w-full rounded-lg border border-gray-300 px-2.5 py-1.5 text-sm"
          />
        </div>
        <div className="space-y-1">
          <label className="block text-xs font-medium text-gray-600">Max ₹</label>
          <input
            type="number"
            min="0"
            placeholder="5000"
            value={filters.max_price || ''}
            onChange={(e) => onChange({ ...filters, max_price: e.target.value, page: 1 })}
            className="w-full rounded-lg border border-gray-300 px-2.5 py-1.5 text-sm"
          />
        </div>
      </div>

      <div className="space-y-1.5">
        <label className="block text-xs font-medium text-gray-600">Sort By</label>
        <select
          value={filters.sort_by || 'title_asc'}
          onChange={(e) => onChange({ ...filters, sort_by: e.target.value, page: 1 })}
          className="w-full rounded-lg border border-gray-300 bg-white px-2.5 py-2 text-sm"
        >
          {SORT_OPTIONS.map((opt) => (
            <option key={opt.value} value={opt.value}>
              {opt.label}
            </option>
          ))}
        </select>
      </div>
    </div>
  )
}
