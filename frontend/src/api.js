async function request(path, options) {
  const response = await fetch(path, options);
  const body = await response.json().catch(() => null);
  if (!response.ok || body === null) {
    throw new Error(body?.error ?? "The server didn't respond as expected.");
  }
  return body;
}

export const getOptions = () => request("/api/options");
export const getBoundaries = (city) => request(`/api/boundaries/${city}`);
export const getRecommendations = (neighborhood, activities, signal) =>
  request("/api/recommend", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ neighborhood, activities }),
    signal,
  });
