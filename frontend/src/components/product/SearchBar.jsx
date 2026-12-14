export default function SearchBar({ value, onChange }) {
  return (
    <input
      type="search"
      value={value}
      maxLength={100}
      onChange={(event) => onChange(event.target.value)}
      placeholder="Search by name, brand or category"
      aria-label="Search products"
      className="w-full rounded border bg-white p-2"
    />
  )
}
