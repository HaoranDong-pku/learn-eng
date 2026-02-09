// app.js - Index page: load materials, filtering, add/delete custom materials

document.addEventListener("DOMContentLoaded", () => {
    const grid = document.getElementById("materials-grid");
    const filterBtns = document.querySelectorAll(".filter-btn");
    let allMaterials = [];
    let currentFilter = "all";

    // --- Load & Render ---

    async function loadMaterials() {
        try {
            const resp = await fetch("/api/materials");
            allMaterials = await resp.json();
            applyFilter();
        } catch (e) {
            grid.innerHTML = '<div class="loading">加载失败 Failed to load</div>';
        }
    }

    function applyFilter() {
        if (currentFilter === "all") {
            renderMaterials(allMaterials);
        } else {
            renderMaterials(allMaterials.filter(m => m.difficulty === currentFilter));
        }
    }

    function renderMaterials(materials) {
        if (materials.length === 0) {
            grid.innerHTML = '<div class="loading">没有找到材料 No materials found</div>';
            return;
        }
        grid.innerHTML = materials.map(m => `
            <div class="material-card" data-id="${m.id}">
                <h3>${m.title}</h3>
                <div class="meta">
                    <span class="speaker">${m.speaker}</span>
                    <span class="difficulty-badge difficulty-${m.difficulty}">${m.difficulty}</span>
                    <span class="wpm">~${m.wpm} wpm</span>
                    ${m.audio_cached ? '<span class="cached-badge">&#10003; cached</span>' : ''}
                    ${m.source === 'custom' ? '<span class="custom-badge">custom</span>' : ''}
                </div>
                <div class="description">${m.description_zh}</div>
                ${m.source === 'custom' ? '<button class="delete-btn" data-id="' + m.id + '" title="删除">&times;</button>' : ''}
            </div>
        `).join("");
    }

    // --- Event Delegation: card click & delete ---

    grid.addEventListener("click", (e) => {
        // Delete button
        const deleteBtn = e.target.closest(".delete-btn");
        if (deleteBtn) {
            e.stopPropagation();
            const id = deleteBtn.dataset.id;
            if (confirm("确定删除这个自定义材料？\nDelete this custom material?")) {
                fetch(`/api/materials/custom/${id}`, { method: "DELETE" })
                    .then(r => r.json())
                    .then(() => loadMaterials());
            }
            return;
        }
        // Card click -> navigate
        const card = e.target.closest(".material-card");
        if (card) {
            location.href = `/practice/${card.dataset.id}`;
        }
    });

    // --- Filter buttons ---

    filterBtns.forEach(btn => {
        btn.addEventListener("click", () => {
            filterBtns.forEach(b => b.classList.remove("active"));
            btn.classList.add("active");
            currentFilter = btn.dataset.difficulty;
            applyFilter();
        });
    });

    // --- Add Material Modal ---

    const overlay = document.getElementById("add-modal-overlay");
    const urlInput = document.getElementById("youtube-url-input");
    const modalError = document.getElementById("modal-error");
    const modalLoading = document.getElementById("modal-loading");
    const confirmBtn = document.getElementById("modal-confirm-btn");
    const cancelBtn = document.getElementById("modal-cancel-btn");
    const addBtn = document.getElementById("add-material-btn");

    function openModal() {
        urlInput.value = "";
        modalError.style.display = "none";
        modalLoading.style.display = "none";
        confirmBtn.disabled = false;
        overlay.style.display = "flex";
        urlInput.focus();
    }

    function closeModal() {
        overlay.style.display = "none";
    }

    async function submitUrl() {
        const url = urlInput.value.trim();
        if (!url) return;
        modalError.style.display = "none";
        modalLoading.style.display = "block";
        confirmBtn.disabled = true;

        try {
            const resp = await fetch("/api/materials/add", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ url }),
            });
            const data = await resp.json();
            if (!resp.ok) {
                throw new Error(data.error || "Unknown error");
            }
            closeModal();
            loadMaterials();
        } catch (err) {
            modalError.textContent = err.message;
            modalError.style.display = "block";
        } finally {
            modalLoading.style.display = "none";
            confirmBtn.disabled = false;
        }
    }

    addBtn.addEventListener("click", openModal);
    cancelBtn.addEventListener("click", closeModal);
    confirmBtn.addEventListener("click", submitUrl);
    overlay.addEventListener("click", (e) => {
        if (e.target === overlay) closeModal();
    });
    urlInput.addEventListener("keydown", (e) => {
        if (e.key === "Enter") submitUrl();
        if (e.key === "Escape") closeModal();
    });

    loadMaterials();
});
