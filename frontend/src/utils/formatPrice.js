const formatter = new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 })

export default function formatPrice(amount) {
  return formatter.format(amount)
}
