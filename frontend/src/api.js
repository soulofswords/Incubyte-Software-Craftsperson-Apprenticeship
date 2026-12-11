const TOKEN_KEY = "tickets.token";

export const getToken = () => localStorage.getItem(TOKEN_KEY);
export const setToken = (token) => localStorage.setItem(TOKEN_KEY, token);
export const clearToken = () => localStorage.removeItem(TOKEN_KEY);

export class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.status = status;
  }
}

export async function api(path, { method = "GET", body } = {}) {
  const headers = { "Content-Type": "application/json" };
  const token = getToken();
  if (token) headers.Authorization = `Bearer ${token}`;

  const response = await fetch(`/api${path}`, {
    method,
    headers,
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  if (response.status === 204) return null;

  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    const validationErrors = Array.isArray(data.detail)
      ? data.detail.map(({ loc, msg }) => `${loc.at(-1)}: ${msg}`).join(". ")
      : "";
    const message = typeof data.detail === "string" ? data.detail : validationErrors || "Something went wrong";
    throw new ApiError(message, response.status);
  }
  return data;
}
