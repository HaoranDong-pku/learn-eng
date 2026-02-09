// practice.js - Main practice session logic

document.addEventListener("DOMContentLoaded", () => {
    const materialId = window.MATERIAL_ID;

    const player = new AudioPlayer();
    const transcriptSync = new TranscriptSync(document.getElementById("transcript-list"));
    const recorder = new Recorder();

    const btnRecord = document.getElementById("btn-record");
    const recordStatus = document.getElementById("record-status");
    const analysisResult = document.getElementById("analysis-result");
    const accuracyValue = document.getElementById("accuracy-value");
    const wordComparison = document.getElementById("word-comparison");
    const transcribedText = document.getElementById("transcribed-text");

    // Loading overlay elements
    const loadingOverlay = document.getElementById("loading-overlay");
    const stepTranscriptIcon = document.getElementById("step-transcript-icon");
    const stepAudioIcon = document.getElementById("step-audio-icon");
    const loadingProgressBar = document.getElementById("loading-progress-bar");
    const loadingError = document.getElementById("loading-error");

    let sentences = [];
    let currentSentenceIndex = 0;

    function setStepStatus(iconEl, status) {
        if (status === "loading") {
            iconEl.textContent = "◌";
            iconEl.className = "step-icon spinning";
        } else if (status === "done") {
            iconEl.textContent = "✓";
            iconEl.className = "step-icon done";
        } else if (status === "error") {
            iconEl.textContent = "✗";
            iconEl.className = "step-icon error";
        } else {
            iconEl.textContent = "○";
            iconEl.className = "step-icon";
        }
    }

    // --- Load transcript and audio with progress ---
    async function init() {
        loadingOverlay.style.display = "flex";
        loadingProgressBar.style.width = "0%";

        // Step 1: Load transcript
        setStepStatus(stepTranscriptIcon, "loading");
        try {
            const resp = await fetch(`/api/transcript/${materialId}`);
            const data = await resp.json();
            if (data.error) {
                throw new Error(data.error);
            }
            sentences = data.sentences;
            transcriptSync.load(sentences);
            setStepStatus(stepTranscriptIcon, "done");
            loadingProgressBar.style.width = "50%";
        } catch (e) {
            setStepStatus(stepTranscriptIcon, "error");
            loadingError.textContent = `字幕加载失败: ${e.message}`;
            loadingError.style.display = "block";
            return;
        }

        // Step 2: Download audio
        setStepStatus(stepAudioIcon, "loading");
        try {
            // Check if already cached for instant feedback
            const statusResp = await fetch(`/api/audio/status/${materialId}`);
            const statusData = await statusResp.json();
            if (statusData.cached) {
                loadingProgressBar.style.width = "75%";
            }

            // Trigger actual audio load (downloads if not cached)
            await new Promise((resolve, reject) => {
                player.audio.addEventListener("loadedmetadata", () => resolve(), { once: true });
                player.audio.addEventListener("error", () => reject(new Error("音频加载失败 Audio load failed")), { once: true });
                player.loadAudio(materialId);
            });

            setStepStatus(stepAudioIcon, "done");
            loadingProgressBar.style.width = "100%";
        } catch (e) {
            setStepStatus(stepAudioIcon, "error");
            loadingError.textContent = `音频下载失败: ${e.message}`;
            loadingError.style.display = "block";
            return;
        }

        // All done — hide overlay
        setTimeout(() => {
            loadingOverlay.style.display = "none";
        }, 300);

        // Sync playback with transcript
        player.onTimeUpdate = (time) => {
            transcriptSync.updateTime(time);
        };

        // Click sentence to jump
        transcriptSync.onSentenceClick = (index) => {
            goToSentence(index);
        };
    }

    function goToSentence(index) {
        if (index < 0 || index >= sentences.length) return;
        currentSentenceIndex = index;
        const sentence = sentences[index];
        player.seekTo(sentence.start);
        player.play();
        transcriptSync.setActive(index);
        analysisResult.style.display = "none";
    }

    // --- Navigation buttons ---
    document.getElementById("btn-prev").addEventListener("click", () => {
        goToSentence(currentSentenceIndex - 1);
    });

    document.getElementById("btn-next").addEventListener("click", () => {
        goToSentence(currentSentenceIndex + 1);
    });

    document.getElementById("btn-repeat").addEventListener("click", () => {
        goToSentence(currentSentenceIndex);
    });

    // --- Recording ---
    btnRecord.addEventListener("click", async () => {
        if (recorder.isRecording) {
            recorder.stop();
            btnRecord.classList.remove("recording");
            btnRecord.querySelector(".record-text").textContent = "开始录音 Record";
            recordStatus.textContent = "处理中... Analyzing...";
        } else {
            player.pause();
            analysisResult.style.display = "none";

            try {
                await recorder.start();
                btnRecord.classList.add("recording");
                btnRecord.querySelector(".record-text").textContent = "停止录音 Stop";
                recordStatus.textContent = "录音中... Recording...";
            } catch (e) {
                recordStatus.textContent = "麦克风权限被拒绝 Microphone access denied";
            }
        }
    });

    recorder.onStop = async (blob) => {
        const sentence = transcriptSync.getCurrentSentence();
        if (!sentence && sentences.length > 0) {
            const s = sentences[currentSentenceIndex];
            if (s) {
                await analyzeRecording(blob, s.text, currentSentenceIndex);
                return;
            }
        }
        if (sentence) {
            await analyzeRecording(blob, sentence.text, transcriptSync.currentIndex);
        } else {
            recordStatus.textContent = "请先选择一个句子 Please select a sentence first";
        }
    };

    async function analyzeRecording(blob, originalText, sentenceIndex) {
        const formData = new FormData();
        formData.append("audio", blob, "recording.webm");
        formData.append("original_text", originalText);
        formData.append("material_id", materialId);
        formData.append("sentence_index", sentenceIndex);

        try {
            const resp = await fetch("/api/analyze", { method: "POST", body: formData });
            const result = await resp.json();

            if (result.error) {
                recordStatus.textContent = `分析失败: ${result.error}`;
                return;
            }

            displayResult(result);
            recordStatus.textContent = "";
        } catch (e) {
            recordStatus.textContent = `分析失败 Analysis failed: ${e.message}`;
        }
    }

    function displayResult(result) {
        analysisResult.style.display = "block";

        const acc = result.accuracy;
        accuracyValue.textContent = acc + "%";
        accuracyValue.className = "accuracy-value " +
            (acc >= 80 ? "good" : acc >= 60 ? "ok" : "poor");

        wordComparison.innerHTML = result.words.map(w => {
            return `<span class="word ${w.status}" title="${w.status}${w.got ? ' (got: ' + w.got + ')' : ''}">${w.word}</span>`;
        }).join("");

        transcribedText.textContent = result.transcribed_text;
    }

    // --- Keyboard shortcuts ---
    document.addEventListener("keydown", (e) => {
        if (e.target.tagName === "INPUT" || e.target.tagName === "TEXTAREA") return;

        switch (e.code) {
            case "Space":
                e.preventDefault();
                player.togglePlay();
                break;
            case "KeyR":
                e.preventDefault();
                btnRecord.click();
                break;
            case "ArrowLeft":
                e.preventDefault();
                goToSentence(currentSentenceIndex - 1);
                break;
            case "ArrowRight":
                e.preventDefault();
                goToSentence(currentSentenceIndex + 1);
                break;
            case "KeyL":
                e.preventDefault();
                goToSentence(currentSentenceIndex);
                break;
        }
    });

    init();
});
