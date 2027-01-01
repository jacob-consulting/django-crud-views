(() => {
    const article = document.querySelector('[itemprop="articleBody"]');
    if (!article?.querySelector(".crud-anatomy")) return;

    // Prepare everything off the page. A changed or incomplete guide stays readable in full.
    const guide = article.cloneNode(true);
    const views = [
        ["page-anatomy", 1, 8],
        ["list-view", 2, 6],
        ["card-list", 1, 4],
        ["object-detail", 1, 5],
        ["form-view", 2, 5],
    ];
    const headings = [...guide.querySelectorAll("h2")];
    const sections = guide.querySelectorAll(".crud-anatomy");
    if (headings.length !== views.length || sections.length !== views.length) return;

    function element(tag, className = "", text = "") {
        const node = document.createElement(tag);
        node.className = className;
        node.textContent = text;
        return node;
    }

    function button(className, text) {
        const control = element("button", className, text);
        control.type = "button";
        return control;
    }

    function enhance(section, id, shots, count) {
        const title = section.querySelector(":scope > .admonition-title");
        const images = section.querySelectorAll(".shot > a > img");
        const pins = section.querySelectorAll(".shot > span.pin");
        const table = section.querySelector(":scope > .wy-table-responsive, :scope > table");
        const labels = section.querySelectorAll("thead th");
        const rows = [...section.querySelectorAll("tbody tr")];
        if (!title || !table || labels.length !== 6 || rows.length !== count) return false;
        if (images.length !== shots || section.querySelectorAll(".shot").length !== shots) return false;
        if (pins.length !== count || section.querySelectorAll(".pin").length !== count) return false;

        for (const [i, row] of rows.entries()) {
            const number = String(i + 1);
            if (row.cells.length !== 6 || [...row.cells].some(cell => !cell.textContent.trim())) return false;
            if (pins[i].textContent !== number || row.cells[0].textContent.normalize("NFKC") !== number) return false;
            if (!row.cells[1].querySelector("a")?.getAttribute("href")?.trim()) return false;
        }

        const layout = element("div", "anatomy-layout");
        const visual = element("div", "anatomy-visual");
        const scene = element("div", "anatomy-scene");
        const key = element("div", "anatomy-key");
        const choices = element("div", "anatomy-choices");
        key.append(element("p", "anatomy-label", "Select a number or a name"), choices);
        const details = element("details");
        details.append(element("summary", "", "Full table"));
        table.before(details);
        details.append(table);
        section.prepend(layout);
        layout.append(visual, key);
        visual.append(title, scene);
        while (layout.nextElementSibling !== details) scene.append(layout.nextElementSibling);

        scene.tabIndex = 0;
        scene.id = id + "-screenshots";
        scene.setAttribute("role", "region");
        scene.setAttribute("aria-label", title.textContent);
        const tools = element("span", "anatomy-tools");
        const numbers = button("anatomy-numbers", "Hide numbers");
        const enlarge = button("anatomy-enlarge", "Enlarge screenshot");
        numbers.setAttribute("aria-controls", scene.id);
        enlarge.setAttribute("aria-controls", scene.id);
        enlarge.setAttribute("aria-expanded", "false");
        tools.append(numbers, enlarge);
        title.append(tools);

        function toggleNumbers() {
            const hidden = scene.classList.toggle("without-numbers");
            numbers.textContent = hidden ? "Show numbers" : "Hide numbers";
        }

        const centerInScene = {block: "center", inline: "center", container: "nearest"};

        function toggleEnlargement() {
            const enlarged = layout.classList.toggle("enlarged");
            enlarge.textContent = enlarged ? "Restore size" : "Enlarge screenshot";
            enlarge.setAttribute("aria-expanded", enlarged);
            const selected = scene.querySelector('[aria-pressed="true"]');
            selected.scrollIntoView(centerInScene);
            if (!enlarged) enlarge.focus();
        }

        numbers.addEventListener("click", toggleNumbers);
        enlarge.addEventListener("click", toggleEnlargement);

        function selectComponent(index) {
            if (scene.classList.contains("without-numbers")) toggleNumbers();
            components.forEach(({pin, choice, note}, i) => {
                pin.setAttribute("aria-pressed", i === index);
                choice.setAttribute("aria-expanded", i === index);
                note.hidden = i !== index;
            });
        }

        const components = rows.map((row, i) => {
            const link = row.cells[1].querySelector("a");
            const pin = button("pin", pins[i].textContent);
            pin.style.cssText = pins[i].style.cssText;
            pin.setAttribute("aria-label", `${pin.textContent} · ${link.textContent}`);
            pin.addEventListener("focus", () => {
                if (pin.matches(":focus-visible")) pin.scrollIntoView({block: "nearest", inline: "nearest"});
            });
            pins[i].replaceWith(pin);

            const choice = button("anatomy-choice", link.textContent);
            choice.dataset.number = pin.textContent;
            choices.append(choice);
            const note = element("div", "anatomy-note");
            note.id = `${id}-component-${pin.textContent}`;
            note.append(link.cloneNode(true));
            for (let j = 2; j < row.cells.length; j++) {
                const line = element("p");
                const cell = row.cells[j].cloneNode(true);
                line.append(element("strong", "", labels[j].textContent), " ", ...cell.childNodes);
                note.append(line);
            }
            key.append(note);
            for (const control of [pin, choice]) {
                control.setAttribute("aria-controls", note.id);
                control.addEventListener("click", () => {
                    selectComponent(i);
                    const scrolls = scene.scrollWidth > scene.clientWidth || scene.scrollHeight > scene.clientHeight;
                    if (control === choice && scrolls) pin.scrollIntoView(centerInScene);
                    note.firstElementChild.scrollIntoView({block: "nearest"});
                    // On short screens the note and the focused marker may not fit together.
                    if (control.matches(":focus-visible")) {
                        control.scrollIntoView({block: "nearest", inline: "nearest"});
                    }
                });
            }
            return {pin, choice, note};
        });
        selectComponent(0);
        return true;
    }

    const nav = element("nav", "anatomy-nav");
    nav.setAttribute("aria-label", "CRUD examples");
    for (const [i, [id, shots, count]] of views.entries()) {
        const heading = headings[i];
        if (heading.id !== id || heading.nextElementSibling !== sections[i]) return;
        if (!enhance(sections[i], id, shots, count)) return;
        heading.tabIndex = -1;
        const link = element("a", "", heading.textContent);
        link.href = "#" + id;
        link.prepend(element("span", "", `0${i + 1}`));
        nav.append(link);
    }
    headings[0].before(nav);
    const pager = element("nav", "anatomy-pager");
    pager.setAttribute("aria-label", "Adjacent examples");
    guide.append(pager);

    function showView(hash) {
        const current = Math.max(0, headings.findIndex(heading => hash === "#" + heading.id));
        headings.forEach((heading, i) => {
            heading.hidden = sections[i].hidden = i !== current;
            nav.children[i].setAttribute("aria-current", i === current ? "location" : "false");
        });
        pager.replaceChildren();
        const adjacent = [["Previous", "prev", headings[current - 1]], ["Next", "next", headings[current + 1]]];
        for (const [label, rel, target] of adjacent) {
            if (!target) continue;
            const link = element("a", "", `${label} · ${target.textContent}`);
            link.rel = rel;
            link.href = "#" + target.id;
            pager.append(link);
        }
        // A fast keyboard user may already be inside the newly revealed example on hashchange.
        if (guide.isConnected && !sections[current].contains(document.activeElement)) {
            headings[current].focus({preventScroll: true});
            nav.scrollIntoView({block: "start"});
        }
    }

    // Reveal the target before the browser follows the fragment. Leave modified clicks alone.
    nav.addEventListener("click", event => {
        const link = event.target.closest("a");
        if (link && !event.ctrlKey && !event.metaKey && !event.shiftKey && !event.altKey) showView(link.hash);
    });
    showView(location.hash);
    article.replaceWith(guide);
    window.addEventListener("hashchange", () => showView(location.hash));
})();
