export async function request(path, { method = 'GET', body, token, signal } = {}) {
  const headers = { Accept: 'application/json' }
  if (body) headers['Content-Type'] = 'application/json'
  if (token) headers.Authorization = 'Bearer ' + token

  let response
  try {
    response = await fetch('/api/' + path, {
      method, headers, body: JSON.stringify(body), signal,
    })
  } catch (error) {
    if (signal?.aborted) throw error
    throw new Error('Veza sa serverom nije dostupna. Pokušajte ponovo.')
  }
  const data = await response.json().catch(() => null)
  if (!response.ok || !data) {
    const error = new Error(data?.message || 'Server nije mogao da obradi zahtev.')
    error.status = response.status
    throw error
  }
  return data
}
