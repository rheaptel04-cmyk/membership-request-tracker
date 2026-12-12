import { useEffect, useState } from 'react'
import { closeRequest, getRequest, setOwner } from '../api.js'
import { formatDate } from './RequestList.jsx'

// The detail view for one request. It fetches the request from GET /api/requests/{id},
// lets staff change the owner (PATCH .../owner) and close it with a note (POST .../close).
// A Closed request is read-only: the controls are disabled.
export default function RequestDetail({ requestId, owners, ownersError, onRetryOwners, onChanged, onClose }) {
  const [request, setRequest] = useState(null)
  const [loading, setLoading] = useState(true)
  const [loadError, setLoadError] = useState('')
  const [ownerChoice, setOwnerChoice] = useState('') // '' means Unassigned
  const [note, setNote] = useState('')
  const [busy, setBusy] = useState(false) // true while an owner or close call is running
  const [actionError, setActionError] = useState('')
  const [message, setMessage] = useState('')

  // Put a request from the API on screen and match the dropdown to its owner.
  function show(saved) {
    setRequest(saved)
    setOwnerChoice(saved.owner_id === null ? '' : String(saved.owner_id))
  }

  async function load() {
    setLoading(true)
    setLoadError('')
    try {
      show(await getRequest(requestId))
    } catch (err) {
      setLoadError(err.message)
    } finally {
      setLoading(false)
    }
  }

  // Runs when the detail view opens. (App gives each request its own detail view with key=.)
  useEffect(() => {
    load()
  }, []) // eslint-disable-line react-hooks/exhaustive-deps

  // Run one change against the API. On success, show the updated request and refresh the list.
  // On failure, show the error; the stored record was not changed.
  async function runAction(action, successText, refreshList = true) {
    setBusy(true)
    setActionError('')
    setMessage('')
    try {
      show(await action())
      setMessage(successText)
      if (refreshList) onChanged()
      return true
    } catch (err) {
      setActionError(err.message)
      return false
    } finally {
      setBusy(false)
    }
  }

  function handleSaveOwner(event) {
    event.preventDefault()
    const ownerId = ownerChoice === '' ? null : Number(ownerChoice) // Unassigned sends null
    runAction(() => setOwner(requestId, ownerId), 'Owner saved.')
  }

  async function handleCloseRequest(event) {
    event.preventDefault()
    if (!note.trim()) {
      setMessage('')
      setActionError('A resolution note is required to close a request.')
      return
    }
    // The detail view already shows the closed request, so skip the list refresh.
    const closed = await runAction(() => closeRequest(requestId, note), 'Request closed.', false)
    if (closed) setNote('')
  }

  const isClosed = request?.status === 'Closed'

  return (
    <section className="detail" aria-labelledby="detail-heading">
      <h2 id="detail-heading">Request {requestId}</h2>
      <button type="button" className="link" onClick={onClose}>Hide details</button>

      {loading && <p>Loading request…</p>}
      {!loading && loadError && (
        <p className="error" role="alert">
          {loadError} <button type="button" onClick={load}>Try again</button>
        </p>
      )}

      {!loading && request && (
        <>
          <dl>
            <dt>Member</dt><dd>{request.member_ref}</dd>
            <dt>Category</dt><dd>{request.category}</dd>
            <dt>Status</dt><dd><span className={`badge ${request.status.toLowerCase()}`}>{request.status}</span></dd>
            <dt>Owner</dt><dd>{request.owner_name ?? 'Unassigned'}</dd>
            <dt>Created</dt><dd>{formatDate(request.created_at)}</dd>
            <dt>Summary</dt><dd>{request.summary}</dd>
            {isClosed && (<><dt>Resolution note</dt><dd>{request.resolution_note}</dd></>)}
          </dl>

          {isClosed && <p className="note">This request is closed, so it is read-only.</p>}

          <form onSubmit={handleSaveOwner}>
            <label htmlFor="owner">Owner</label>
            <select
              id="owner"
              value={ownerChoice}
              disabled={isClosed || busy}
              onChange={(e) => setOwnerChoice(e.target.value)}
            >
              <option value="">Unassigned</option>
              {owners.map((o) => (
                <option key={o.owner_id} value={String(o.owner_id)}>{o.display_name}</option>
              ))}
            </select>
            <button type="submit" disabled={isClosed || busy}>Save owner</button>
            {ownersError && (
              <p className="error">
                Could not load staff list: {ownersError}{' '}
                <button type="button" onClick={onRetryOwners}>Try again</button>
              </p>
            )}
          </form>

          {!isClosed && (
            <form onSubmit={handleCloseRequest}>
              <label htmlFor="resolution_note">Resolution note</label>
              <textarea
                id="resolution_note"
                rows={3}
                maxLength={500}
                value={note}
                disabled={busy}
                placeholder="How was it resolved? Up to 500 characters"
                onChange={(e) => setNote(e.target.value)}
              />
              <button type="submit" disabled={busy}>Close request</button>
            </form>
          )}

          <div aria-live="polite">
            {actionError && <p className="error" role="alert">{actionError}</p>}
            {message && <p className="ok">{message}</p>}
          </div>
        </>
      )}
    </section>
  )
}
