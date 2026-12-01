// Opt-in stock Bootstrap-compatible renderer. This path, cv.experimentalNavigation.init
// and the five data-cv-experimental-* hooks are experimental, not stable theme APIs.
globalThis.cv = globalThis.cv || {};
(function (cv) {
    const TREE = '[data-cv-experimental-navigation="tree"]';
    const PANEL = "[data-cv-experimental-panel]";
    const TOGGLE = "[data-cv-experimental-toggle]";
    const initialized = new WeakMap();
    const failed = new WeakSet();

    function owned(tree, selector) {
        return [...tree.querySelectorAll(selector)].filter(element => element.closest(TREE) === tree);
    }

    function readable(tree) {
        for (const panel of owned(tree, PANEL)) {
            panel.classList.remove("collapse", "collapsing", "show");
            panel.style.removeProperty("height");
            // A library transition queued before failure may still restore `collapse`.
            // Keep the failed tree readable even after that callback, without subscribing
            // to library lifecycle events or modifying the shared adapter.
            if (failed.has(tree)) panel.style.display = "block";
        }
        for (const button of owned(tree, TOGGLE)) {
            button.hidden = true;
            button.setAttribute("aria-expanded", "true");
            const labels = initialized.get(button);
            if (labels) button.setAttribute("aria-label", labels.collapse);
        }
    }

    function fail(tree, error) {
        failed.add(tree);
        readable(tree);
        console.error("cv.experimentalNavigation: disclosure failed; showing all branches.", error);
    }

    function enhance(tree) {
        if (failed.has(tree)) return;
        const namespace = document.getElementById("cv-config")?.getAttribute("data-js-namespace") ?? "bootstrap";
        // Presence only: all UI-library calls belong to the existing shared adapter.
        if (typeof cv.adapters?.collapse?.toggle !== "function" || !globalThis[namespace]?.Collapse) {
            readable(tree);
            return;
        }
        try {
            const panels = owned(tree, PANEL);
            for (const button of owned(tree, TOGGLE)) {
                if (initialized.has(button)) continue;
                const targets = panels.filter(panel => panel.id === button.getAttribute("aria-controls"));
                const labels = JSON.parse(button.dataset.cvExperimentalToggle);
                if (targets.length !== 1 || typeof labels?.expand !== "string" || typeof labels?.collapse !== "string") {
                    throw new Error("Disclosure requires one panel in its tree and translated expand/collapse names.");
                }
                const panel = targets[0];
                let open = panel.dataset.cvExperimentalInitialOpen === "true";
                const update = () => {
                    button.setAttribute("aria-expanded", String(open));
                    button.setAttribute("aria-label", open ? labels.collapse : labels.expand);
                };
                // First paint has no library instance, toggle, transition or height animation.
                panel.classList.add("collapse");
                panel.classList.toggle("show", open);
                update();
                button.addEventListener("click", () => {
                    if (failed.has(tree)) return;
                    try {
                        const returnFocus = open && panel.contains(document.activeElement);
                        if (cv.adapters.collapse.toggle(panel) === true) {
                            // Accepted synchronously, before the browser paints the collapse.
                            // Refused toggles must not move focus, even temporarily.
                            if (returnFocus) button.focus();
                            open = !open;
                            update();
                        }
                    } catch (error) {
                        fail(tree, error);
                    }
                });
                initialized.set(button, labels);
                button.hidden = false;
            }
        } catch (error) {
            fail(tree, error);
        }
    }

    cv.experimentalNavigation = {
        init(root = document) {
            if (root.matches?.(TREE)) enhance(root);
            for (const tree of root.querySelectorAll(TREE)) enhance(tree);
        },
    };
    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", () => cv.experimentalNavigation.init(), {once: true});
    } else {
        cv.experimentalNavigation.init();
    }
})(globalThis.cv);
