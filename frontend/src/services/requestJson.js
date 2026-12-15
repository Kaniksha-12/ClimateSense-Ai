export const REQUEST_TIMEOUT_MS = 30000

// Keep pending connections and response bodies bounded, and release resources on navigation.
export async function requestJson(url, { signal, timeoutMs = REQUEST_TIMEOUT_MS, method = 'GET', body } = {}) {
  const controller = new AbortController()
  const abort = () => controller.abort()
  signal?.addEventListener('abort', abort, { once: true })
  if (signal?.aborted) controller.abort()
  const timeout = setTimeout(abort, timeoutMs)

  const init = { signal: controller.signal, method }
  if (body !== undefined) {
    init.headers = { 'Content-Type': 'application/json' }
    init.body = JSON.stringify(body)
  }

  try {
    const response = await fetch(url, init)
    if (!response.ok) throw new Error(`Request failed (${response.status})`)
    return await response.json()
  } finally {
    clearTimeout(timeout)
    signal?.removeEventListener('abort', abort)
  }
}
