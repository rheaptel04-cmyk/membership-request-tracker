const FILTERS = ['All', 'Open', 'Closed']
const PRIORITY_FILTERS = ['All', 'Normal', 'Urgent']

// Shows "2026-11-06T09:00:00Z" as a short local date and time.
export function formatDate(iso) {
  return new Date(iso).toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' })
}

// The request list with its status and priority filters (both apply together). It only displays what App gives it;
// clicking "View" tells App which request to show in the detail view.
export default function RequestList({
  statusFilter,
  onStatusFilterChange,
  priorityFilter,
  onPriorityFilterChange,
  requests,
  loading,
  error,
  onRetry,
  selectedId,
  onSelect,
}) {
  return (
    <section>
      <h2>Requests</h2>
      <label htmlFor="status-filter">Show</label>
      <select id="status-filter" value={statusFilter} onChange={(e) => onStatusFilterChange(e.target.value)}>
        {FILTERS.map((f) => (
          <option key={f} value={f}>{f}</option>
        ))}
      </select>
      <label htmlFor="priority-filter">Priority</label>
      <select id="priority-filter" value={priorityFilter} onChange={(e) => onPriorityFilterChange(e.target.value)}>
        {PRIORITY_FILTERS.map((f) => (
          <option key={f} value={f}>{f}</option>
        ))}
      </select>

      <div aria-live="polite">
        {loading && <p>Loading requests…</p>}
        {!loading && error && (
          <p className="error" role="alert">
            {error} <button type="button" onClick={onRetry}>Try again</button>
          </p>
        )}
        {!loading && !error && requests.length === 0 && <p>No requests match this filter.</p>}
      </div>

      {!loading && !error && requests.length > 0 && (
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Member</th>
              <th>Category</th>
              <th>Status</th>
              <th>Priority</th>
              <th>Owner</th>
              <th>Created</th>
              <th><span className="visually-hidden">Action</span></th>
            </tr>
          </thead>
          <tbody>
            {requests.map((r) => (
              <tr key={r.request_id} className={r.request_id === selectedId ? 'selected' : undefined}>
                <td>{r.request_id}</td>
                <td>{r.member_ref}</td>
                <td>{r.category}</td>
                <td><span className={`badge ${r.status.toLowerCase()}`}>{r.status}</span></td>
                <td><span className={`badge ${r.priority.toLowerCase()}`}>{r.priority}</span></td>
                <td>{r.owner_name ?? 'Unassigned'}</td>
                <td>{formatDate(r.created_at)}</td>
                <td>
                  <button type="button" onClick={() => onSelect(r.request_id)} aria-label={`View request ${r.request_id}`}>
                    View
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </section>
  )
}
