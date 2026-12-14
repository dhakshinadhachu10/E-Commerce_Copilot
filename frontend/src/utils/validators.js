export function validateEmail(email) {
  if (!email || !email.trim()) return 'Email is required.'
  const ok = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.trim())
  return ok ? '' : 'Enter a valid email address.'
}

export function validatePassword(password, minLength = 6) {
  if (!password) return 'Password is required.'
  if (password.length < minLength) return `Password must be at least ${minLength} characters.`
  return ''
}

export function validateRequired(value, label = 'This field') {
  if (!value || !String(value).trim()) return `${label} is required.`
  return ''
}
