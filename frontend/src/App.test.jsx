// Frontend regression check for the Stage 6 bug: "the list does not refresh after closing a
// request". Backend tests cannot catch this, because the API and database were correct; the
// problem was that the page never asked for the list again.
//
// Run with:  cd frontend && npm test
//
// The test renders the real App in a simulated browser page (jsdom) and replaces fetch with a
// tiny fake API that keeps two requests in memory, so no backend is needed.
import { afterEach, expect, test, vi } from 'vitest'
import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import App from './App.jsx'

const OWNERS = [{ owner_id: 1, display_name: 'Alex Patel' }]

function makeFakeApi() {
  const rows = [
    { request_id: 2, member_ref: 'M101', category: 'Membership question', summary: 'Renewal date',
      status: 'Open', priority: 'Urgent', owner_id: null, owner_name: null, resolution_note: null,
      created_at: '2026-11-02T09:00:00Z' },
    { request_id: 1, member_ref: 'M100', category: 'Contact update', summary: 'New address',
      status: 'Open', priority: 'Normal', owner_id: 1, owner_name: 'Alex Patel', resolution_note: null,
      created_at: '2026-11-01T09:00:00Z' },
  ]
  const calls = []
  const urls = []
  const reply = (status, body) => Promise.resolve(new Response(JSON.stringify(body), { status }))

  const fetch = vi.fn((url, options = {}) => {
    const method = options.method || 'GET'
    const { pathname, searchParams } = new URL(url, 'http://localhost')
    calls.push(`${method} ${pathname}`)
    urls.push(url)
    if (method === 'GET' && pathname === '/api/owners') return reply(200, OWNERS)
    if (method === 'GET' && pathname === '/api/requests') {
      const status = searchParams.get('status')
      const priority = searchParams.get('priority')
      return reply(200, rows.filter((r) => (!status || r.status === status) && (!priority || r.priority === priority)))
    }
    const match = pathname.match(/^\/api\/requests\/(\d+)(\/close)?$/)
    const row = match && rows.find((r) => r.request_id === Number(match[1]))
    if (method === 'GET' && row && !match[2]) return reply(200, row)
    if (method === 'POST' && row && match[2]) {
      row.status = 'Closed'
      row.resolution_note = JSON.parse(options.body).resolution_note
      return reply(200, row)
    }
    return reply(404, { detail: 'Not found' })
  })
  return { fetch, calls, urls }
}

afterEach(() => {
  cleanup()
  vi.unstubAllGlobals()
})

// The "Status" cell of one row in the request list.
function listStatus(requestId) {
  const button = screen.getByRole('button', { name: `View request ${requestId}` })
  const row = button.closest('tr')
  return within(row).getAllByRole('cell')[3].textContent
}

test('closing a request refreshes the list so the row shows Closed', async () => {
  const api = makeFakeApi()
  vi.stubGlobal('fetch', api.fetch)
  render(<App />)

  // The list loads with request 1 Open.
  await screen.findByRole('button', { name: 'View request 1' })
  expect(listStatus(1)).toBe('Open')

  // Open the detail view and close request 1 with a note.
  fireEvent.click(screen.getByRole('button', { name: 'View request 1' }))
  const note = await screen.findByLabelText('Resolution note')
  fireEvent.change(note, { target: { value: 'Address updated by phone' } })
  const callsBeforeClose = api.calls.length
  fireEvent.click(screen.getByRole('button', { name: 'Close request' }))
  await screen.findByText('Request closed.')

  // The page must ask the API for the list again after the close...
  await waitFor(() => {
    expect(api.calls.slice(callsBeforeClose)).toContain('GET /api/requests')
  })
  // ...and the list row must now say Closed, without a page reload.
  await waitFor(() => expect(listStatus(1)).toBe('Closed'))
})

// Stage 7: the priority filter combines with the status filter in one API call.
test('status and priority filters are sent together and narrow the list', async () => {
  const api = makeFakeApi()
  vi.stubGlobal('fetch', api.fetch)
  render(<App />)
  await screen.findByRole('button', { name: 'View request 1' })

  fireEvent.change(screen.getByLabelText('Show'), { target: { value: 'Open' } })
  fireEvent.change(screen.getByLabelText('Priority', { selector: '#priority-filter' }), { target: { value: 'Urgent' } })

  await waitFor(() => expect(api.urls.at(-1)).toBe('/api/requests?status=Open&priority=Urgent'))
  // Only request 2 is both Open and Urgent.
  await waitFor(() => expect(screen.queryByRole('button', { name: 'View request 1' })).toBeNull())
  expect(screen.getByRole('button', { name: 'View request 2' })).toBeTruthy()
})
