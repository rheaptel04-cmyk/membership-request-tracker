import { useState } from 'react'
import { createRequest } from '../api.js'

export const CATEGORIES = ['Contact update', 'Membership question', 'Document request']
export const PRIORITIES = ['Normal', 'Urgent']

const EMPTY = { member_ref: '', category: CATEGORIES[0], summary: '', priority: 'Normal' }

// The "New request" form. It holds the typed values in its own state (fields).
// handleSubmit sends them to POST /api/requests.
export default function RequestForm({ onCreated }) {
  const [fields, setFields] = useState(EMPTY)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')

  function update(name, value) {
    setFields((current) => ({ ...current, [name]: value }))
  }

  async function handleSubmit(event) {
    event.preventDefault() // stop the browser from reloading the page
    setError('')
    setMessage('')

    // Quick checks so the user gets help before sending. The backend checks the same rules again.
    if (!fields.member_ref.trim()) return setError('Member reference is required.')
    if (!fields.summary.trim()) return setError('Summary is required (spaces only do not count).')

    setSaving(true) // disables Submit so ordinary repeated clicks do not send twice
    try {
      const saved = await createRequest(fields)
      setFields(EMPTY) // clear the form only after a successful save
      setMessage(`Request ${saved.request_id} saved.`)
      onCreated(saved)
    } catch (err) {
      setError(err.message) // the typed values stay in the form so the user can retry
    } finally {
      setSaving(false)
    }
  }

  return (
    <section>
      <h2>New request</h2>
      <form onSubmit={handleSubmit} noValidate>
        <label htmlFor="member_ref">Member reference</label>
        <input
          id="member_ref"
          value={fields.member_ref}
          maxLength={20}
          placeholder="e.g. M100"
          onChange={(e) => update('member_ref', e.target.value)}
        />

        <label htmlFor="category">Category</label>
        <select id="category" value={fields.category} onChange={(e) => update('category', e.target.value)}>
          {CATEGORIES.map((c) => (
            <option key={c} value={c}>{c}</option>
          ))}
        </select>

        <label htmlFor="priority">Priority</label>
        <select id="priority" value={fields.priority} onChange={(e) => update('priority', e.target.value)}>
          {PRIORITIES.map((p) => (
            <option key={p} value={p}>{p}</option>
          ))}
        </select>

        <label htmlFor="summary">Summary</label>
        <input
          id="summary"
          value={fields.summary}
          maxLength={200}
          placeholder="Short description, up to 200 characters"
          onChange={(e) => update('summary', e.target.value)}
        />

        <div>
          <button type="submit" disabled={saving}>{saving ? 'Saving…' : 'Submit'}</button>
        </div>
        <div aria-live="polite">
          {error && <p className="error" role="alert">{error}</p>}
          {message && <p className="ok">{message}</p>}
        </div>
      </form>
    </section>
  )
}
