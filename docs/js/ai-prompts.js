// SuperFences puts the class on the wrapper with Pygments and on <code> without it.
document.querySelectorAll(".ai-prompt code, code.ai-prompt").forEach((prompt) => {
    prompt.classList.add("nohighlight");
    const text = prompt.textContent.trim();
    const encoded = encodeURIComponent(text);
    const actions = document.createElement("p");

    for (const [label, url] of [
        ["Open in Claude", "https://claude.ai/new?q="],
        ["ChatGPT", "https://chatgpt.com/?q="],
    ]) {
        const link = document.createElement("a");
        link.className = "btn btn-neutral";
        link.textContent = label;
        link.href = url + encoded;
        link.target = "_blank";
        link.rel = "noopener noreferrer";
        actions.append(link, " ");
    }

    const copy = document.createElement("button");
    copy.type = "button";
    copy.className = "btn btn-neutral";
    copy.textContent = "Copy";
    const status = document.createElement("output");
    copy.addEventListener("click", async () => {
        try {
            await navigator.clipboard.writeText(text);
            status.textContent = "Copied.";
        } catch {
            status.textContent = "Select the prompt above and copy it manually.";
        }
    });
    actions.append(copy, " ", status);

    prompt.closest(".highlight").after(actions);
});
