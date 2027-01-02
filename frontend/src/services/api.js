const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || "http://localhost:8000").replace(/\/$/, "");

export function getStoredToken() {
  return sessionStorage.getItem("recsys_access_token");
}

export function setStoredToken(token) {
  if (token) {
    sessionStorage.setItem("recsys_access_token", token);
  } else {
    sessionStorage.removeItem("recsys_access_token");
  }
}

export async function apiRequest(path, { method = "GET", body = null, auth = true } = {}) {
  const headers = { "Content-Type": "application/json" };
  if (auth) {
    const token = getStoredToken();
    if (token) {
      headers["Authorization"] = `Bearer ${token}`;
    }
  }

  const res = await fetch(`${API_BASE_URL}${path}`, {
    method,
    headers,
    body: body !== null ? JSON.stringify(body) : undefined,
  });

  const text = await res.text();
  let data = null;
  try {
    data = text ? JSON.parse(text) : null;
  } catch {
    data = { detail: text };
  }

  if (!res.ok) {
    const message = data?.detail || `Request failed (${res.status})`;
    const err = new Error(message);
    err.status = res.status;
    throw err;
  }
  return data;
}

export const api = {
  // Videos
  catalogPage: params => apiRequest("/api/videos?" + new URLSearchParams(params), {auth:false}),
  catalogStatus: () => apiRequest("/api/videos/catalog/status", {auth:false}),
  listVideos: (categoryId = null) =>
    apiRequest(categoryId ? `/api/videos?category_id=${categoryId}` : "/api/videos", { auth: false }),
  getVideo: (id) => apiRequest(`/api/videos/${id}`, { auth: false }),

  // Interactions
  recordInteraction: async (payload) => {
    const send = () =>
    apiRequest("/api/interactions", { method: "POST", body: payload });
    try { return await send(); } catch (err) {
      if (!payload.client_event_id || (err.status && err.status < 500)) throw err;
      await new Promise(resolve => setTimeout(resolve, 400));
      return send();
    }
  },
  getHistory: (limit = 50) => apiRequest(`/api/interactions/history?limit=${limit}`),

  // Recommendations
  getRecommendations: (controllerType = null, fixedGamma = null) => {
    const params = new URLSearchParams();
    if (controllerType) params.set("controller_type", controllerType);
    if (fixedGamma !== null && fixedGamma !== undefined) params.set("fixed_gamma", String(fixedGamma));
    const q = params.toString();
    return apiRequest(`/api/recommendations${q ? `?${q}` : ""}`);
  },
  nextRecommendations: (controllerType = null, fixedGamma = null) =>
    apiRequest("/api/recommendations/next", {
      method: "POST",
      body: { controller_type: controllerType, fixed_gamma: fixedGamma },
    }),

  // Profile
  getProfile: () => apiRequest("/api/users/profile"),

  // Researcher Dashboard
  getResearcherSignals: () => apiRequest("/api/researcher/user-signals"),
  getResearcherController: (controllerType = null, fixedGamma = null) => {
    const params = new URLSearchParams();
    if (controllerType) params.set("controller_type", controllerType);
    if (fixedGamma !== null && fixedGamma !== undefined) params.set("fixed_gamma", String(fixedGamma));
    const q = params.toString();
    return apiRequest(`/api/researcher/controller${q ? `?${q}` : ""}`);
  },
  getResearcherExplanations: (controllerType = null, fixedGamma = null) => {
    const params = new URLSearchParams();
    if (controllerType) params.set("controller_type", controllerType);
    if (fixedGamma !== null && fixedGamma !== undefined) params.set("fixed_gamma", String(fixedGamma));
    const q = params.toString();
    return apiRequest(`/api/researcher/explanations${q ? `?${q}` : ""}`);
  },
  getResearcherComparison: () => apiRequest("/api/researcher/comparison"),
  getValidationSummary: () => apiRequest("/api/researcher/validation-summary", { auth: false }),
};
