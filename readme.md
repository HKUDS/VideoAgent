<div align="center">

<img src="./assets/logo_new.png" width="30%" alt="VideoAgent">

<!-- # Open Agentic Video Intelligence -->
<br>

**🌟 Comprehensive Video Intelligence: <br> An All-in-One Framework for Understanding, Editing, and Generation**

<div align="center">

</div>

<a href='https://space.bilibili.com/3546868449544308'><img src="https://img.shields.io/badge/bilibili-00A1D6?style=for-the-badge&logo=bilibili&logoColor=white&labelColor=1a1a2e" /></a>&nbsp;
<a href='https://www.youtube.com/@AI-Creator-is-here'><img src="https://img.shields.io/badge/YouTube-FF0000?style=for-the-badge&logo=youtube&logoColor=white&labelColor=1a1a2e" /></a>&nbsp;
<br>
<a href="./Communication.md"><img src="https://img.shields.io/badge/💬Feishu-Group-07c160?style=for-the-badge&logoColor=white&labelColor=1a1a2e"></a>
<a href="./Communication.md"><img src="https://img.shields.io/badge/WeChat-Group-07c160?style=for-the-badge&logo=wechat&logoColor=white&labelColor=1a1a2e"></a>
<br>
<a href='https://arxiv.org/pdf/2606.23327'><img src='https://img.shields.io/badge/arXiv-2606.23327-b31b1b?style=for-the-badge&logo=arxiv&logoColor=white&labelColor=1a1a2e' /></a>
<br>
<a href="https://trendshift.io/repositories/18548" target="_blank"><img src="https://trendshift.io/api/badge/repositories/18548" alt="HKUDS%2FVideoAgent | Trendshift" style="width: 250px; height: 55px;" width="250" height="55"/></a>

</div>

<div align="center">
	
[English](readme.md) | [简体中文](readme_zh.md)

</div>

---

## News

