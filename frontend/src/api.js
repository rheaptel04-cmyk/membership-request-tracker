// All calls to the backend go through this file.
// Paths start with /api; in development the Vite proxy (vite.config.js) forwards them to FastAPI.

// Friendly names for the fields FastAPI mentions in its 422 error messages.
const FIELD_NAMES = {
  member_ref: 'Member reference',
  category: 'Category',
  summary: 'Summary',
  owner_id: 'Owner',
  resolution_note: 'Resolution note',
  status: 'Status',
  priority: 'Priority',
}

// Turn FastAPI's error body into one sentence a person can read.
// - HTTPException errors (404, 409, unknown owner) have detail as a plain string.
// - Pydantic validation errors (422) have detail as a list of {loc, msg}.
function readableError(status, body) {
  const detail = body?.detail
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail) && detail.length > 0) {
    return detail
      .map((item) => {
        const field = item.loc?.[item.loc.length - 1]
        const name = FIELD_NAMES[field] || field
        return name ? `${name}: ${item.msg}` : item.msg
      })
      .join(' ')
  }
  if (status >= 500) {
    // When the backend is stopped, the Vite proxy answers with a 5xx error.
    return `The server is unavailable (HTTP ${status}). Check that the backend is running.`
  }
  return `The request failed (HTTP ${status}).`
}

// Send one request to the API and return the JSON body, or throw an Error with a readable message.
async function request(path, options = {}) {
  let response
  try {
    response = await fetch(path, {
      ...options,
      headers: options.body ? { 'Content-Type': 'application/json' } : undefined,
    })
  } catch {
    throw new Error('Could not reach the server. Check that the backend is running.')
  }
  const body = await response.json().catch(() => null)
  if (!response.ok) {
    throw new Error(readableError(response.status, body))
  }
  return body
}

export function getOwners() {
  return request('/api/owners')
}

// status is 'All', 'Open' or 'Closed'; priority is 'All', 'Normal' or 'Urgent'.
// All means: do not send that filter at all. Sending both means a request must match both.
export function getRequests(status, priority = 'All') {
  const params = new URLSearchParams()
  if (status !== 'All') params.set('status', status)
  if (priority !== 'All') params.set('priority', priority)
  const query = params.toString()
  return request(`/api/requests${query ? `?${query}` : ''}`)
}

export function getRequest(id) {
  return request(`/api/requests/${id}`)
}

export function createRequest(fields) {
  return request('/api/requests', { method: 'POST', body: JSON.stringify(fields) })
}

// ownerId is a number, or null for Unassigned.
export function setOwner(id, ownerId) {
  return request(`/api/requests/${id}/owner`, {
    method: 'PATCH',
    body: JSON.stringify({ owner_id: ownerId }),
  })
}

// priority is 'Normal' or 'Urgent'. Only Open requests can change (Closed answers 409).
export function setPriority(id, priority) {
  return request(`/api/requests/${id}/priority`, {
    method: 'PATCH',
    body: JSON.stringify({ priority }),
  })
}

export function closeRequest(id, resolutionNote) {
  return request(`/api/requests/${id}/close`, {
    method: 'POST',
    body: JSON.stringify({ resolution_note: resolutionNote }),
  })
}
