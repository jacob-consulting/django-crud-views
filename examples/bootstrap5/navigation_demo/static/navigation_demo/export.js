// Application-owned consumption of the same result already rendered by Django.
(() => {
    "use strict";

    function showExportCounts() {
        // The entire pane is readable without JS/Bootstrap. Enhancement only
        // collapses it on narrow screens; desktop CSS always exposes the tree.
        const toggle = document.querySelector("[data-navigation-demo-toggle]");
        if (toggle && window.bootstrap?.Collapse) {
            const sidebar = document.getElementById(toggle.getAttribute("aria-controls"));
            if (sidebar) {
                sidebar.classList.add("collapse");
                toggle.hidden = false;
            }
        }
        for (const explanation of document.querySelectorAll("[data-navigation-demo-export]")) {
            const source = document.getElementById(explanation.dataset.navigationDemoExport);
            const output = explanation.querySelector("[data-navigation-demo-count]");
            if (!source || !output) continue;

            const pending = JSON.parse(source.textContent);
            let count = 0;
            while (pending.length) {
                const node = pending.pop();
                count += 1;
                pending.push(...node.children);
            }
            output.textContent = String(count);
            explanation.hidden = false;
        }
    }

    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", showExportCounts, {once: true});
    } else {
        showExportCounts();
    }
})();
