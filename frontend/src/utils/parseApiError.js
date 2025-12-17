// src/utils/parseApiError.js
export default function parseApiError(error) {
  if (!error) return 'Unknown error';

  // axios error
  if (error.response) {
    const data = error.response.data;
    // common shape: { detail: "text" }
    if (typeof data === 'string') return data;
    if (data?.detail) return data.detail;
    // if data is an object with keys, stringify but keep short
    try {
      const s = JSON.stringify(data);
      return s.length > 300 ? s.slice(0, 300) + '...' : s;
    } catch {
      return String(data);
    }
  }

  // plain Error
  if (error.message) return error.message;

  return String(error);
}
