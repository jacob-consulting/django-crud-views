import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { vi } from "vitest";

// Resolve via path, not `new URL(relative, base)` — in the jsdom test
// environment the global URL is jsdom's and rejects file-scheme resolution.
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../../..");
const JS_DIRS = new Map([
    ["crud_views", path.resolve(ROOT, "src/crud_views/static/crud_views/js")],
    ["experimental_navigation", path.resolve(ROOT, "src/crud_views_experimental/static/crud_views_experimental/navigation")],
    ["crud_views_object_detail", path.resolve(ROOT, "src/crud_views_object_detail/static/crud_views_object_detail/js")],
]);

// jsdom's window.location is unforgeable (cannot be spied on or replaced) and
// its navigation methods are no-ops. The shipped files always navigate via
// `globalThis.location.*`, so loadScript executes them against a Proxy (bound
// as both `window` and `globalThis`) whose `location` is this stub; everything
// else falls through to the real window.
export const nav = {
    assign: vi.fn(),
    href: "",
};

export function resetNav() {
    nav.assign = vi.fn();
    nav.href = "";
}

function testWindow() {
    return new Proxy(window, {
        get: (target, prop) => (prop === "location" ? nav : Reflect.get(target, prop)),
        set: (target, prop, value) => Reflect.set(target, prop, value),
    });
}

export async function loadScript(name, packageName = "crud_views") {
    const directory = JS_DIRS.get(packageName);
    if (!directory) throw new Error(`Unknown static package: ${packageName}`);
    const code = fs.readFileSync(path.join(directory, `${name}.js`), "utf-8");
    const win = testWindow();
    // Evaluates the package's own static JS inside the test window, as a <script> tag would.
    new Function("window", "globalThis", code)(win, win); // NOSONAR S1523
    // No shipped script queues its start-up on jQuery's ready any more (formset.js starts on
    // DOMContentLoaded / readyState), so wiring is complete when the evaluation returns. The
    // function stays async so callers keep awaiting it.
}
