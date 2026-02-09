// audio-player.js - Custom audio player with speed control

class AudioPlayer {
    constructor() {
        this.audio = document.getElementById("audio-element");
        this.progressBar = document.getElementById("progress-bar");
        this.progressContainer = document.getElementById("progress-bar-container");
        this.currentTimeEl = document.getElementById("current-time");
        this.totalTimeEl = document.getElementById("total-time");
        this.btnPlay = document.getElementById("btn-play");
        this.btnPrev = document.getElementById("btn-prev");
        this.btnNext = document.getElementById("btn-next");
        this.btnRepeat = document.getElementById("btn-repeat");
        this.statusEl = document.getElementById("player-status");
        this.speedBtns = document.querySelectorAll(".speed-btn");

        this.isLoaded = false;
        this.onTimeUpdate = null;
        this.onSentenceEnd = null;

        this._bindEvents();
    }

    _bindEvents() {
        this.audio.addEventListener("timeupdate", () => this._handleTimeUpdate());
        this.audio.addEventListener("loadedmetadata", () => {
            this.totalTimeEl.textContent = this._formatTime(this.audio.duration);
            this.isLoaded = true;
            this.statusEl.textContent = "音频已加载 Audio ready";
        });

        this.btnPlay.addEventListener("click", () => this.togglePlay());

        this.progressContainer.addEventListener("click", (e) => {
            if (!this.isLoaded) return;
            const rect = this.progressContainer.getBoundingClientRect();
            const pct = (e.clientX - rect.left) / rect.width;
            this.audio.currentTime = pct * this.audio.duration;
        });

        this.speedBtns.forEach(btn => {
            btn.addEventListener("click", () => {
                this.speedBtns.forEach(b => b.classList.remove("active"));
                btn.classList.add("active");
                this.audio.playbackRate = parseFloat(btn.dataset.speed);
            });
        });
    }

    async loadAudio(materialId) {
        this.statusEl.textContent = "下载音频中... Downloading audio...";
        this.audio.src = `/api/audio/${materialId}`;
        this.audio.load();
    }

    togglePlay() {
        if (!this.isLoaded) return;
        if (this.audio.paused) {
            this.audio.play();
            this.btnPlay.textContent = "⏸";
        } else {
            this.audio.pause();
            this.btnPlay.textContent = "▶";
        }
    }

    play() {
        if (!this.isLoaded) return;
        this.audio.play();
        this.btnPlay.textContent = "⏸";
    }

    pause() {
        this.audio.pause();
        this.btnPlay.textContent = "▶";
    }

    seekTo(time) {
        if (!this.isLoaded) return;
        this.audio.currentTime = time;
    }

    get currentTime() {
        return this.audio.currentTime;
    }

    get duration() {
        return this.audio.duration;
    }

    _handleTimeUpdate() {
        const current = this.audio.currentTime;
        const duration = this.audio.duration;
        if (duration) {
            this.progressBar.style.width = (current / duration * 100) + "%";
        }
        this.currentTimeEl.textContent = this._formatTime(current);

        if (this.onTimeUpdate) {
            this.onTimeUpdate(current);
        }
    }

    _formatTime(seconds) {
        const m = Math.floor(seconds / 60);
        const s = Math.floor(seconds % 60);
        return `${m}:${s.toString().padStart(2, "0")}`;
    }
}