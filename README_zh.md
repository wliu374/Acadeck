<div align="center">

# Acadeck

**把论文变成 100% 原生可编辑、直挂官方母版的 `.pptx` 演示文稿 —— 自带第一人称逐字演讲稿与自动化视觉质检。**

[English](README.md) | [简体中文](README_zh.md)

[![License: Apache-2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)

</div>

---

## 简介

市面上大多数 AI PPT 工具导出来往往是改不了字的整页截图，套不上学校或机构的官方 `.pptx` 母版，抽论文 PDF 插图容易把矢量坐标轴抽碎，版面也充斥着花哨的装饰性方框。

**Acadeck** 基于开源项目 [MemSlides](https://github.com/huohua325/Memslides)（[arXiv:2606.17162](https://arxiv.org/abs/2606.17162)，Apache-2.0）扩展而来。它直接挂载你自己的真实 `.pptx` 母版，将本机 Office 云字体注入无头 Chrome 以消除导进 PowerPoint 后的换行溢出，自动清洗论文插图与实验视频，为每页生成上台可直接念的逐字演讲稿，并在导出前对每个模块强制执行 15+ 项自动化视觉质检。

> **当前定位：** 目前主要面向「论文（`.pdf` / `.docx`，可选附带实拍照片与视频）→ 可编辑 `.pptx`」场景；后续计划逐步扩展到科研笔记、大纲和代码仓库等更多输入形态。上台前仍建议花 5–10 分钟人工核对科学结论与细节。

---

## 工作流架构

<p align="center">
  <img src="assets/workflow_zh.png" alt="Acadeck 五步工作流架构图：任意 AI Coding Agent 串联本地确定性 Python 脚本与多阶段推理" width="100%" />
</p>

> **为什么要保留这套脚本与规范，而不是直接让大模型裸做？** 实际使用时你**完全不需要手动敲这 5 步**——直接交给任意 AI Coding Agent（Claude Code、Codex CLI、Cursor、Antigravity、Gemini CLI 等）一句话全自动串联即可。仓库里的三件套（确定性脚本 `runner/*.py` + 两阶段流程提示词 `runner/stage*.md` + 视觉排版规范 `skills/slide-layout-design/SKILL.md`）相当于给 Agent 装上护栏，避免 PDF 坐标轴抽碎、Chrome 与 PowerPoint 字体换行漂移、漏掉实验结果或满屏 AI 卡片。

---

## 相比上游 MemSlides 的核心升级

| 维度 | 上游原版 MemSlides | Acadeck（本仓库） |
| --- | --- | --- |
| **母版直挂 & PowerPoint 高保真** | 通用 HTML 转 PPTX；Chrome 与 PowerPoint 字体度量易偏差导致换行溢出。 | 直接挂载真实母版，注入本机 Office CloudFonts（如 `Aptos`），合并同级列表文本框，严格按 OOXML `lnL/lnR/lnT/lnB` 写三线表，并支持原生可播放 `<video>`。 |
| **科研 PDF 插图与视频预处理** | 基础抽图易拆碎矢量坐标轴/图例，或残留白边、水印与视频黑边。 | 220-DPI 复合渲染 PDF 插图、去竖向水印、自动裁白边与 `(a)/(b)` 角标，并用 `ffmpeg` 裁视频黑边及抽封面帧。 |
| **排版 Skill 与大模型配图** | 通用幻灯片提示词。 | 新增 `skills/slide-layout-design/SKILL.md`：等宽 50/50 柔和异色对比面板、长宽比路由、大模型自动生成 SVG 概念图与高清重绘图例、投影级三线表（`22–25px`）。 |
| **因果叙事与 Results 全覆盖** | 常规文稿改写。 | 因果故事线 + 强制覆盖所有 Results 子节、主图与定量表 + 每页第一人称逐字演讲稿。 |
| **分模块自动化视觉质检** | 基础版式检查。 | `runner/audit_slides.py` 逐模块强制执行 15+ 项确定性检查，不通过直接打回重修。 |
| **内置可选风格档** | 需从零交互积累偏好。 | 内置蒸馏好的低密度风格档（`taste_profiles/user_v3/`，中位数 ~16 词/页）及 `runner/induct_taste.py`，不加 `--profile` 即纯中性模式。 |

更多工程细节见 [UPGRADE_NOTES.md](UPGRADE_NOTES.md)。

---

## 真实效果展示

以下示例均由本工作流搭配 **Claude Opus 5.5** 生成（工作流本身不绑定特定模型），直接挂载真实高校 `.pptx` 母版导出，并由 **Microsoft PowerPoint 原生渲染**（零人工手动修图）。当原论文缺少概念示意图或期刊图例太小时，**大模型会自动绘制 PPT 兼容的矢量 SVG 示意图、方法流程图，并重绘高清图例**。*（为了保持 `git clone` 轻量快速，完整示例 `.pptx` 不直接存入 Git 历史。）*

### 案例 1 — 精准农业 / 无人机遥感估产
*论文：Forage biomass estimation using UAV-based remote sensing and machine learning（26 页原生可编辑 `.pptx` + 逐字演讲稿）*

<table>
  <tr>
    <td width="50%">
      <img src="assets/examples/biquan_03_background_panels.png" alt="背景与大模型生成概念图：等宽 50/50 柔和对比面板与牧草采样矢量示意图" />
      <br /><sub><strong>背景与大模型生成示意图：</strong>等宽 50/50 柔和异色对比面板 + <em>大模型自动绘制的矢量 SVG 概念图</em>，直观对比随机采样 vs 样线采样漏掉稀疏斑块的痛点（并自动标注示意免责声明）。</sub>
    </td>
    <td width="50%">
      <img src="assets/examples/biquan_19_anova_table.png" alt="高可读性学术三线方差分析表" />
      <br /><sub><strong>投影级标准三线表：</strong><code>22–25px</code> 大字号原生 PowerPoint 三线 ANOVA 表，严格 OOXML 边框、高亮显著项并贴合附注。</sub>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <img src="assets/examples/biquan_21_maps_legend.png" alt="多图层空间分布结果与大模型重绘高清图例" />
      <br /><sub><strong>多图层空间图 + 大模型重绘图例：</strong>上下严格对齐的 RGB / NDVI / 生物量分布图，右侧 <em>色带、比例尺与指北针全部由大模型重绘为高清矢量/HTML</em>，彻底解决原论文图例糊成马赛克的问题。</sub>
    </td>
    <td width="50%">
      <img src="assets/examples/biquan_22_sampling_table.png" alt="大图与三线表结合：全宽 NDVI 分布图搭配完整分位数三线表" />
      <br /><sub><strong>空间图 + 定量三线表结合：</strong>全宽 NDVI 分布图搭配高可读学术三线表与精炼结论。</sub>
    </td>
  </tr>
</table>

### 案例 2 — 癌症生物学 / 空间多组学
*论文：Spatial Mapping of the Precancer-to-Cancer Transition in Breast and Prostate（22 页原生可编辑 `.pptx` + 逐字演讲稿）*

<table>
  <tr>
    <td width="50%">
      <img src="assets/examples/xinhao_07_workflow_diagram.png" alt="大模型生成的双轨实验方法流程图" />
      <br /><sub><strong>大模型生成方法流程图：</strong>直接从论文 Methods 提炼并生成双轨实验管线（3D 光片显微 vs 连续切片多组学重建），全部转为原生可编辑形状与底部对比解读面板。</sub>
    </td>
    <td width="50%">
      <img src="assets/examples/xinhao_10_3d_lightsheet.png" alt="3D 光片荧光成像结果页" />
      <br /><sub><strong>图主导结果页：</strong>220-DPI 复合 PDF 提取，精细的 3D 坐标轴与荧光标注清晰无碎裂。</sub>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <img src="assets/examples/xinhao_12_serial_sections.png" alt="全景 3D 连续切片图搭配平台汇总三线表" />
      <br /><sub><strong>摘要表 + 全景 3D 图混排：</strong>按长宽比自动路由版式，上方精炼结论配三线平台汇总表，下方铺满全景 3D 组织重建图。</sub>
    </td>
    <td width="50%">
      <img src="assets/examples/xinhao_17_protein_validation.png" alt="蛋白验证三线表与 CODEX/IF 荧光显微图并排展示" />
      <br /><sub><strong>三线表 + 显微图并排：</strong>高亮关键行的标准学术三线表与 CODEX/IF 荧光图精准对齐。</sub>
    </td>
  </tr>
</table>

---

## 快速上手

### 1. 环境安装
推荐环境：**Python 3.11+**、**Playwright Chromium**、**PyMuPDF**、**python-pptx**、**Pillow**，以及可选的 **ffmpeg**（用于实拍视频去黑边）。完整系统依赖说明见 [docs/INSTALL.md](docs/INSTALL.md)。

```bash
git clone https://github.com/wliu374/acadeck.git
cd acadeck

python -m venv .venv
# 激活虚拟环境后安装依赖：
pip install -e ".[dev,research]"
pip install pymupdf python-pptx pillow
python -m playwright install chromium
```

### 2. 用你的论文跑通全流程
将论文（`.pdf` 或 `.docx`）及可选实验照片/视频放入本地目录（例如 `materials/my_paper/`）。

#### 方式 A — 一句话交给任意 AI Coding Agent 全自动跑完（推荐）
在你的 Coding Agent（**Claude Code**、**Codex CLI**、**Cursor**、**Antigravity**、**Gemini CLI** 等）中打开本仓库，直接发送一段指令即可自动完成全部 5 步：

```text
请按 Acadeck 完整工作流，基于 materials/my_paper/ 和模板 path/to/your_template.pptx
（可选：--profile taste_profiles/user_v3/user_taste_profile.json）生成最终 PPT 到 outputs/my_presentation.pptx：
1. 运行 `python runner/prepare_workspace.py --stage init ...` 完成预处理
2. 按 `runner/stage1_conference_prompt.md` 生成 `outputs/manuscript.md`
3. 运行 `python runner/prepare_workspace.py --stage plan ...` 生成版式规划
4. 按 `runner/stage2_template_conference_prompt.md` 和 `skills/slide-layout-design/SKILL.md`
   逐模块生成 HTML，每模块运行 `runner/audit_slides.py` 直到无问题
5. 运行 `python runner/export_on_template.py ... --preferred-font "Aptos"` 导出原生 .pptx
```

<details>
<summary><strong>方式 B — 手动分步命令参考</strong></summary>

```bash
# 第一步（本地 Python）：预处理论文、220-DPI 复合渲染 PDF 插图、裁图/视频黑边、提取母版规格
python runner/prepare_workspace.py --stage init \
  --materials-dir materials/my_paper \
  --template path/to/your_template.pptx \
  --profile taste_profiles/user_v3/user_taste_profile.json \
  --workspace .memslides/my_paper

# 第二步（Coding Agent）：按 runner/stage1_conference_prompt.md 生成 outputs/manuscript.md

# 第三步（本地 Python）：基于裁剪后的真实图片长宽比生成版式规划
python runner/prepare_workspace.py --stage plan \
  --workspace .memslides/my_paper

# 第四步（Coding Agent + 本地质检）：按 runner/stage2_template_conference_prompt.md
# 与 skills/slide-layout-design/SKILL.md 逐模块生成 HTML，每模块先跑质检：
python runner/audit_slides.py .memslides/my_paper/outputs \
  --slides 1-6 --preferred-font "Aptos" \
  --out-dir .memslides/my_paper/outputs/_audit/module_1

# 第五步（本地 Python + Chrome）：直接挂载到官方 .pptx 母版导出原生可编辑 PPT
python runner/export_on_template.py \
  .memslides/my_paper/outputs \
  path/to/your_template.pptx \
  outputs/my_presentation.pptx \
  --preferred-font "Aptos"
```

</details>

> **关于风格档（Taste Profile）**：不加 `--profile` 即纯中性模式；传入内置的 `taste_profiles/user_v3/user_taste_profile.json` 可直接复用低密度风格；也可以把你自己喜欢的 `.pptx` 放进 `reference_decks/` 后运行 `python runner/induct_taste.py` 生成专属风格档（详见 [reference_decks/README.md](reference_decks/README.md)）。

### 3. 运行回归测试
```bash
pytest -q
```

---

## 目录结构

```text
runner/
  prepare_workspace.py                  # PDF 复合插图提取、工作区初始化与版式规划
  preprocess_images.py                  # 自动裁白边与角落 (a)/(b) 子图标号
  preprocess_videos.py                  # ffmpeg 视频去黑边与封面帧提取
  audit_slides.py                       # 15+ 项自动版式、重叠、三线表与字号质检
  export_on_template.py                 # 官方 .pptx 母版直挂、Office 云字体同步与原生视频导出
  extract_dom.js                        # Chromium DOM 几何坐标与图例/表格样式提取器
  induct_taste.py                       # 从个人历史 PPT 自动归纳审美品味档案
  stage1_conference_prompt.md           # Stage 1 因果叙事、Results 全覆盖与逐字演讲稿提示词
  stage2_template_conference_prompt.md  # Stage 2 分模块设计与视觉审核提示词
skills/
  slide-layout-design/SKILL.md          # 通用幻灯片排版与视觉自检 Skill
taste_profiles/
  user_v3/                              # 内置低密度风格档（开箱即用，不依赖原始参考 PPT）
reference_decks/                        # 放置你喜欢的/不喜欢的参考 PPT 以归纳专属风格
assets/examples/                        # PowerPoint 原生渲染的展示效果图
docs/INSTALL.md                         # 环境安装指南
tests/test_upgrade_workflow.py          # 质检、导出与预处理回归测试
src/memslides/                          # 上游 MemSlides 核心框架
UPGRADE_NOTES.md                        # 详细工程升级说明
```

---

## 引用与协议

Acadeck 基于 [MemSlides](https://github.com/huohua325/Memslides) 构建，沿用 [Apache License 2.0](LICENSE) 开源协议并完整保留上游版权与[第三方声明](THIRD_PARTY_NOTICES.md)。如果在研究或工作中使用了本仓库，请引用 MemSlides 原论文：

```bibtex
@misc{jin2026memslides,
  title={MemSlides: A Hierarchical Memory Driven Agent Framework for Personalized Slide Generation with Multi-turn Local Revision},
  author={Ye Jin and Yangyang Xu and Jun Zhu and Yibo Yang},
  year={2026},
  eprint={2606.17162},
  archivePrefix={arXiv},
  primaryClass={cs.CL},
  doi={10.48550/arXiv.2606.17162},
  url={https://arxiv.org/abs/2606.17162},
}
```
