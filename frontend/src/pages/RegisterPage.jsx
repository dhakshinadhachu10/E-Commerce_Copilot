import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import Button from '../components/common/Button.jsx'
import Input from '../components/common/Input.jsx'
import useAuth from '../hooks/useAuth.js'
import { validateEmail, validatePassword, validateRequired } from '../utils/validators.js'

export default function RegisterPage() {
  const { register } = useAuth()
  const navigate = useNavigate()
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    const err =
      validateRequired(name, 'Name') || validateEmail(email) || validatePassword(password, 6)
    if (err) {
      setError(err)
      return
    }
    setError('')
    setSubmitting(true)
    try {
      await register({ name: name.trim(), email: email.trim(), password })
      navigate('/', { replace: true })
    } catch (e2) {
      setError(e2.message)
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <h1 className="text-xl font-bold text-gray-900">Create your account</h1>
      {error && <p className="rounded-lg bg-red-50 p-2.5 text-sm text-red-600">{error}</p>}

      <Input
        id="reg-name"
        label="Full Name"
        value={name}
        onChange={(e) => setName(e.target.value)}
        placeholder="Priya Sharma"
      />

      <Input
        id="reg-email"
        type="email"
        label="Email"
        value={email}
        onChange={(e) => setEmail(e.target.value)}
        placeholder="priya@example.com"
      />

      <Input
        id="reg-password"
        type="password"
        label="Password"
        value={password}
        onChange={(e) => setPassword(e.target.value)}
        placeholder="At least 6 characters"
      />

      <Button type="submit" className="w-full" disabled={submitting}>
        {submitting ? 'Creating account...' : 'Sign Up'}
      </Button>

      <p className="text-center text-sm text-gray-600">
        Already have an account?{' '}
        <Link to="/login" className="font-semibold text-indigo-600 hover:underline">
          Sign in
        </Link>
      </p>
    </form>
  )
}
