const BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

async function request(path, options = {}) {
  const res = await fetch(`${BASE_URL}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  })
  if (!res.ok) {
    const error = await res.json().catch(() => ({ detail: res.statusText }))
    throw new Error(error.detail || `Request failed: ${res.status}`)
  }
  return res.json()
}

export const checkHealth = () => request('/health')

export const runPipeline = (file, weeks = 8) => {
  const form = new FormData()
  form.append('file', file)
  return fetch(`${BASE_URL}/pipeline/run?weeks=${weeks}`, {
    method: 'POST',
    body: form,
  }).then(r => {
    if (!r.ok) throw new Error(`Pipeline start failed: ${r.status}`)
    return r.json()
  })
}

export const getPipelineStatus = (jobId) =>
  request(`/pipeline/status/${jobId}`)

export const getPipelineResult = (jobId) =>
  request(`/pipeline/result/${jobId}`)
