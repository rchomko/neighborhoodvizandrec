import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import App, { shade } from "./App.jsx";

const square = (name, x) => ({
  type: "Feature",
  properties: { name },
  geometry: { type: "MultiPolygon", coordinates: [[[[x, 0], [x + 1, 0], [x + 1, 1], [x, 1], [x, 0]]]] },
});
const city = (...names) => ({ type: "FeatureCollection", features: names.map(square) });
const row = { category: "Parks", source_share: 0.1, target_share: 0.2, target_count: 4 };

const responses = {
  "/api/options": { neighborhoods: ["Loop", "Wicker Park"], activities: ["Bars", "Parks"] },
  "/api/boundaries/chicago": city("Loop", "Wicker Park"),
  "/api/boundaries/washingtondc": city("Adams Morgan", "Berkley"),
  "/api/recommend": {
    scores: { "Adams Morgan": 0.9, Berkley: 0.4 },
    matches: [
      { neighborhood: "Adams Morgan", similarity: 0.9, place_count: 300, low_data: false, shared: [row] },
      { neighborhood: "Berkley", similarity: 0.4, place_count: 21, low_data: true, shared: [row] },
    ],
  },
};

beforeEach(() => {
  vi.stubGlobal("fetch", vi.fn(async (path) => ({ ok: true, json: async () => responses[path] })));
});
afterEach(cleanup);

const lastRequest = () => JSON.parse(fetch.mock.calls.filter(([path]) => path === "/api/recommend").at(-1)[1].body);

test("shows the matches and flags the one with little data", async () => {
  render(<App />);
  expect(await screen.findByRole("heading", { name: "Adams Morgan" })).toBeTruthy();
  expect(screen.getByText(/only 21 places/)).toBeTruthy();
});

test("sends the chosen neighborhood and activity", async () => {
  render(<App />);
  fireEvent.change(await screen.findByLabelText("Chicago neighborhood"), { target: { value: "Loop" } });
  fireEvent.change(screen.getByLabelText(/What matters most/), { target: { value: "Parks" } });
  expect(await screen.findByRole("button", { name: "Remove Parks" })).toBeTruthy();
  expect(lastRequest()).toEqual({ neighborhood: "Loop", activities: ["Parks"] });
});

test("shows the server's error message", async () => {
  fetch.mockImplementation(async () => ({ ok: false, json: async () => ({ error: "No data" }) }));
  render(<App />);
  expect((await screen.findByRole("alert")).textContent).toContain("No data");
});

test("shades run from lightest to darkest", () => {
  const scores = { a: 0.2, b: 0.8 };
  expect(shade(0.2, scores)).toBe("var(--ramp-1)");
  expect(shade(0.8, scores)).toBe("var(--ramp-6)");
});
