# LearnEng - 影子跟读英语练习应用 | Shadow Reading English Practice App

[English](#english) | [中文](#中文)

---

## English

### Introduction

LearnEng is a web-based English shadow reading practice application. It helps learners improve pronunciation and fluency by listening to authentic English audio and recording their own voice for comparison. The app uses AI-powered speech recognition to analyze accuracy in real time.

### Features

- **Material Library** — 20+ curated materials from VOA, BBC, TED, and CNN, organized by difficulty (Beginner / Intermediate / Upper)
- **Subtitle Sync** — Automatic YouTube transcript extraction with sentence-level segmentation
- **Recording & Comparison** — Record your voice and compare it side-by-side with the original audio
- **Speech Recognition** — AI-powered transcription (OpenAI Whisper) with word-by-word accuracy analysis
- **Progress Tracking** — Track practice sessions, accuracy scores, and improvement over time
- **Custom Materials** — Add any YouTube video as a practice material

### Tech Stack

| Component | Technology |
|-----------|------------|
| Backend | Flask |
| Speech Recognition | OpenAI Whisper |
| Audio Download | yt-dlp |
| Transcript | youtube-transcript-api |
| Database | SQLite |
| Frontend | HTML / CSS / Vanilla JS |

### Installation & Running

**Prerequisites**: Python 3.x, ffmpeg

```bash
# Clone the repository
git clone https://github.com/HaoranDong-pku/learn-eng.git
cd learn-eng

# Run the setup script (installs dependencies and creates data directories)
bash setup.sh

# Start the application
python app.py
```

Then open your browser and go to `http://localhost:5000`.

### Project Structure

```
LearnEng/
├── app.py                  # Flask application entry point
├── config.py               # Configuration
├── requirements.txt        # Python dependencies
├── setup.sh                # Installation script
├── backend/
│   ├── audio_download.py   # YouTube audio extraction
│   ├── custom_materials.py # Custom material management
│   ├── db.py               # Database initialization
│   ├── materials.py        # Material loading
│   ├── progress.py         # Progress tracking
│   ├── speech_analysis.py  # Whisper transcription & accuracy
│   └── transcripts.py      # YouTube transcript processing
├── frontend/
│   ├── static/
│   │   ├── css/style.css
│   │   └── js/             # App, player, recorder, sync modules
│   └── templates/          # Jinja2 HTML templates
└── data/
    └── materials.json      # Built-in learning materials
```

### Screenshots

<!-- TODO: Add screenshots -->

---

## 中文

### 简介

LearnEng 是一个基于 Web 的英语影子跟读练习应用。通过收听真实英语音频并录制自己的声音进行对比，帮助学习者提高发音和流利度。应用使用 AI 语音识别技术实时分析跟读准确率。

### 功能

- **材料库** — 精选 20+ 学习材料，来源包括 VOA、BBC、TED、CNN，按难度分级（初级 / 中级 / 高级）
- **字幕同步** — 自动获取 YouTube 字幕，按句子分段显示
- **录音对比** — 录制自己的声音，与原音频进行对比
- **语音识别** — 基于 OpenAI Whisper 的 AI 转写，逐词分析准确率
- **进度追踪** — 记录练习次数、准确率分数，追踪进步趋势
- **自定义材料** — 添加任意 YouTube 视频作为练习素材

### 技术栈

| 组件 | 技术 |
|------|------|
| 后端 | Flask |
| 语音识别 | OpenAI Whisper |
| 音频下载 | yt-dlp |
| 字幕获取 | youtube-transcript-api |
| 数据库 | SQLite |
| 前端 | HTML / CSS / 原生 JS |

### 安装与运行

**前置要求**：Python 3.x、ffmpeg

```bash
# 克隆仓库
git clone https://github.com/HaoranDong-pku/learn-eng.git
cd learn-eng

# 运行安装脚本（安装依赖并创建数据目录）
bash setup.sh

# 启动应用
python app.py
```

然后在浏览器中打开 `http://localhost:5000`。

### 项目结构

```
LearnEng/
├── app.py                  # Flask 应用入口
├── config.py               # 配置文件
├── requirements.txt        # Python 依赖
├── setup.sh                # 安装脚本
├── backend/
│   ├── audio_download.py   # YouTube 音频提取
│   ├── custom_materials.py # 自定义材料管理
│   ├── db.py               # 数据库初始化
│   ├── materials.py        # 材料加载
│   ├── progress.py         # 进度追踪
│   ├── speech_analysis.py  # Whisper 转写与准确率分析
│   └── transcripts.py      # YouTube 字幕处理
├── frontend/
│   ├── static/
│   │   ├── css/style.css
│   │   └── js/             # 应用、播放器、录音、同步模块
│   └── templates/          # Jinja2 HTML 模板
└── data/
    └── materials.json      # 内置学习材料
```

### 截图

<!-- TODO: 添加截图 -->
