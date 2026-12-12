import { useCallback, useEffect, useState } from 'react'
import { getOwners, getRequests } from './api.js'
import RequestForm from './components/RequestForm.jsx'
import RequestList from './components/RequestList.jsx'
import RequestDetail from './components/RequestDetail.jsx'

// The whole page. App holds the state that several parts share:
// - statusFilter: All, Open or Closed (kept when the list refreshes)
// - priorityFilter: All, Normal or Urgent (combines with statusFilter)
// - requests: the list rows, fetched from GET /api/requests
// - selectedId: which request the detail view shows
// - owners: the staff list for the owner dropdown, fetched once from GET /api/owners
export default function App() {
  const [statusFilter, setStatusFilter] = useState('All')
  const [priorityFilter, setPriorityFilter] = useState('All')
  const [requests, setRequests] = useState([])
  const [listLoading, setListLoading] = useState(true)
  const [listError, setListError] = useState('')
  const [selectedId, setSelectedId] = useState(null)
  const [owners, setOwners] = useState([])
  const [ownersError, setOwnersError] = useState('')

  // Fetch the list again from the API, using the current filters.
  const loadRequests = useCallback(async () => {
    setListLoading(true)
    setListError('')
    try {
      setRequests(await getRequests(statusFilter, priorityFilter))
    } catch (err) {
      setListError(err.message)
    } finally {
      setListLoading(false)
    }
  }, [statusFilter, priorityFilter])

  // Runs on first load and every time a filter changes.
  useEffect(() => {
    loadRequests()
  }, [loadRequests])

  function loadOwners() {
    setOwnersError('')
    getOwners().then(setOwners, (err) => setOwnersError(err.message))
  }

  // Runs once on first load.
  useEffect(loadOwners, [])

  // After a new request is saved: refresh the list and show the new request in the detail view.
  function handleCreated(saved) {
    loadRequests()
    setSelectedId(saved.request_id)
  }

  return (
    <main>
      <h1>Membership Request Tracker</h1>
      <p className="note">Practice app with fictional members and staff.</p>

      <RequestForm onCreated={handleCreated} />

      <RequestList
        statusFilter={statusFilter}
        onStatusFilterChange={setStatusFilter}
        priorityFilter={priorityFilter}
        onPriorityFilterChange={setPriorityFilter}
        requests={requests}
        loading={listLoading}
        error={listError}
        onRetry={loadRequests}
        selectedId={selectedId}
        onSelect={setSelectedId}
      />

      {selectedId !== null && (
        <RequestDetail
          key={selectedId}
          requestId={selectedId}
          owners={owners}
          ownersError={ownersError}
          onRetryOwners={loadOwners}
          onChanged={loadRequests}
          onClose={() => setSelectedId(null)}
        />
      )}
    </main>
  )
}
