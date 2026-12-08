// All calls to the backend go through this file.
// Paths start with /api; in development the Vite proxy (vite.config.js) forwards them to FastAPI.

export async function getHealth() {
  let response
  try {
    response = await fetch('/api/health')
  } catch {
    throw new Error('Could not reach the server. Check that the backend is running.')
  }
  if (!response.ok) {
    // When the backend is stopped, the Vite proxy answers with a 5xx error instead.
    throw new Error(`The server is unavailable (HTTP ${response.status}). Check that the backend is running.`)
  }
  return response.json()
}
