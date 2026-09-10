const API_BASE = '/api';

export async function checkHealth() {
  const res = await fetch(`${API_BASE}/health`);
  if (!res.ok) throw new Error('Health check failed');
  return res.json();
}

export async function getPublicKey() {
  const res = await fetch(`${API_BASE}/public-key`);
  if (!res.ok) throw new Error('Failed to retrieve public key');
  return res.json();
}

export async function getDemoSamples() {
  const res = await fetch(`${API_BASE}/demo-samples`);
  if (!res.ok) throw new Error('Failed to load demo samples');
  return res.json();
}

export async function fetchSampleBlob(filename) {
  const res = await fetch(`${API_BASE}/demo-samples/${filename}`);
  if (!res.ok) throw new Error(`Failed to fetch demo sample file: ${filename}`);
  return res.blob();
}

export async function submitTest(formData) {
  const res = await fetch(`${API_BASE}/tests`, {
    method: 'POST',
    body: formData,
  });

  const data = await res.json();
  if (!res.ok) {
    const errorMsg = data.detail || 'Failed to process test image';
    throw new Error(errorMsg);
  }
  return data;
}

export async function listTests(params = {}) {
  const query = new URLSearchParams();
  if (params.classification && params.classification !== 'all') {
    query.set('classification', params.classification);
  }
  if (params.operator_id) {
    query.set('operator_id', params.operator_id);
  }
  if (params.start_date) {
    query.set('start_date', params.start_date);
  }
  if (params.end_date) {
    query.set('end_date', params.end_date);
  }
  if (params.search) {
    query.set('search', params.search);
  }
  if (params.limit) {
    query.set('limit', params.limit);
  }

  const url = `${API_BASE}/tests${query.toString() ? `?${query.toString()}` : ''}`;
  const res = await fetch(url);
  if (!res.ok) throw new Error('Failed to fetch test records');
  return res.json();
}

export async function getTestDetail(testId) {
  const res = await fetch(`${API_BASE}/tests/${testId}`);
  if (!res.ok) throw new Error('Failed to fetch test detail');
  return res.json();
}

export async function verifyTestSignature(testId) {
  const res = await fetch(`${API_BASE}/tests/${testId}/verify`);
  if (!res.ok) throw new Error('Failed to verify test record');
  return res.json();
}
