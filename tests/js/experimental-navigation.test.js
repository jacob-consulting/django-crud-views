import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { loadScript } from "./helpers/load.js";

const wrapperSelector = '[data-cv-experimental-navigation="tree"]';
const panelSelector = "[data-cv-experimental-panel]";
const toggleSelector = "[data-cv-experimental-toggle]";

function treeFixture(id = "one") {
    const tree = document.createElement("nav");
    tree.id = id;
    tree.dataset.cvExperimentalNavigation = "tree";
    tree.innerHTML = `<ul><li data-cv-experimental-node="root">
        <button type="button" hidden aria-controls="${id}-root" aria-expanded="true">Root toggle</button>
        <a href="#root">Root</a>
        <ul id="${id}-root" data-cv-experimental-panel data-cv-experimental-initial-open="true">
            <li data-cv-experimental-node="path">
                <button type="button" hidden aria-controls="${id}-path" aria-expanded="true">Path toggle</button>
                <a href="#path">Path</a>
                <ul id="${id}-path" data-cv-experimental-panel data-cv-experimental-initial-open="true">
                    <li><a href="#current" aria-current="true">Current</a></li>
                </ul>
            </li>
            <li data-cv-experimental-node="other">
                <button type="button" hidden aria-controls="${id}-other" aria-expanded="true">Other toggle</button>
                <a href="#other">Other</a>
                <ul id="${id}-other" data-cv-experimental-panel data-cv-experimental-initial-open="false">
                    <li><a href="#unrelated">Unrelated</a></li>
                </ul>
            </li>
        </ul>
    </li></ul>`;
    for (const button of tree.querySelectorAll("button")) {
        const label = button.previousElementSibling?.textContent || button.textContent;
        button.dataset.cvExperimentalToggle = JSON.stringify({expand: `Expand ${label}`, collapse: `Collapse ${label}`});
        button.setAttribute("aria-label", `Collapse ${label}`);
    }
    document.body.append(tree);
    return tree;
}

function control(tree, name) {
    return tree.querySelector(`[aria-controls="${tree.id}-${name}"]`);
}

function panel(tree, name) {
    return tree.querySelector(`#${tree.id}-${name}`);
}

function assertReadable(tree) {
    for (const element of tree.querySelectorAll(panelSelector)) {
        expect(element.classList.contains("collapse")).toBe(false);
        expect(element.classList.contains("collapsing")).toBe(false);
        expect(element.hidden).toBe(false);
        expect(element.style.height).toBe("");
    }
    for (const button of tree.querySelectorAll(toggleSelector)) {
        expect(button.hidden).toBe(true);
        expect(button.getAttribute("aria-expanded")).toBe("true");
    }
    expect(tree.querySelectorAll("a")).toHaveLength(5);
}

