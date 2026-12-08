import { useEffect, useState } from 'react'
import { getHealth } from './api.js'

// Stage 1 page: calls GET /api/health and shows the live response, or a failure message.
export default function App() {
  const [health, setHealth] = useState(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)

  // Ask the backend for its health again when the "Check again" button is clicked.
  async function loadHealth() {
    try {
      setHealth(await getHealth())
    } catch (err) {
      setHealth(null)
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  function checkAgain() {
    setLoading(true)
    setError('')
    loadHealth()
  }

  // Runs once when the page first loads.
  useEffect(() => {
    getHealth()
      .then(setHealth, (err) => setError(err.message))
      .finally(() => setLoading(false))
  }, [])

  return (
    <main>
      <h1>Membership Request Tracker</h1>
      <section aria-live="polite">
        <h2>Backend status</h2>
        {loading && <p>Checking the backend…</p>}
        {!loading && error && <p className="error">{error}</p>}
        {!loading && health && (
          <div className="ok">
            <p>Backend says: <strong>{health.status}</strong></p>
            <p>Server time (UTC): {health.server_time}</p>
          </div>
        )}
        <button type="button" onClick={checkAgain} disabled={loading}>
          Check again
        </button>
      </section>
    </main>
  )
}