- **[2027.01.01]** **Light Mode** now generates contact sheets faster for long videos [#22](https://github.com/HKUDS/VideoAgent/pull/22) and supports 9:16 and 1:1 exports [#21](https://github.com/HKUDS/VideoAgent/pull/21).
- **[2026.12.22]** **Light Mode** now supports semantic video search. Find moments across your footage using natural language, discover similar shots, and turn search results into edits.
- **[2026.12.21]** **Light Mode** can now index shot descriptions and timestamped transcripts. Search for a line of dialogue and add the matching clip to your timeline.
- **[2026.12.20]** **Light Mode** now supports OpenAI-compatible endpoints such as Ollama, vLLM, and LM Studio, plus local transcription with `faster-whisper`. [#20](https://github.com/HKUDS/VideoAgent/pull/20)
- **[2026.12.16]** Find shot boundaries locally with `videoagent scenes`. In Light Mode, ask [Pi](https://pi.dev/) to inspect a shot and add it to the timeline without splitting the source file.
- **[2026.12.15]** **Light Mode** now uses **[Pi](https://pi.dev/)** by default. Describe your edits in plain language, preview the result, and export a new video without changing the original footage.
- **[2026.12.14]** Introducing **Light Mode**. Explore video understanding, transcription, and narration with a single [OpenRouter](https://openrouter.ai/) API key. No local GPU or model downloads required. The original framework remains available in [Workflow Mode](#workflow-mode).

## 📹 **Demo Video**
<div>
<a href="https://www.youtube.com/watch?v=JZkXO1NG2Ok" target='_blank'><img src="assets/overview.png" width="100%"></a>
</div>

In this video, we demonstrate how to use VideoAgent to:
- Clearly articulate user requirements
- Achieve ​intent analysis and ​autonomous tool use & planning
- Create ​multi-modal products, including detailed workflows
- Fully automatic generation of video overview

## 🚀 Key Features

🧠 - **Understanding Video Content**<br>
Enable in-depth analysis, summarization, and insight extraction from video media with advanced multi-modal intelligence capabilities.

✂️ - **Editing Video Clips**<br>
Provide intuitive tools for assembling, clipping, and reconfiguring content with seamless workflow integration.

🎨 - **Remaking Creative Videos**<br>
Utilize generative technologies to produce new, imaginative video content through AI-powered creative assistance.

🔧 - **Multi-Modal Agentic Framework**<br>
Deliver comprehensive video intelligence through an integrated framework that combines multiple AI modalities for enhanced performance.

🚀 - **Seamless Natural Language Experience**<br>
Transform video interaction and creation through pure conversational AI - no complex interfaces or technical expertise required, just natural dialogue with VideoAgent.

 
```mermaid
graph TB
    A[🎬 VideoAgent Framework] --> B[🧠 Video Understanding & Summarization]
    A --> C[✂️ Video Editing]
    A --> D[🎨 VIdeo Remaking]
    
    B --> B1[Video Q&A]
    B --> B2[Video Summarization]
    
    C --> C1[Movie Edits]
    C --> C2[Commentary Video]
    C --> C3[Video Overview]
    
    D --> D1[Meme Videos]
    D --> D2[Music Videos]
    D --> D3[Cross-Cultural Comedy]
```

</div>


<div align="center">
<table>
<tr>
<th align="center"> </th>
<th align="center">VideoAgent</th>
<th align="center">Director</th>
<th align="center">Funclip</th>
<th align="center">NarratoAI</th>
<th align="center">NotebookLM</th>
</tr>
<tr>
<td align="center">Beat-synced Edits</td>
<td align="center">✅</td>
<td align="center">✅</td>
<td align="center">✅</td>
<td align="center">—</td>
<td align="center">—</td>
</tr>
<tr>
<td align="center">Storytelling Video</td>
<td align="center">✅</td>
<td align="center">—</td>
<td align="center">—</td>
<td align="center">—</td>
<td align="center">—</td>
</tr>
<tr>
<td align="center">Video Overview</td>
<td align="center">✅</td>
<td align="center">✅</td>
<td align="center">✅</td>
<td align="center">✅</td>
<td align="center">✅</td>
</tr>
<tr>
<td align="center">Meme Video Remaking</td>
<td align="center">✅</td>
<td align="center">—</td>
<td align="center">—</td>
<td align="center">—</td>
<td align="center">—</td>
</tr>
<tr>
<td align="center">Song Remixes</td>
<td align="center">✅</td>
<td align="center">—</td>
<td align="center">—</td>
<td align="center">—</td>
<td align="center">—</td>
</tr>
<tr>
<td align="center">Cross-lingual Adaptations</td>
<td align="center">✅</td>
<td align="center">—</td>
<td align="center">—</td>
<td align="center">—</td>
<td align="center">—</td>
</tr>
<tr>
<td align="center">Video Q&A</td>
<td align="center">✅</td>
<td align="center">✅</td>
<td align="center">—</td>
<td align="center">—</td>
<td align="center">✅</td>
</tr>
<tr>
<td align="center">Sound Effects Tools</td>
<td align="center">✅</td>
<td align="center">—</td>
<td align="center">—</td>
<td align="center">—</td>
<td align="center">—</td>
</tr>
</table>
</div>





---

## 📑 Table of Contents

- [🌟 System Overview](#system-overview)
- [🔧 Evaluation](#evaluation)
- [🚀 Quick Start](#quick-start)
- [🔮 Demos](#demos)
- [💖 Acknowledgments](#acknowledgments)


### 🔥 **Why VideoAgent?**

| 🧠 **Easy-to-Use** | 🚀 **Boundless Creativity** | 🎨 **High-Quality** |
|:---:|:---:|:---:|
| One-Prompt Video Creation | Create From Any Ideas | Human-Quality Video Production |
| Transform your ideas into professional videos | Workflow generation for your unique ideas | Deliver videos that meet professional standards |

---

## 🌟System Overview

Our system introduces three key innovations for automated video processing. **Intent Analysis** captures both explicit and implicit sub-intents beyond user commands. **Autonamous Tool Use & Planning** employs graph-powered workflow generation with adaptive feedback loops for automated agent orchestration. **Multi-Modal Understanding** transforms raw input into semantically aligned visual queries for enhanced retrieval.

### 🧠 **Intent Analysis**
	
- 🔍 VideoAgent intelligently **decomposes user instructions** into both **explicit and implicit sub-intents**, capturing nuanced requirements that users may not explicitly state. This advanced parsing ensures **comprehensive understanding** of user goals beyond surface-level commands.

- 🎯 Through an **intent-to-agent mapping mechanism**, the system identifies precisely which capabilities within the multi-agent framework are needed. This targeted approach enables **efficient activation** of relevant system components while avoiding unnecessary computational overhead for **optimal task execution**.

### 🔧 **Autonomous Tool Use & Planning**

- ⚙️ **A graph-powered framework** automatically translates user intents into **executable workflows**. The system dynamically selects appropriate agents and constructs optimal execution sequences. Nodes represent tool capabilities while edges define workflow connections for complex video tasks.

- 🔄 Adaptive feedback loops continuously refine the planning process through **two-step self-evaluation**. This ensures robust **automated decision-making** and seamless execution. The system **self-corrects** and optimizes performance throughout the entire task lifecycle.

### 🎬 **Multi-Modal Understanding**

- 📋 **The Storyboard Agent** transforms raw user input into **optimized visual queries**. It first analyzes pre-captioned video material banks to understand available resources. This foundational analysis ensures the system knows exactly what content is accessible for query processing.

- 💡 The agent then **decomposes user input** into **fine-grained sub-queries** that are both visually and semantically aligned. This sophisticated breakdown enables **enhanced video retrieval** by matching user intentions with the most relevant visual content in the database.

<div align="center">
    <img src='./assets/framework.jpg' /><br>
</div>

---

## 🔧Evaluation
We conduct extensive experiments across multiple dimensions to validate the effectiveness of VideoAgent in addressing key challenges.

### Boundless Creativity via Workflow Construction

To evaluate VideoAgent's **boundless creativity** through automatic workflow construction, we compared five broadly applicable agents across three backbone models. Our findings demonstrate that VideoAgent significantly outperforms other baselines on the Audio and Video datasets, showcasing its **creative workflow generation capabilities** through graph-structured guidance and self-reflection driven by dedicated self-evaluation feedback. Furthermore, we observe that VideoAgent exhibits superior and more stable **creative performance** under the Claude 3.7 backbone compared to GPT-4o and Deepseek-v3, while other baseline methods show fluctuations across different backbones. This highlights VideoAgent's ability to **unleash boundless creativity** by automatically constructing diverse and effective workflows that adapt to various user requirements, with more capable LLMs achieving deeper comprehension and providing more robust creative solutions for complex graph-based tasks.

<div align="center">
    <img src='./assets/eval1_audio_new.png' /><br>
    <img src='./assets/eval1_video_new.png' /><br>
</div>

### Superior Multimodal Understanding

To validate our multimodal understanding capabilities, we conducted text-to-video retrieval experiments using shuffled caption queries. The evaluation employs three metrics to assess our model's ability to retrieve corresponding visual content: Recall measures the model's ability to correctly reorder shuffled video clips by comparing retrieved clip midpoints against ground truth positions; Embedding Matching-based score assesses coarse-grained alignment between generated videos and high-level caption summaries; and Intersection over Union quantifies temporal alignment accuracy at the clip level by computing the ratio of temporal overlap to total coverage between retrieved and ground truth intervals. The experimental results demonstrate that our approach can retrieve more accurate video segments, thereby showcasing our precise multimodal understanding capabilities.


<div align="center">
    <img src='./assets/eva2.png' /><br>
</div>


### More Iterations, Better Performance

We investigate VideoAgent's iterative refinement capabilities by analyzing the impact of reflection rounds on performance. Through comprehensive hyperparameter experiments on workflow composition across two datasets using three LLM backbones, we demonstrate VideoAgent's **notable self-improvement ability**. The results reveal that while early iterations produce baseline results, our system's **adaptive reflection mechanism** drives significant performance gains with each subsequent round. VideoAgent achieves **consistent workflow composition success rates of 0.95** across all tested configurations, showcasing its **robust self-correction capabilities** and **reliable high-quality output** regardless of the underlying LLM backbone.
<div align="center">
    <div style="display: flex; justify-content: center; width: 80%; flex-wrap: nowrap;">
        <img src='./assets/eva3.jpg' style="margin: 0 5px; width: 400px;" />
	<img src='./assets/eva4.jpg' style="margin: 0 5px; width: 400px;" />
    </div>
</div>

---

## 🚀Quick Start

### Light Mode (OpenRouter)

Light Mode runs a **[Pi agent](https://pi.dev/)** by default. DeepSeek Flash plans edits and inspects frames, while a separate model handles video and audio excerpts. FFmpeg previews and exports edits locally from a non-destructive timeline. No GPU or local model weights are required.

Install from this checkout with Python 3.10+, Node.js 22.19+, npm, FFmpeg (with libx264 and drawtext) and FFprobe. Set `OPENROUTER_API_KEY` in your shell. PyPI 0.1.0 does not include Light Mode.

```bash
python -m pip install -e .
videoagent setup-pi
cd /path/to/your/video-project
videoagent run --mode light
videoagent run --mode light --video clip.mp4 --prompt "Summarize the key scenes."
videoagent run --mode light --allow-media --prompt "Trim clip.mp4 to its first 5 seconds. Preview it, then export cut.mp4."
videoagent run --mode light --resume
```

Work in a dedicated project directory. Pi can read and edit workspace documents. Prompts and tool results go to OpenRouter. Use `/video clip.mp4` to allow media analysis for the next question, or `--allow-media` for workspace media including previews. Sessions can retain frames and text locally. Use `/tools` to list tools, `/transcribe audio.wav` to transcribe speech, `/speak Hello` for narration and `/exit` to quit.

For Python chat without Node.js, run `videoagent run --mode light --harness chat`. Direct video input needs no FFmpeg.

Use `videoagent init --mode light` in a new directory, or set `mode: light` in `environment/config/config.yml`. Customize `models` using the [template](environment/config/config.example.yml). Workspaces without a mode default to **Workflow Mode**. Use `videoagent run --mode workflow` or `videoagent run --mode light` to switch modes for one run.

#### Chat with a model that accepts images

For example, to use [GPT-4o mini on Infron](https://infron.ai/models/openai/gpt-4o-mini), set `INFRON_API_KEY` in your shell. In `environment/config/config.yml`, replace the top-level `provider` and `models` entries with the following.

```yaml
provider:
  base_url: https://llm.onerouter.pro/v1
  api_key_env: INFRON_API_KEY
  video_input: frames
models:
  agent: openai/gpt-4o-mini
  video_understanding: openai/gpt-4o-mini
  transcription: local:base
  speech: none
```

Run `videoagent run --mode light --harness chat --video clip.mp4 --prompt "Describe the scene changes."` With `video_input: frames`, FFprobe and FFmpeg sample up to eight JPEGs locally. Only these images and the conversation text go to the model. Audio and motion between samples are omitted. The 16 MiB clip limit still applies. Local transcription separately requires `faster-whisper`.

#### Find and preview shots

From your project directory, run `videoagent scenes clip.mp4` to list shot IDs and source timestamps. This command needs only the Python package, FFmpeg (with `scdet`) and FFprobe. It requires no API key or Pi installation.

```bash
videoagent scenes clip.mp4 --threshold 10 --min-duration 1
videoagent run --mode light --video clip.mp4 --prompt "Find the cuts, inspect the second shot, and export just that shot as preview.mp4."
```

Pi uses `detect_scenes` and `get_scene` to inspect cuts and select clips. A cut marks a visual change, not necessarily a new story scene. Shot boundaries are cached in `.videoagent/memory/` and recomputed when the source or detection settings change. Pi sends tool results, including any requested frames, to OpenRouter.

#### Find a clip by dialogue

```bash
videoagent index interview.mp4 --mode transcript
videoagent search-transcript "the turning point" --video interview.mp4
videoagent run --mode light --video interview.mp4 --prompt "Find the line about 'the turning point' and add the matching clip to selects.timeline."
```

Omit `--mode transcript` to also describe shots from sampled frames, or use `--mode visual` for descriptions alone. Indexing uses your configured models and saves each completed part in `.videoagent/memory/`. Repeat the command to resume. Transcription requires segment timestamps (`verbose_json` or local `faster-whisper`).

`search-transcript` runs offline and shows the source time range of each matching speech segment. Omit `--video` to search all indexed videos in the project. In Pi, `index_video` builds the same index, `get_scene` reads cached descriptions and dialogue, and `search_transcript` returns clips ready for the timeline.

#### Search by meaning or by example

```bash
videoagent index coast.mp4 --mode visual
videoagent search-video "waves breaking on a rocky shore" --video coast.mp4
videoagent similar-shots coast.mp4 SCENE_ID --limit 3
```

Replace `SCENE_ID` with an ID from the search results. Omit `--video` to search across indexed videos, or add `--workspace` to find similar shots in other videos. The agent tools `search_video` and `find_similar_shots` return ranked clips with source timestamps.

Semantic search sends the query and uncached shot descriptions or dialogue to `models.embedding` (default: `qwen/qwen3-embedding-8b`) and caches shot vectors locally. Similarity search reranks these results by frame color and layout. Use `--mode semantic` to skip frame comparison, or `--mode visual` to compare frames offline after `videoagent scenes`, with no model calls.

### Workflow Mode

```
GPU Memory: 8GB  
OS: Linux, Windows
```

#### Install from PyPI

In a Python 3.10 environment, install the core application and initialize a workspace:

```bash
python -m pip install videoagent
mkdir videoagent-workspace
cd videoagent-workspace
videoagent init
```

Configure your providers in `environment/config/config.yml` and run `videoagent run` from the workspace. Install FFmpeg for video processing. Workflows that use local models also need the corresponding tools, runtime dependencies and model weights.

### 📥 **Clone and Install the Full Media Environment**

```bash
git clone https://github.com/HKUDS/VideoAgent.git
cd VideoAgent
conda create --name videoagent python=3.10
conda activate videoagent
conda install -y -c conda-forge pynini==2.1.5 ffmpeg
pip install -r requirements.txt
```

You can use this checkout as the workspace for either `videoagent run` or `python main.py`. The full dependency list is in `requirements-runtime.txt`. Download only the model weights needed by the workflow you intend to run.

### 📦 **Model Download**

```bash
# Download CosyVoice
cd tools/CosyVoice
huggingface-cli download PillowTa1k/CosyVoice --local-dir pretrained_models
```

```bash
# Download fish-speech
cd tools/fish-speech
huggingface-cli download fishaudio/fish-speech-1.5 --local-dir checkpoints/fish-speech-1.5
```

```bash
# Download seed-vc
cd tools/seed-vc
huggingface-cli download PillowTa1k/seed-vc --local-dir checkpoints
```

```bash
# Download DiffSinger
cd tools/DiffSinger
huggingface-cli download PillowTa1k/DiffSinger --local-dir checkpoints
```

```bash
# Download Whisper
cd tools
huggingface-cli download openai/whisper-large-v3-turbo --local-dir whisper-large-v3-turbo
```

```bash
# Make sure git-lfs is installed (https://git-lfs.com)
git lfs install
```

```bash
# Download ImageBind
cd tools
mkdir .checkpoints
cd .checkpoints
wget https://dl.fbaipublicfiles.com/imagebind/imagebind_huge.pth
```

**🌟 Multiple models are available for your convenience; you may wish to download only those relevant to your project.**


<table>
  <tr>
    <th align="center">Feature Type</th>
    <th align="center">Video Demo</th>
    <th align="center">Required Models</th>
  </tr>
  <tr>
    <td align="center">Cross Talk</td>
    <td align="center">English Stand-up Comedy to Chinese Crosstalk</td>
    <td align="center">CosyVoice, Whisper, ImageBind</td>
  </tr>
  <tr>
    <td align="center">Talk Show</td>
    <td align="center">Chinese Crosstalk to English Stand-up Comedy</td>
    <td align="center">CosyVoice, Whisper, ImageBind</td>
  </tr>
  <tr>
    <td align="center">MAD TTS</td>
    <td align="center">Xiao-Ming-Jian-Mo(小明剑魔) Meme</td>
    <td align="center">fish-speech</td>
  </tr>
  <tr>
    <td align="center">MAD SVC</td>
    <td align="center">AI Music Videos</td>
    <td align="center">DiffSinger, seed-vc, Whisper, ImageBind</td>
  </tr>
  <tr>
    <td align="center">Rhythm</td>
    <td align="center">Spider-Man: Across the Spider-Verse</td>
    <td align="center">Whisper, ImageBind</td>
  </tr>
  <tr>
    <td align="center">Comm</td>
    <td align="center">Commentary Video</td>  
    <td align="center">CosyVoice, Whisper, ImageBind</td>
  </tr>
  <tr>
    <td align="center">News</td>
    <td align="center">Tech News: OpenAI's GPT-4o Image Generation Release</td>
    <td align="center">CosyVoice, Whisper, ImageBind</td>
  </tr>
  <tr>
    <td align="center">Video QA/Summarization</td>
    <td align="center">Dune 2 Movie Cast Update Podcast</td>
    <td align="center">Whisper</td>
  </tr>
</table>

</div>

### 🤖 **Workflow Mode LLM Configuration**

```bash
# VideoAgent\environment\config\config.yml
# Applicable scenarios and LLM configuration
# Claude is required as it powers the Agentic Graph Router 
llm:
  # Video Remixing/TTS/SVC/Stand-up/CrossTalk
  deepseek_api_key: ""  
  deepseek_base_url: ""  

  # Agentic Graph Router/TTS/SVC/Stand-up/CrossTalk
  claude_api_key: ""  
  claude_base_url: ""

  # Video Editing/Overview/Summarization/QA/Commentary Video
  gpt_api_key: ""  
  gpt_base_url: ""  

  # MLLM for caption and fine-grained video understanding
  gemini_api_key: ""  
  gemini_base_url: ""  
```

### 🎯 **Usage**

```bash
# From a workspace configured for Workflow Mode:
videoagent run
# The console will output:
User Requirement: ...
# Requirement Example:
# 1. I need to create a reworded version of an existing video where the speech content is modified while maintaining the original speaker's voice. The video should have the same visuals as the original, but with updated dialogue that follows my specific requirements.
# 2. I have a standup comedy script that I'd like to turn into a professional-looking video. I need the script to be performed with good comedic timing and audience reactions, then matched with relevant video footage to create a complete standup comedy special. I already have a reference script and some footage I want to use for the video.
```
The current LLM selections are optimized for each function.

You can also adjust the model names in `VideoAgent\environment\config\llm.py` if needed.

---

## 🔮Demos

<table>
<tr>
<td align="center" width="33%">
<a href="https://www.bilibili.com/video/BV1C9Z6Y3ESo/" target='_blank'><img src="assets/spiderman_cover.png" width="100%"></a>
Movie Edits
</td>
<td align="center" width="33%">
<a href="https://www.bilibili.com/video/BV1ucZ6YmEBU/" target='_blank'><img src="assets/masterma_cover.png" width="100%"></a>
Meme Videos
</td>
<td align="center" width="33%">
<a href="https://www.bilibili.com/video/BV1t8ZCYsEeA/" target='_blank'><img src="assets/airencuoguo_cover.png" width="100%"></a>
Music Videos
</td>
</tr>
<tr>
<td align="center" width="33%">
<a href="https://www.bilibili.com/video/BV1ucZ6YmESg/" target='_blank'><img src="assets/adapted_crosstalk_cover.png" width="100%"></a>
Verbal Comedy Arts
</td>
<td align="center" width="33%">
<a href="https://www.bilibili.com/video/BV1TmZ6YjEvV/" target='_blank'><img src="assets/joylife_cover.png" width="100%"></a>
Commentary Video
</td>
<td align="center" width="33%">
<a href="https://www.bilibili.com/video/BV12mZ6YLEqW/" target='_blank'><img src="assets/openai_news_cover.png" width="100%"></a>
Video Overview
</td>
</tr>
</table>

For additional demo usage details, please refer to:  
👉 [Demos Documentation](demos_documents.md)


You can find more fun videos on our Bilibili channel here:  
👉 [Bilibili Homepage](https://space.bilibili.com/3546868449544308)  
Feel free to check it out for more entertaining content! 😊


**Note**: All videos are used for research and demonstration purposes only. The audio and visual assets are sourced from the Internet. Please contact us if you believe any content infringes upon your intellectual property rights.

---

## 💖**Acknowledgments**

We express our deepest gratitude to the numerous individuals and organizations that have made VideoAgent possible. This framework stands on the shoulders of giants, benefiting from the collective wisdom of the open-source community and the groundbreaking work of researchers worldwide.

### 🔧 **Open-Source Community and Service Providers**

- [CosyVoice](https://github.com/FunAudioLLM/CosyVoice)
- [Fish Speech](https://github.com/fishaudio/fish-speech)
- [Seed-VC](https://github.com/Plachtaa/seed-vc)
- [DiffSinger](https://github.com/MoonInTheRiver/DiffSinger)
- [VideoRAG](https://github.com/HKUDS/VideoRAG)
- [ImageBind](https://github.com/facebookresearch/ImageBind)
- [Whisper](https://github.com/openai/whisper)
- [Librosa](https://github.com/librosa/librosa)


### 🎨 **Content Creators and Inspiration**

Our work has been significantly enriched by the creative contributions of content creators across various platforms. We acknowledge:

- 🎬 **Content Creators**: The talented creators behind the original video content used for testing and demonstration
- 🎭 **Comedy Artists**: Those whose work inspired our cross-cultural adaptations  
- 🎥 **Filmmakers**: The production teams behind the movies and TV shows featured in our demos

**⚠️ Note**: All content used in our demonstrations is for research purposes only. We deeply respect the intellectual property rights of all content creators and welcome any concerns or feedback regarding content usage.

---

<div align="center">
<img src="https://visitor-badge.laobi.icu/badge?page_id=HKUDS.Open-NotebookLM&style=for-the-badge&color=00d4ff" alt="Visitors">
</div>