describe("experimental tree navigation", () => {
    let tree, toggle, library;

    beforeEach(() => {
        document.body.innerHTML = "";
        delete window.cv;
        tree = treeFixture();
        // Model the adapter's public boolean contract, without UI-library internals.
        toggle = vi.fn(element => {
            if (element.classList.contains("collapsing")) return false;
            element.classList.toggle("show");
            return true;
        });
        library = {Collapse: {getOrCreateInstance: vi.fn()}};
        vi.stubGlobal("bootstrap", library);
        window.cv = {adapters: {collapse: {toggle}}};
        vi.spyOn(document, "readyState", "get").mockReturnValue("complete");
    });

    afterEach(() => {
        vi.restoreAllMocks();
        vi.unstubAllGlobals();
        delete window.cv;
    });

    it("initializes root and current path synchronously without adapter calls", async () => {
        await loadScript("tree", "experimental_navigation");
        expect(control(tree, "root").hidden).toBe(false);
        expect(panel(tree, "root").className).toBe("collapse show");
        expect(panel(tree, "path").className).toBe("collapse show");
        expect(panel(tree, "other").className).toBe("collapse");
        expect(control(tree, "other").getAttribute("aria-expanded")).toBe("false");
        expect(control(tree, "other").getAttribute("aria-label")).toBe("Expand Other toggle");
        expect(tree.querySelectorAll("a")).toHaveLength(5);
        expect(tree.querySelector(".collapsing, [style], [data-bs-toggle], [data-bs-target]")).toBeNull();
        expect(toggle).not.toHaveBeenCalled();
        expect(library.Collapse.getOrCreateInstance).not.toHaveBeenCalled();
        expect(typeof window.cv.experimentalNavigation.init).toBe("function");
    });

    it("accepts open and close and preserves state during a refused transition", async () => {
        await loadScript("tree", "experimental_navigation");
        const button = control(tree, "other"), target = panel(tree, "other");
        button.click();
        expect(toggle).toHaveBeenLastCalledWith(target);
        expect(button.getAttribute("aria-expanded")).toBe("true");
        expect(button.getAttribute("aria-label")).toBe("Collapse Other toggle");
        target.classList.add("collapsing");
        button.click();
        expect(button.getAttribute("aria-expanded")).toBe("true");
        expect(button.getAttribute("aria-label")).toBe("Collapse Other toggle");
        target.classList.remove("collapsing");
        button.click();
        expect(button.getAttribute("aria-expanded")).toBe("false");
        expect(button.getAttribute("aria-label")).toBe("Expand Other toggle");
        expect(toggle).toHaveBeenCalledTimes(3);
    });

    it("reinitializes without resetting choices or adding duplicate listeners", async () => {
        await loadScript("tree", "experimental_navigation");
        const button = control(tree, "other");
        button.click();
        window.cv.experimentalNavigation.init();
        window.cv.experimentalNavigation.init(tree);
        expect(button.getAttribute("aria-expanded")).toBe("true");
        button.click();
        expect(toggle).toHaveBeenCalledTimes(2);
        expect(button.getAttribute("aria-expanded")).toBe("false");
        const second = treeFixture("two");
        window.cv.experimentalNavigation.init(second);
        expect(control(second, "root").hidden).toBe(false);
    });

    it("waits for DOMContentLoaded when loaded before markup", async () => {
        vi.spyOn(document, "readyState", "get").mockReturnValue("loading");
        await loadScript("tree", "experimental_navigation");
        assertReadable(tree);
        document.dispatchEvent(new Event("DOMContentLoaded"));
        expect(control(tree, "root").hidden).toBe(false);
        control(tree, "root").click();
        document.dispatchEvent(new Event("DOMContentLoaded"));
        expect(control(tree, "root").getAttribute("aria-expanded")).toBe("false");
    });

    it.each(["adapter", "toggle", "library", "Collapse"])("keeps readable markup without %s", async missing => {
        if (missing === "adapter") delete window.cv.adapters;
        if (missing === "toggle") delete window.cv.adapters.collapse.toggle;
        if (missing === "library") delete window.bootstrap;
        if (missing === "Collapse") delete library.Collapse;
        await loadScript("tree", "experimental_navigation");
        assertReadable(tree);
        expect(toggle).not.toHaveBeenCalled();
    });

    it("uses the configured namespace independently of the HTML data prefix", async () => {
        delete window.bootstrap;
        vi.stubGlobal("tabler", library);
        document.body.insertAdjacentHTML("beforeend", '<div id="cv-config" data-js-namespace="tabler" data-data-prefix="different"></div>');
        await loadScript("tree", "experimental_navigation");
        expect(control(tree, "root").hidden).toBe(false);
        control(tree, "root").click();
        expect(toggle).toHaveBeenCalledExactlyOnceWith(panel(tree, "root"));
        expect(library.Collapse.getOrCreateInstance).not.toHaveBeenCalled();
    });

    it("does not enhance top navigation or controls outside experimental trees", async () => {
        const top = treeFixture("top");
        top.dataset.cvExperimentalNavigation = "top";
        const outside = document.createElement("button");
        outside.dataset.cvExperimentalToggle = "{}";
        outside.hidden = true;
        document.body.append(outside);
        await loadScript("tree", "experimental_navigation");
        assertReadable(top);
        expect(outside.hidden).toBe(true);
        expect(document.querySelectorAll(wrapperSelector)).toHaveLength(1);
    });

    it("never invokes network APIs during initialization or disclosure", async () => {
        const network = ["fetch", "XMLHttpRequest", "WebSocket", "EventSource"].map(name => {
            const fn = vi.fn();
            vi.stubGlobal(name, fn);
            return fn;
        });
        const beacon = vi.fn();
        vi.stubGlobal("navigator", {sendBeacon: beacon});
        await loadScript("tree", "experimental_navigation");
        for (const button of tree.querySelectorAll(toggleSelector)) { button.click(); button.click(); }
        for (const fn of [...network, beacon]) expect(fn).not.toHaveBeenCalled();
        expect(toggle).toHaveBeenCalledTimes(6);
    });

    it("returns descendant focus to the control only for an accepted collapse", async () => {
        await loadScript("tree", "experimental_navigation");
        const button = control(tree, "path"), target = panel(tree, "path");
        const link = target.querySelector("a");
        link.focus();
        target.classList.add("collapsing");
        button.click();
        expect(document.activeElement).toBe(link);
        expect(button.getAttribute("aria-expanded")).toBe("true");
        target.classList.remove("collapsing");
        button.click();
        expect(document.activeElement).toBe(button);
        expect(button.getAttribute("aria-expanded")).toBe("false");
        // Opening and collapsing a different branch never steal focus.
        control(tree, "other").click();
        control(tree, "other").click();
        expect(document.activeElement).toBe(button);
    });

    it.each([1, 2])("restores readable lists on adapter failure at call %i", async call => {
        const error = new Error("Theme collapse failed");
        const diagnostics = vi.spyOn(console, "error").mockImplementation(() => {});
        await loadScript("tree", "experimental_navigation");
        const button = control(tree, "other");
        if (call === 2) button.click();
        toggle.mockImplementationOnce(target => {
            target.classList.add("collapsing");
            target.style.height = "0px";
            throw error;
        });
        button.click();
        assertReadable(tree);
        for (const control of tree.querySelectorAll(toggleSelector)) {
            const names = JSON.parse(control.dataset.cvExperimentalToggle);
            expect(control.getAttribute("aria-label")).toBe(names.collapse);
        }
        expect(diagnostics).toHaveBeenCalledWith(expect.stringContaining("cv.experimentalNavigation"), error);
        window.cv.experimentalNavigation.init(tree);
        button.click();
        expect(toggle).toHaveBeenCalledTimes(call);
        assertReadable(tree);
    });

    it("keeps recovery visible even after an outstanding collapse transition completes", async () => {
        vi.spyOn(console, "error").mockImplementation(() => {});
        await loadScript("tree", "experimental_navigation");
        const target = panel(tree, "path");
        target.classList.replace("collapse", "collapsing");
        target.style.height = "0px";
        toggle.mockImplementationOnce(() => { throw new Error("Failed during another transition"); });
        control(tree, "other").click();
        assertReadable(tree);
        // Bootstrap's already-queued completion can still add collapse after recovery.
        target.classList.remove("collapsing", "show");
        target.classList.add("collapse");
        target.style.height = "";
        expect(target.style.display).toBe("block");
    });

    it("isolates independent trees and fails closed on a cross-tree target", async () => {
        const diagnostics = vi.spyOn(console, "error").mockImplementation(() => {});
        const second = treeFixture("two");
        control(tree, "other").setAttribute("aria-controls", "two-other");
        await loadScript("tree", "experimental_navigation");
        assertReadable(tree);
        expect(diagnostics).toHaveBeenCalledTimes(1);
        expect(control(second, "other").getAttribute("aria-expanded")).toBe("false");
        control(second, "other").click();
        expect(toggle).toHaveBeenCalledExactlyOnceWith(panel(second, "other"));
        expect(control(second, "other").getAttribute("aria-expanded")).toBe("true");
        assertReadable(tree);
    });

    it("does not disable a separate or nested tree when another tree fails", async () => {
        vi.spyOn(console, "error").mockImplementation(() => {});
        const second = treeFixture("two");
        const nested = treeFixture("nested");
        panel(tree, "root").append(nested);
        await loadScript("tree", "experimental_navigation");
        toggle.mockImplementationOnce(() => { throw new Error("Only one tree failed"); });
        control(tree, "other").click();
        for (const other of [second, nested]) {
            expect(control(other, "other").hidden).toBe(false);
            expect(panel(other, "other").classList.contains("collapse")).toBe(true);
            control(other, "other").click();
            expect(control(other, "other").getAttribute("aria-expanded")).toBe("true");
        }
    });

    it("uses long localized names as text without inventing English or injecting markup", async () => {
        const button = control(tree, "other");
        const label = 'Ein langer Name <img src=x onerror=alert(1)> " & '.repeat(5);
        const labels = {expand: `Öffnen: ${label}`, collapse: `Schließen: ${label}`};
        button.dataset.cvExperimentalToggle = JSON.stringify(labels);
        await loadScript("tree", "experimental_navigation");
        expect(button.getAttribute("aria-label")).toBe(labels.expand);
        button.click();
        expect(button.getAttribute("aria-label")).toBe(labels.collapse);
        expect(button.getAttribute("aria-controls")).toBe("one-other");
        expect(tree.querySelector("img")).toBeNull();
        expect(button.textContent).toBe("Other toggle");
    });

    it("leaves native keyboard activation, Tab order and modifier link clicks unhandled", async () => {
        await loadScript("tree", "experimental_navigation");
        const button = control(tree, "path"), link = panel(tree, "path").querySelector("a");
        for (const key of ["Enter", " ", "Tab", "ArrowDown", "Escape"]) {
            const event = new KeyboardEvent("keydown", {key, bubbles: true, cancelable: true});
            button.dispatchEvent(event);
            expect(event.defaultPrevented).toBe(false);
        }
        expect(button.type).toBe("button");
        expect(tree.querySelector("[tabindex], [role]")).toBeNull();
        expect(toggle).not.toHaveBeenCalled();
        for (const modifiers of [{ctrlKey: true}, {metaKey: true}, {shiftKey: true}]) {
            const event = new MouseEvent("click", {...modifiers, bubbles: true, cancelable: true});
            link.dispatchEvent(event);
            expect(event.defaultPrevented).toBe(false);
        }
        expect(link.getAttribute("href")).toBe("#current");
        expect(toggle).not.toHaveBeenCalled();
        // Native Enter/Space produces click; real browser activation/Tab layout is plan10.
        button.click();
        expect(toggle).toHaveBeenCalledTimes(1);
    });

    it("can enhance later when the dependency was unavailable on initial load", async () => {
        delete window.bootstrap;
        await loadScript("tree", "experimental_navigation");
        assertReadable(tree);
        window.bootstrap = library;
        window.cv.experimentalNavigation.init(tree);
        expect(control(tree, "root").hidden).toBe(false);
        expect(panel(tree, "other").classList.contains("show")).toBe(false);
    });
});
