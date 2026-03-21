// YouTube Batch Summarizer - Chrome Extension

const scanBtn = document.getElementById("scanBtn");
const processBtn = document.getElementById("processBtn");
const tabsSection = document.getElementById("tabsSection");
const tabsList = document.getElementById("tabsList");
const statusEl = document.getElementById("status");
const resultsEl = document.getElementById("results");
const apiUrlInput = document.getElementById("apiUrl");

// Load saved API URL
chrome.storage.local.get("apiUrl", (data) => {
  if (data.apiUrl) apiUrlInput.value = data.apiUrl;
});
apiUrlInput.addEventListener("change", () => {
  chrome.storage.local.set({ apiUrl: apiUrlInput.value });
});

let youtubeTabs = [];

// Step 1: Scan for open YouTube tabs
scanBtn.addEventListener("click", async () => {
  const tabs = await chrome.tabs.query({ currentWindow: true });
  youtubeTabs = tabs.filter((t) =>
    t.url && t.url.match(/youtube\.com\/watch\?v=/)
  );

  if (youtubeTabs.length === 0) {
    statusEl.textContent = "No YouTube video tabs found in this window.";
    statusEl.classList.remove("hidden");
    tabsSection.classList.add("hidden");
    return;
  }

  tabsList.innerHTML = "";
  youtubeTabs.forEach((tab, i) => {
    const div = document.createElement("div");
    div.className = "tab-item";
    div.innerHTML = `
      <input type="checkbox" checked id="tab${i}" data-url="${tab.url}">
      <span class="tab-title" title="${tab.title}">${tab.title || tab.url}</span>
    `;
    tabsList.appendChild(div);
  });

  tabsSection.classList.remove("hidden");
  statusEl.textContent = `Found ${youtubeTabs.length} YouTube tab(s).`;
  statusEl.classList.remove("hidden");
});

// Step 2: Process selected tabs
processBtn.addEventListener("click", async () => {
  const checkboxes = tabsList.querySelectorAll("input[type=checkbox]:checked");
  const urls = Array.from(checkboxes).map((cb) => cb.dataset.url);

  if (urls.length === 0) {
    statusEl.textContent = "No tabs selected.";
    return;
  }

  const apiBase = apiUrlInput.value.replace(/\/+$/, "");
  processBtn.disabled = true;
  scanBtn.disabled = true;
  statusEl.textContent = `Processing ${urls.length} video(s)...`;
  statusEl.classList.remove("hidden");
  resultsEl.innerHTML = "";

  try {
    const resp = await fetch(`${apiBase}/api/youtube/batch`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        urls,
        summarize: true,
        save_bookmarks: true,
      }),
    });

    if (!resp.ok) {
      throw new Error(`API returned ${resp.status}`);
    }

    const data = await resp.json();

    statusEl.textContent = `Done! ${data.processed} summarized, ${data.failed} failed.`;

    data.results.forEach((r) => {
      const card = document.createElement("div");
      card.className = "result-card";
      const points = (r.key_points || [])
        .map((p) => `<li>${p}</li>`)
        .join("");
      card.innerHTML = `
        <h3>${r.title || r.video_id}</h3>
        <p>${r.summary || "No summary available."}</p>
        ${points ? `<ul class="key-points">${points}</ul>` : ""}
      `;
      resultsEl.appendChild(card);
    });

    data.errors.forEach((e) => {
      const card = document.createElement("div");
      card.className = "result-card";
      card.innerHTML = `<p class="error">${e.url}: ${e.error}</p>`;
      resultsEl.appendChild(card);
    });
  } catch (err) {
    statusEl.textContent = `Error: ${err.message}`;
    statusEl.classList.remove("hidden");
  } finally {
    processBtn.disabled = false;
    scanBtn.disabled = false;
  }
});
