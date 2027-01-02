<div align="center">

<img src="./assets/logo_new.png" width="30%" alt="VideoAgent">

<!-- # Open Agentic Video Intelligence -->
<br>

**🌟 全面视频智能：<br> 集理解、编辑和生成于一体的框架**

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

## 最新动态

- **[2027.01.01]** **Light Mode** 加快了长视频九宫格预览的生成速度 [#22](https://github.com/HKUDS/VideoAgent/pull/22)，并支持竖屏（9:16）和方形（1:1）导出 [#21](https://github.com/HKUDS/VideoAgent/pull/21)。
- **[2026.12.22]** **Light Mode** 现已支持视频语义检索。用自然语言在多段素材中查找画面，按参考镜头寻找相似片段，并将结果直接用于剪辑。
- **[2026.12.21]** **Light Mode** 现已支持为镜头描述和带时间码的台词建立索引。搜索一句台词，即可定位对应片段并将其加入时间轴。
- **[2026.12.20]** **Light Mode** 现已支持 Ollama、vLLM、LM Studio 等提供的 OpenAI 兼容接口，并可通过 `faster-whisper` 在本地转写语音。[#20](https://github.com/HKUDS/VideoAgent/pull/20)
- **[2026.12.16]** 新增本地镜头检测命令 `videoagent scenes`。在 Light Mode 中，可以让 [Pi](https://pi.dev/) 查看指定镜头并加入时间轴，无需切割原视频。
- **[2026.12.15]** **Light Mode** 现已默认使用 **[Pi](https://pi.dev/)**。你可以用自然语言描述剪辑需求，预览效果并导出成片，原始素材保持不变。
- **[2026.12.14]** 推出 **Light Mode**。仅需一个 [OpenRouter](https://openrouter.ai/) API Key，即可实现视频理解、语音转写与旁白合成，无需本地 GPU 或下载模型权重。原有框架完整保留在 [Workflow Mode](#workflow-mode)。

## 🚀 主要功能


🧠 - **理解视频内容**<br>
通过先进的多模态智能功能，对视频媒体进行深入分析、摘要提取和洞察挖掘。

✂️ - **编辑视频片段**<br>
提供直观的工具，用于组装、剪辑和重新配置内容，并无缝集成工作流。

🎨 - **重塑创意视频**<br>
利用生成技术，通过 AI 驱动的创意辅助功能，制作全新的、富有想象力的视频内容。

🔧 - **多模态代理框架**<br>
通过集成多模态 AI 的框架，提供全面的视频智能，提升性能。

🚀 - **自然语言无缝体验**<br>
通过纯对话式 AI 改变视频交互和创作方式——无需复杂界面或技术专业知识，只需与 VideoAgent 进行自然对话即可。

---
## 📑 目录

- [🌟 系统概述](#系统概述)
- [🔧 评估](#评估)
- [🚀 快速入门](#快速入门)
- [🔮 示例](#示例)
- [💖 致谢](#致谢)


### 🔥 **为什么选择 VideoAgent？**

| 🧠 **易于使用** | 🚀 **无限创意** | 🎨 **高质量** |
|:---:|:---:|:---:|
| 一键式视频创作 | 任意想法皆可成片 | 人类级别的视频制作 |
| 将您的想法转化为专业视频 | 针对独特创意自动生成工作流程 | 提供符合专业标准的视频 |

---

## 🌟 系统概述

我们的系统为自动化视频处理引入了三项关键创新。**意图分析** 捕捉用户指令之外的显性和隐性子意图。**自主工具使用与规划** 采用图驱动的工作流生成和自适应反馈循环，实现代理的自动化编排。**多模态理解** 将原始输入转化为语义对齐的视觉查询，以增强检索能力。

### 🧠 **意图分析**

- 🔍 VideoAgent 智能地 **分解用户指令**，识别 **显性和隐性子意图**，捕捉用户可能未明确表达的细微需求。这种高级解析确保了对用户目标的 **全面理解**，而不仅仅是表面命令。

- 🎯 通过 **意图到代理的映射机制**，系统识别出多代理框架中需要哪些功能。这种方法确保了 **高效的组件激活**，同时避免不必要的计算开销，从而实现 **最佳任务执行**。

### 🔧 **自主工具使用与规划**

- ⚙️ **图驱动框架** 自动将用户意图转化为 **可执行的工作流**。系统动态选择合适的代理并构建最佳执行序列。节点代表工具能力，边定义复杂视频任务的连接。

- 🔄 自适应反馈循环通过 **两步自我评估** 不断优化规划过程。这确保了强大的 **自动化决策** 和无缝执行。系统在整个任务生命周期中 **自我纠正** 并优化性能。

### 🎬 **多模态理解**

- 📋 **分镜代理** 将原始用户输入转化为 **优化的视觉查询**。它首先分析预标注的视频素材库，了解可用资源。这一基础分析确保系统知道哪些内容可用于查询处理。

- 💡 代理然后将用户输入 **分解为细粒度的子查询**，这些查询在视觉和语义上都对齐。这种复杂的分解通过将用户意图与数据库中最相关的视觉内容匹配，从而实现 **增强的视频检索**。

<div align="center">

<img src='./assets/framework.jpg' />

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

---

## 🔧 评估
我们在多个维度进行了广泛的实验，以验证 VideoAgent 在解决关键挑战方面的有效性。

### 通过工作流构建实现无限创造力

为了评估 VideoAgent 通过自动工作流构建实现的**无限创造力**，我们在三个骨干模型上比较了五个广泛适用的智能体。我们的研究结果表明，VideoAgent 在音频和视频数据集上显著优于其他基线模型，展示了其通过图结构引导和专用自我评估反馈驱动的自我反思实现的**创意工作流生成能力**。此外，我们观察到 VideoAgent 在 Claude 3.7 骨干模型下表现出优越且更稳定的**创意性能**，相较于 GPT-4o 和 Deepseek-v3，而其他基线方法在不同骨干模型间表现出波动。这突出了 VideoAgent 通过自动构建多样化且有效的工作流来**释放无限创造力**的能力，这些工作流能够适应各种用户需求，更强大的 LLM 能够实现更深层的理解并为复杂的图任务提供更稳健的创意解决方案。

<div align="center">
    <img src='./assets/eval1_audio_new.png' /><br>
    <img src='./assets/eval1_video_new.png' /><br>
</div>

### 卓越的多模态理解能力

为了验证我们的多模态理解能力，我们使用混排字幕查询进行了文本到视频检索实验。评估采用三个指标来评估我们模型检索相应视觉内容的能力：召回率通过比较检索到的片段中点与真实位置来衡量模型正确重新排序混排视频片段的能力；基于嵌入匹配的分数评估生成视频与高级字幕摘要之间的粗粒度对齐；交并比通过计算时间重叠与检索间隔和真实间隔之间总覆盖范围的比率来量化片段级别的时间对齐准确性。实验结果表明，我们的方法能够检索到更准确的视频片段，从而展示了我们精确的多模态理解能力。

<div align="center">
    <img src='./assets/eva2.png' /><br>
</div>

### 更多迭代，更好性能

我们通过分析反思轮次对性能的影响来研究 VideoAgent 的迭代优化能力。通过在两个数据集上使用三个 LLM 骨干模型进行工作流组合的综合超参数实验，我们展示了 VideoAgent 的**显著自我改进能力**。结果表明，虽然早期迭代产生基线结果，但我们系统的**自适应反思机制**推动每个后续轮次的显著性能提升。VideoAgent 在所有测试配置中实现了**一致的工作流组合成功率 0.95**，展示了其**强大的自我纠错能力**和**可靠的高质量输出**，无论底层 LLM 骨干模型如何。

<div align="center">
    <div style="display: flex; justify-content: center; width: 80%; flex-wrap: nowrap;">
        <img src='./assets/eva3.jpg' style="margin: 0 5px; width: 400px;" />
	<img src='./assets/eva4.jpg' style="margin: 0 5px; width: 400px;" />
    </div>
</div>

---

## 🚀 快速入门


### Light Mode（OpenRouter）

Light Mode 默认使用 **[Pi Agent](https://pi.dev/)**。DeepSeek Flash 负责规划剪辑和查看画面，视频与音频片段由独立的多模态模型分析。剪辑先保存到时间轴，再由 FFmpeg 在本地预览和导出，不修改原素材，无需 GPU 或下载模型权重。

请准备 Python 3.10+、Node.js 22.19+、npm、FFmpeg（含 libx264 和 drawtext）和 FFprobe，在当前源码目录安装，并在终端设置 `OPENROUTER_API_KEY`。PyPI 0.1.0 尚不包含 Light Mode。

```bash
python -m pip install -e .
videoagent setup-pi
cd /path/to/your/video-project
videoagent run --mode light
videoagent run --mode light --video clip.mp4 --prompt "总结这段视频的主要场景。"
videoagent run --mode light --allow-media --prompt "截取 clip.mp4 的前 5 秒，检查预览后导出 cut.mp4。"
videoagent run --mode light --resume
```

建议在独立的项目目录中运行。Pi 可以读写工作区文档，提示词和工具结果会发送给 OpenRouter。`/video clip.mp4` 授权下一次提问分析指定视频；`--allow-media` 允许分析工作区内的素材和预览。会话中使用的画面和文本可能保存在本地。`/tools` 查看工具，`/transcribe audio.wav` 转写语音，`/speak 你好` 合成旁白，`/exit` 退出。

使用 `videoagent run --mode light --harness chat` 可切换到无需 Node.js 的 Python 对话模式。直接发送视频时无需 FFmpeg。

在新目录运行 `videoagent init --mode light`，或在已有工作区的 `environment/config/config.yml` 中设置 `mode: light`。模型可参考[配置模板](environment/config/config.example.yml)中的 `models` 修改。未指定模式时默认使用 **Workflow Mode**。运行 `videoagent run --mode workflow` 或 `videoagent run --mode light` 可临时切换模式，仅对本次运行生效。

#### 用支持图片输入的模型分析视频

以 [Infron 上的 GPT-4o mini](https://infron.ai/models/openai/gpt-4o-mini) 为例。在终端设置 `INFRON_API_KEY`，然后用以下内容替换 `environment/config/config.yml` 中顶层的 `provider` 和 `models` 配置。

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

执行 `videoagent run --mode light --harness chat --video clip.mp4 --prompt "描述场景变化"`。启用 `video_input: frames` 后，程序使用 FFprobe 和 FFmpeg 在本地最多抽取 8 张 JPEG 图片。模型只收到这些图片和对话文本，无法听到音轨或看到采样间隔内的动作。片段仍限 16 MiB。本地转写需另装 `faster-whisper`。

#### 查找和预览镜头

在项目目录中运行 `videoagent scenes clip.mp4`，即可查看镜头编号和原片时间码。这条命令只需要 Python 包、FFmpeg（含 `scdet`）和 FFprobe，无需 API Key 或安装 Pi。

```bash
videoagent scenes clip.mp4 --threshold 10 --min-duration 1
videoagent run --mode light --video clip.mp4 --prompt "检测切点，查看第二个镜头，只把这个镜头导出为 preview.mp4。"
```

Pi 通过 `detect_scenes` 和 `get_scene` 查找镜头、查看画面并选取片段。切点表示画面变化，不一定对应剧情场景切换。镜头边界缓存在 `.videoagent/memory/`，原片或检测参数变化时会重新计算。Pi 会将工具结果（包括按需提取的画面）发送给 OpenRouter。

#### 按台词查找片段

```bash
videoagent index interview.mp4 --mode transcript
videoagent search-transcript "转折点" --video interview.mp4
videoagent run --mode light --video interview.mp4 --prompt "找到提到「转折点」的那句台词，把对应片段加入 selects.timeline。"
```

省略 `--mode transcript` 会同时抽帧生成镜头描述，使用 `--mode visual` 则只生成镜头描述。索引使用已配置的模型，每完成一段就保存到 `.videoagent/memory/`，中断后重复运行即可续建。转写模型需要支持分段时间码（`verbose_json` 或本地 `faster-whisper`）。

`search-transcript` 可离线检索，返回每段匹配台词在原片中的起止时间。省略 `--video` 可搜索项目内所有已索引的视频。Pi 通过 `index_video` 建立同一份索引，用 `get_scene` 读取镜头描述和台词，`search_transcript` 返回的片段可以直接加入时间轴。

#### 按语义或参考镜头检索

```bash
videoagent index coast.mp4 --mode visual
videoagent search-video "海浪拍打礁石" --video coast.mp4
videoagent similar-shots coast.mp4 SCENE_ID --limit 3
```

将 `SCENE_ID` 替换为搜索结果中的镜头编号。省略 `--video` 可搜索项目内所有已索引的视频；添加 `--workspace` 可跨视频查找相似镜头。Agent 工具 `search_video` 和 `find_similar_shots` 会按相关度返回带原片时间码的片段。

语义检索会将查询和未缓存的镜头描述或台词发送给 `models.embedding`（默认 `qwen/qwen3-embedding-8b`），并在本地缓存镜头向量。相似镜头检索默认结合画面颜色和构图重新排序。使用 `--mode semantic` 只比较语义；使用 `--mode visual` 则只需先运行 `videoagent scenes`，即可离线比较画面，无需调用模型。

### Workflow Mode

#### 从 PyPI 安装

在 Python 3.10 环境中安装核心程序，并初始化工作区。

```bash
python -m pip install videoagent
mkdir videoagent-workspace
cd videoagent-workspace
videoagent init
```

在 `environment/config/config.yml` 填写模型配置，再从工作区运行 `videoagent run`。处理视频需要 FFmpeg。使用本地模型的工作流还需准备对应工具、运行依赖和模型权重。

### 📥 **克隆源码并安装完整媒体环境**


```bash
git clone https://github.com/HKUDS/VideoAgent.git
cd VideoAgent
conda create --name videoagent python=3.10
conda activate videoagent
conda install -y -c conda-forge pynini==2.1.5 ffmpeg
pip install -r requirements.txt
```

可以把源码目录作为工作区，运行 `videoagent run` 或 `python main.py`。完整依赖清单在 `requirements-runtime.txt`，模型权重按实际使用的工作流下载即可。


### 📦 **模型下载**


```bash
# 下载 CosyVoice
cd tools/CosyVoice
huggingface-cli download PillowTa1k/CosyVoice --local-dir pretrained_models
```


```bash
# 下载 fish-speech
cd tools/fish-speech
huggingface-cli download fishaudio/fish-speech-1.5 --local-dir checkpoints/fish-speech-1.5
```


```bash
# 下载 seed-vc
cd tools/seed-vc
huggingface-cli download PillowTa1k/seed-vc --local-dir checkpoints
```


```bash
# 下载 DiffSinger
cd tools/DiffSinger
huggingface-cli download PillowTa1k/DiffSinger --local-dir checkpoints
```


```bash
# 下载 Whisper
cd tools
huggingface-cli download openai/whisper-large-v3-turbo --local-dir whisper-large-v3-turbo
```


```bash
# 确保已安装 git-lfs (https://git-lfs.com )
git lfs install
```


```bash
# 下载 ImageBind
cd tools
mkdir .checkpoints
cd .checkpoints
wget https://dl.fbaipublicfiles.com/imagebind/imagebind_huge.pth
```

**🌟 为了您的方便，我们提供了多个模型；您可以根据项目需要选择性下载相关模型。**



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


### 🤖 **Workflow Mode 的 LLM 配置**

```bash
# VideoAgent\environment\config\config.yml 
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

### 🎯 **使用方法**


```bash
# 在已配置 Workflow Mode 的工作区运行
videoagent run
# 控制台将输出：
User Requirement: ...
# 示例需求：
# 1. 我需要创建一个现有视频的改写版本，其中语音内容被修改，但保持原说话者的语音。视频应与原视频视觉相同，但根据我的具体要求更新对话。
# 2. 我有一段脱口秀脚本，想将其制作成专业外观的视频。我需要脚本以良好的喜剧节奏和观众反应进行表演，然后与相关视频片段匹配，制作一个完整的脱口秀特别节目。我已经有一个参考脚本和一些想使用的视频片段。
```

---
## 🔮 示例

<table>
<tr>
<td align="center" width="33%">
<a href="https://www.bilibili.com/video/BV1C9Z6Y3ESo/ " target='_blank'><img src="assets/spiderman_new.jpg" width="100%"></a>
电影剪辑
</td>
<td align="center" width="33%">
<a href="https://www.bilibili.com/video/BV1ucZ6YmEBU/ " target='_blank'><img src="assets/masterma_cover.png" width="100%"></a>
表情包视频
</td>
<td align="center" width="33%">
<a href="https://www.bilibili.com/video/BV1t8ZCYsEeA/ " target='_blank'><img src="assets/airencuoguo_cover.png" width="100%"></a>
音乐视频
</td>
</tr>
<tr>
<td align="center" width="33%">
<a href="https://www.bilibili.com/video/BV1ucZ6YmESg/ " target='_blank'><img src="assets/adapted_crosstalk_cover.png" width="100%"></a>
语言喜剧艺术
</td>
<td align="center" width="33%">
<a href="https://www.bilibili.com/video/BV1TmZ6YLEqV/ " target='_blank'><img src="assets/joylife_cover.png" width="100%"></a>
解说视频/小说改编视频
</td>
<td align="center" width="33%">
<a href="https://www.bilibili.com/video/BV12mZ6YLEqW/ " target='_blank'><img src="assets/openai_news_cover.png" width="100%"></a>
视频概览
</td>
</tr>
</table>


有关更多示例使用细节，请参考： 
👉 [Demos Documentation](demos_documents.md)

您可以在我们的 Bilibili 频道上找到更多有趣的视频： 
👉 [Bilibili Homepage](https://space.bilibili.com/3546868449544308)  
欢迎随时查看更多精彩内容！😊


**注意**：所有视频仅用于研究和演示目的。音频和视觉素材来源于互联网。如果您认为某些内容侵犯了您的知识产权，请联系我们。


---

## 💖 **致谢**

我们要向许多使 VideoAgent 成为可能的个人和组织表达最深切的感谢。这一框架建立在巨人的肩膀上，受益于开源社区的集体智慧和全球研究人员的开创性工作。

### 🔧 **开源社区与服务提供商**

- [CosyVoice](https://github.com/FunAudioLLM/CosyVoice )
- [Fish Speech](https://github.com/fishaudio/fish-speech )
- [Seed-VC](https://github.com/Plachtaa/seed-vc )
- [DiffSinger](https://github.com/MoonInTheRiver/DiffSinger )
- [VideoRAG](https://github.com/HKUDS/VideoRAG )
- [ImageBind](https://github.com/facebookresearch/ImageBind )
- [Whisper](https://github.com/openai/whisper )
- [Librosa](https://github.com/librosa/librosa )

### 🎨 **内容创作者与灵感来源**

我们的工作得益于各种平台上内容创作者的创造性贡献。我们感谢：

- 🎬 **内容创作者**：用于测试和演示的原始视频内容的创作者
- 🎭 **喜剧演员**：启发我们跨文化改编的艺术家们
- 🎥 **电影制作人**：出现在我们示例中的电影和电视剧的制作团队

**⚠️ 注意**：我们示例中使用的所有内容仅用于研究目的。我们深切尊重所有内容创作者的知识产权，并欢迎任何关于内容使用的关切或反馈。
