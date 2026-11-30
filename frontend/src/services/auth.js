import { apiRequest, setStoredToken } from "./api";

export async function registerUser({ username, email, password }) {
  const data = await apiRequest("/api/auth/register", {
    method: "POST",
    body: { username, email, password },
    auth: false,
  });
  setStoredToken(data.access_token);
  return data.user;
}

export async function loginUser({ email, password }) {
  const data = await apiRequest("/api/auth/login", {
    method: "POST",
    body: { email, password },
    auth: false,
  });
  setStoredToken(data.access_token);
  return data.user;
}

export async function fetchCurrentUser() {
  return apiRequest("/api/auth/me");
}

export function logoutUser() {
  setStoredToken(null);
}
