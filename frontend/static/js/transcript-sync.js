// transcript-sync.js - Sync transcript highlighting with audio playback

class TranscriptSync {
    constructor(listEl) {
        this.listEl = listEl;
        this.sentences = [];
        this.currentIndex = -1;
        this.onSentenceClick = null;
    }

    load(sentences) {
        this.sentences = sentences;
        this.currentIndex = -1;
        this._render();
    }

    _render() {
        this.listEl.innerHTML = this.sentences.map((s, i) => `
            <div class="sentence-item" data-index="${i}" id="sentence-${i}">
                <span class="sentence-time">${this._formatTime(s.start)}</span>
                <span class="sentence-text">${s.text}</span>
            </div>
        `).join("");

        this.listEl.querySelectorAll(".sentence-item").forEach(el => {
            el.addEventListener("click", () => {
                const idx = parseInt(el.dataset.index);
                if (this.onSentenceClick) {
                    this.onSentenceClick(idx);
                }
            });
        });
    }

    updateTime(currentTime) {
        let newIndex = -1;
        for (let i = 0; i < this.sentences.length; i++) {
            const s = this.sentences[i];
            if (currentTime >= s.start && currentTime < s.end) {
                newIndex = i;
                break;
            }
        }

        if (newIndex !== this.currentIndex) {
            // Remove old highlight
            if (this.currentIndex >= 0) {
                const oldEl = document.getElementById(`sentence-${this.currentIndex}`);
                if (oldEl) {
                    oldEl.classList.remove("active");
                    oldEl.classList.add("played");
                }
            }
            // Add new highlight
            if (newIndex >= 0) {
                const newEl = document.getElementById(`sentence-${newIndex}`);
                if (newEl) {
                    newEl.classList.add("active");
                    newEl.scrollIntoView({ behavior: "smooth", block: "center" });
                }
            }
            this.currentIndex = newIndex;
        }
    }

    setActive(index) {
        // Remove all active
        this.listEl.querySelectorAll(".sentence-item").forEach(el => {
            el.classList.remove("active");
        });
        if (index >= 0 && index < this.sentences.length) {
            const el = document.getElementById(`sentence-${index}`);
            if (el) {
                el.classList.add("active");
                el.scrollIntoView({ behavior: "smooth", block: "center" });
            }
            this.currentIndex = index;
        }
    }

    getCurrentSentence() {
        if (this.currentIndex >= 0 && this.currentIndex < this.sentences.length) {
            return this.sentences[this.currentIndex];
        }
        return null;
    }

    _formatTime(seconds) {
        const m = Math.floor(seconds / 60);
        const s = Math.floor(seconds % 60);
        return `${m}:${s.toString().padStart(2, "0")}`;
    }
}