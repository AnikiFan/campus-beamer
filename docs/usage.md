# Campus Beamer 使用手册

这是一个面向组会汇报的 Beamer 模板，默认 16:9，可选 4:3，使用 XeLaTeX 排版中文，并使用
`biblatex`/`biber` 管理幻灯片引用。

[返回首页](../README.md) · [English overview](../README.en.md) · [贡献指南](../CONTRIBUTING.md)

所有命令均从项目根目录执行。根目录的 `outline.md` 直接承载用户草稿，
`examples/example.tex` 展示功能，`main.tex` 由 agent 按用户确认的大纲生成。

## 快速开始

用户只需提供两样东西：**想表达的内容**和**已收集的素材**。
整体风格由可编辑的 [STYLE.md](../STYLE.md) 描述，包括正文密度、备注分工、
引用位置和日期格式。用户可修改该文件，agent 会在制作与修订时应用；单次简报优先。
先运行 `make init` 创建根目录的 `outline.md`，填写基本信息，并在草稿区写下演讲思路。
已有大纲不会被覆盖；字段可参考[起始模板](../tools/templates/outline.md)。
草稿可用段落、笔记或章节列表，包含已有想法、素材路径、讲解偏好和待确认事项。
在能读写本地文件、运行命令的 agent 中打开本目录，说“根据大纲制作 PPT”即可。

将素材放到本地 `materials/`，例如：

```text
materials/
├── paper/          从 arXiv 下载并解压的 LaTeX 项目，保留正文、图片和 .bib 的相对路径
├── paper.pdf       可选的论文 PDF
├── figures/        补充图片
└── results/        自己的实验结果
```

只需提供实际用到的文件；不要求具备上面的全部目录。
也可以直接放入下载的论文源码压缩包，由 agent 保留原包并解压工作副本。
告诉 agent 哪个路径对应哪份材料，哪些论点最重要、哪些细节可以放进备注。
agent 按 `AGENTS.md` 和[制作指南](agent-authoring.md) 组织内容并完成交付。

第一阶段是**内容扩充与大纲组织**。agent 根据草稿和已提供材料，生成
`build/outline-normalized.md`：按 `section` / `subsection` 展开演讲内容，写明各节目的、
关键要点、必要解释、证据与来源、过渡、限制和时间分配，供你审阅。
详细大纲还记录材料的相对路径、类型、读取／查看状态、主题或视觉用途、采用范围、
对应章节及排除理由。枚举授权目录时使用 `rg --files -uuu materials`，使已忽略的
素材也参与核对；Markdown／TeX 引用的本地资产一并检查。材料覆盖表示有依据的取舍，
重复、无关或超出明确范围的内容可不采用。
在演讲目标和材料范围内的扩充由 agent 完成；外部检索、新素材、事实修改或缺少依据的
内容集中列为待确认事项。这个阶段完成内容补充、重组与取舍，用户确认详细大纲后进入制作。

第二阶段是**页面编排与输出检查**。agent 按确认的大纲生成 `main.tex`、`sections/`、
需要时的文献资源，以及 TeX 中的 `\note` 备注，主要处理页面划分、短标题、图表与代码布局、
正文与备注分配。它会用 `make draft` 检查密度和溢出，再用 `make` 导出 PDF/PPTX。

拆页、合并稀疏页面、精简措辞和移动已确认的讲解内容属于排版工作，可在演讲时长范围内
直接完成。制作中若需要新增论点、例子或实质性解释，先补入详细大纲供确认，再同步正文
和备注。后续内容修订遵循同一流程。`make` 负责编译与转换，大纲审阅由 agent 组织。

### 内置 Agent Skills

仓库在 `.agents/skills/` 中提供三个任务入口：

- [`campus-beamer-authoring`](../.agents/skills/campus-beamer-authoring/SKILL.md)：
  从草稿和材料扩充详细大纲，确认后制作页面与备注，并完成交付。
- [`campus-beamer-validation`](../.agents/skills/campus-beamer-validation/SKILL.md)：
  编译、导出、检查 PDF/PPTX 或排查输出问题。
- [`campus-mermaid`](../.agents/skills/campus-mermaid/SKILL.md)：
  根据待绘制的关系选择 Mermaid 类型，按当前主题统一字体与配色，并生成和检查图片。

agent 根据请求调用对应 skill；日常制作可直接说“根据大纲制作 PPT”。
整体风格继续由根目录的 `STYLE.md` 定义，用户可按需修改；详细指南按任务读取。
这两个 skill 随源码 ZIP 一并提供，引用路径相对于各自的 `SKILL.md`。

### 环境与构建入口

首次使用需准备 **GNU Make、uv、XeLaTeX、latexmk、biber** 及模板的 TeX 包和字体，
或使用 [Docker 环境](docker.md)。安装说明见 [installation.md](installation.md)。
Python 依赖由 `uv run --frozen` 按 `uv.lock` 自动安装，无需另行运行 `uv sync`；首次下载需联网。

```bash
make doctor                 # 检查环境
make draft MAIN=examples/example     # 查阅功能示例的实际页面
make MAIN=examples/example           # 构建示例 PDF/PPTX
make                        # 构建 agent 生成的 main.tex；不存在时自动选择 examples/example.tex
make draft                  # 所选入口的排版预览
make DPI=200                # 较低分辨率导出；正式默认 600 DPI
make MAIN=talk              # 构建其他入口 talk.tex
make pdf                    # 编译 PDF，成功后清理 LaTeX 中间文件
make clean                  # 清理所选入口的中间文件，保留产物与备注
make help
```

`MAIN` 是相对于项目根目录、不含 `.tex` 后缀的入口路径；显式设置会覆盖自动选择。含空格时用 `MAIN="my talk"`。
`make` 编译已有源码，不会调用模型；从提示词到内容的工作由遵循 `AGENTS.md` 的 agent 完成。
`examples/example.tex` 及其章节用于查阅版式，agent 另行编写自己的汇报内容。

`latexmk` 自动处理多轮编译与 biber，跟踪正文、文献和素材；PPTX 转换每次都运行以应用最新备注与 DPI。
PDF/PPTX、备注和临时文件统一在 `build/`：

```text
main.tex                      agent 生成的汇报入口
outline.md                   用户填写的基本信息与自由草稿
sections/                    agent 生成的元信息和章节
bibliography/main.bib         核实后的汇报文献
build/
├── outline-normalized.md     section/subsection 详细内容与确认记录
├── main.pdf / main.pptx       最终交付
├── main.notes.pdf            自动生成的备注渲染，供 PPTX 导出与核对
├── main.aux / main.log / ...  临时文件，成功后清理、失败时保留
├── draft/main/               页面预览与排版报告
├── theme-check/              主题检查结果
├── literature/               文献检索结果
└── dist/                     源码包
```

示例入口集中在 `examples/`，例如 `make MAIN=examples/example`；旧简写 `make MAIN=example` 仍可使用。
公开示例保留入口名，例如 `build/example.pdf`、`build/example.pptx` 和 `build/draft/example/`。
个人汇报即使指定 `MAIN=talk` 也固定输出 `build/main.pdf`、`build/main.pptx` 等文件。
一个项目目录只保留一份最新汇报。修改标题或切换入口后，重新构建会覆盖同名文件。
成功构建会按 `build/.campus-outputs.json` 清理上次登记且内容未被手动修改的过期导出和预览。
同一版的不同导出格式可以共存。旧版模板留下的未知文件、工作大纲和旧备注 JSON 不参与清理。
`make`、`make pdf` 和 `make draft` 成功后自动清理所选入口的 LaTeX 中间文件，失败时保留诊断。
转换失败会保留原 PPTX，不能把留存的文件当作本次结果；先查看退出码和日志，再运行 `make clean`。
不要并行运行清理与构建，例如 `make -j clean all`。

`materials/`、`sections/` 和 `bibliography/` 随仓库和源码包提供，各自用 `.gitkeep` 保留空目录。
放进 `materials/` 的文件、`main.tex`、`sections/`、`bibliography/` 和 `build/` 中的其他构建产物只留在本地：Git 会忽略它们，源码包也不包含它们。
自己的图片和论文放在 `materials/`，不要放进 `assets/`；`assets/` 是模板自带的标志、校园图片和示例视频。
根目录的 `outline.md` 保存原始草稿，`build/outline-normalized.md` 保存 agent 扩充后的详细大纲。
`make dist` 在源码包中提供起始大纲模板，本地草稿保持原样。`outline.md` 被 Git 忽略；
克隆仓库后用 `make init` 创建，已有文件不会被覆盖。旧版本曾跟踪该文件，升级前先备份已填写的大纲。

样式文件在 `theme/`，`.latexmkrc` 自动配置 TeX 搜索路径；始终从项目根目录构建。
正文与图像路径相对于项目根目录，PDF 内的本地附件链接相对于 `build/`。
复制这个文件夹时保留源码、`outline.md`、`STYLE.md`、`AGENTS.md`、Makefile、`.latexmkrc`、`theme/`、
`tools/`、`examples/`、`sections/`、`bibliography/`、`assets/`、`docs/`、`pyproject.toml` 和 `uv.lock`；
无需复制 `.venv` 或已有构建产物。直接调用 XeLaTeX 时须自行设置主题搜索路径、创建输出目录并处理 biber，推荐交由 Make 完成。

## 更换学校

文档类为 `campusbeamer`，自动加载名为 `campus` 的主题。默认使用与学校无关的 general 配置；
使用 `\documentclass[theme=general]{campusbeamer}` 显式选择通用主题，也可选择 `tsinghua`、`pcl`、深色 `tokyo-night`、奶蛙名画主题 `undefined` 或 EVA 标题卡主题 `eva`。配置、品牌标志、校园素材和来源声明
集中放在 `theme/<名称>/`；省略 `theme` 时默认使用 general。
Release 源码包包含 general 素材，可直接编译默认示例。使用其他主题前，运行
`make theme-assets THEME=undefined`，或将 `undefined` 换成所选主题名。这些主题各自维护最新版素材包，
已有完整素材时不下载，普通编译不自动更新。详见[素材安装](installation.md#主题素材)。

内置的鹏城实验室主题使用 `theme=pcl`，配色、徽章及园区素材见[主题说明](../theme/pcl/README.md)。

新增学校可复制 `theme/general/` 为 `theme/myschool/`，修改其中的 `profile.tex` 与素材，
然后设置 `theme=myschool`。本地使用无需登记名称或修改通用代码；
完整步骤及旧素材路径迁移见[主题使用与扩展](../theme/README.md)。

每个学校的 `profile.tex` 集中定义：

- `maincolor`：封面、章节页、标题、导航和页脚的主题主色；
- `tipcolor` / `notecolor` / `alertcolor`：提示、备注、警告框的基准色；
- `examplecolor` / `definitioncolor`：示例、定义框的基准色；
- `\schoolemblemondark` / `\schoolemblemonlight`：深色／浅色底上的透明校徽；
- `\schoolwordmarkondark` / `\schoolwordmarkonlight`：深色／浅色底上的透明校名标志。

颜色按功能命名，可以改变提示框的颜色而无需修改主题代码。默认 `notecolor`
通过 `\colorlet{notecolor}{maincolor}` 跟随主色；需要独立配色时可改为
`\definecolor{notecolor}{HTML}{所需色值}`。主题根据各框的基准色派生底色、标题色和边线。
默认定义框使用琥珀色 `definitioncolor`（`B36B16`），与主色注释框区分。
需要其他颜色时，在汇报中自行定义。

页脚固定使用主题的 `maincolor` 背景，文字颜色由主题决定：默认白色，黄色 undefined 使用深色，无需在正文中设置颜色。
要更换页脚颜色，修改学校配置中的 `maincolor`，其他主色元素也随之变化。

把校徽和校名标志放到本主题的 `assets/`，再用 `\campusthemedir/assets/...` 设置路径；支持写扩展名。
校徽保持透明、等比例缩放，建议使用与默认素材一致的方形画布；校名标志可使用
不同宽高比，主题按固定宽度等比例缩放。无需覆盖默认素材文件。
个人姓名、导师、日期、课题组和汇报标题属于演示文稿内容，完整示例在
`examples/sections/metadata.tex` 中编辑，正文在对应的章节文件中编辑；
标题与课题组直接填写文字，不通过学校配置命令间接定义。

校园照片、章节背景和普通插图属于汇报内容，直接在章节或示例文件中
传入素材路径，不在学校配置里定义编号图片或演示图片别名。例如：

```tex
\sectioncoverpage[theme/tsinghua/assets/sigs_building]{本节导读}
\fitgraphic[width=.58,height=.45]{theme/tsinghua/assets/sigs_wordmark.png}
```

更换学校不会自动更换演示照片。按汇报需要替换路径；不使用照片时写
`\sectioncoverpage[primary]{本节导读}`，需要白色右侧面板时用 `[white]`。

封面固定为主色斜边版式，只支持 `\titlebackground{primary}`；省略该命令也使用同一封面。
右侧色块跟随 `maincolor`，不提供整页主色、白色或图片封面选项。
`\sectioncoverpage[primary]{导读}` 表示整页主色章节页。
省略章节背景时使用主色。白色右侧面板使用 `white`。版式、字体、边距和斜边几何留在
`theme/beamerthemecampus.sty`，不属于学校配置。

## 从 TeX 导出 HTML

```bash
make html MAIN=examples/example    # build/example.pdf 与 build/example.html
make html MAIN=main               # 自己的汇报
```

`make html` 和 `make pdf` 使用相同入口和主题配置。浏览器版以排好的页面为依据，每个 Beamer overlay 对应一个放映页面。字形和矢量图按 PDF 绘制，独立的文字层用于选择和搜索；正文排版的修改仍在 TeX 中完成。带备注屏的入口导出时只显示观众页面。

用方向键翻页，点击目录、章节或页脚链接跳转，按 `/` 查找、`G` 查看所有页面的缩略图、`F` 切换全屏。正文页最下行的单页箭头逐页翻动，四格按钮打开总览，最右侧的四角按钮切换全屏。点击缩略图即可跳页，也可用方向键选择后按 Enter 确认，按 Esc 回到原页。封面等无页脚页面可用键盘。视频页点击原来的预览图即可播放。完整示例可离线打开，外部网页链接仍需要联网。

在 TeX 中可用 `\campusinteractive{materials/animation.html}{原有图形}` 为页面的一块区域添加浏览器交互。第二个参数决定该区域的位置、尺寸与初始外观，在普通 PDF 中照常排版。HTML 放映时点击图形即可操作，离开页面会恢复原图。例如在完整示例第 6 页，点击流程图再选择「详细大纲」可查看该阶段的说明。

使用 `\campusinteractive*{materials/animation.html}{原有图形}` 可在翻到该页时直接显示交互内容。完整示例第 24 页可以拖动波长滑块，在十米范围内比较周期数，也可以播放或暂停波形。PDF 和 PPTX 显示波长为两米时的曲线与公式。

动画文件使用 UTF-8，放在项目的 `materials/` 或 `examples/` 目录中；把依赖的脚本、样式和图片内联，即可随幻灯片离线分享。

## 原生 HTML 放映

在没有私有 `main.html` 的项目中，运行 `make html-native`，用浏览器打开 `build/example-wave.html`。完整示例共 15 页，从模型推导、参数对照进入预测和交互实验，最后展示代码、视频、总结与素材出处。可点击目录进入章节，或在提问页返回波形实验。

制作自己的演示时，复制[完整 HTML 示例](../examples/example-wave.html)或[三页最小示例](../examples/example-interactive.html) 为项目根目录的 `main.html`。每个 `<main class="campus-deck">` 的直接子 `<section>` 是一页。使用 `class="cover"` 或 `class="divider"` 选择封面和章节版式，正文页可以直接写 HTML 标题、段落、表格、SVG、Canvas 或表单控件。保留 head 中的 `<!-- campus-player -->`，构建时会在此加入主题与放映控件。

```sh
make html-native                             # 有 main.html 时生成 build/main.html
make html-native THEME=tokyo-night ASPECTRATIO=43
make html-native HTML_MAIN=examples/example-interactive.html
```

HTML 入口独立于 TeX。默认比例为 16:9，默认主题为 general。构建读取所选主题的配色、徽标和字标，学校或其他可选主题需先备齐对应素材。HTML 版使用网页实现的封面、章节页和页脚。TeX 的自定义章节插画和排版宏需用 HTML 或 CSS 表达。

方向键翻页，页脚可搜索、按访问历史前进或后退，也可切换全屏。点击四格按钮或按 `G` 打开缩略图总览。相邻的 `<section>` 可以使用相同的 `data-frame` 标记为同一帧的不同阶段。每页的 DOM 在翻页后保留。动画可监听演示容器的 `campus:slidechange` 事件，从 `event.detail.slide` 获取当前页并暂停已离开的动画，见示例。

对需要一起分享的图片、音频或视频，使用项目根目录相对路径，例如 `<video controls src="campus-asset:assets/presentation_demo.mp4"></video>`。构建时会内嵌 `assets/`、`materials/` 或 `examples/` 下这样标记的媒体。播放器和标志会打包进输出文件，示例可单文件离线分享。自定义动画的脚本、样式和媒体也可内联。使用独立媒体文件时，在放映文件旁保留 HTML 引用的相对目录。

## 快速排版迭代（draft）

```bash
make draft                      # 默认 96 DPI，预览所有最终 PDF 页面
make draft PAGES=3,8-10          # 只渲染第 3、8–10 页（PDF 页码，从 1 开始）
make draft DRAFT_DPI=144         # 需要看清文字细节时提高预览分辨率
make draft MAIN=talk            # 预览另一个入口文件
```

个人汇报的预览固定在 `build/draft/main/`，功能示例为 `build/draft/example/`。

- `index.html`：本地浏览器可直接打开的逐页预览，点击图片查看原图。
- `page-0001.png` 等：agent 可直接查看的页面图像。
- `contact-001.png` 等：每组最多 12 页的缩略图，便于快速检查整体密度。
- `report.txt` / `report.json`：PDF 页数、实际预览页码、生成时间、文件哈希，以及
  LaTeX 的 Overfull/Underfull 告警与其日志行号。

draft 使用正式版相同的排版与全部图片，由 `latexmk` 增量编译；成功生成报告后会自动
清理 `build/` 中的 LaTeX 中间文件。加速来自低分辨率
渲染和跳过 PPTX 导出，不会启用隐藏图片的 TeX draft 模式。它不要求备注已经写完，
也不改写正式 PPTX。只选部分页面时仍会编译完整 PDF；告警也来自完整日志，不能按
日志行号推断 PDF 页码。每次成功预览会去掉上一轮多出来的预览图片，避免把上一轮页面当成这次的结果。
构建失败则必须先修复错误；失败时留下的报告不能作为这次的结果。

推荐循环：**写内容 → `make draft` → 看图和报告 → 精简／移入备注／拆页 → 再预览**。
每页应有合理留白、可读字号，正文不能侵入页眉、页脚或引用区。不要靠缩小到难以阅读的
字体、负间距或隐藏内容来解决溢出。精简时必须保留关键论点及必要限定条件，拆页后同步
调整备注顺序。Overfull 提醒需要检查，但不等同于可见溢出；无告警也不代表页面一定合理。
正式交付前运行不带 `PAGES` 筛选的 `make draft`，逐页检查后再运行 `make`。

## 作为 PPT 生成 harness 使用

在 `outline.md` 中写下演讲思路，并注明 `materials/` 中的素材路径。agent 按 `AGENTS.md`
读取风格偏好、草稿及本地材料，先清点并查看材料，记录覆盖与取舍，再扩充每个
section/subsection 的内容、解释和证据，供用户确认。
确认后，它会新建 `main.tex`，将元信息和正文写入 `sections/`，按需建立
`bibliography/main.bib`，并在对应 TeX 页面中编写 `\note`。

默认采用 16:9 布局、原文语言和适合现场讲述的页面，每节起始页使用整页主色；
general 为石墨灰，清华配置下为紫色。正文展示核心信息与必要证据，备注记录解释、过渡和讲述提示。

当受众、用途、时长、语言、关键事实、引用或素材范围不明确时，agent 会集中列出待确认项。
生成后，它会编译 PDF、检查实际页面和备注顺序，再导出带有 PowerPoint speaker notes 的 PPTX。

### 原生讲者备注

讲者备注与页面一起保存在 TeX 中，使用 Beamer 原生 `\note`：

```tex
\begin{frame}{本页主题}
  \begin{itemize}
    \item<1-> 先展示输入。
    \item<2-> 再展示结果。
  \end{itemize}
  \note<1>{说明输入及必要前提。}
  \note<2>{解释结果，并提示转入下一页。}
\end{frame}
```

普通页面可用 `\note{...}`；段落、列表和公式按 LaTeX 排版。帧后的 `\note` 对应前一帧，
适用于 `\maketitle`、章节页等生成页面。没有讲解需要的页面可留空。overlay 备注可写
明确的阶段编号，调整页序后检查每个阶段，而不是维护独立的页码数组。

文档类默认 `shownotes=false`，输出 `build/main.pdf` 只有幻灯片，不嵌入隐藏的备注正文。
需要带备注的 PDF 时设置：

```tex
\documentclass[shownotes=true]{campusbeamer}
```

该 PDF 左侧为幻灯片、右侧为备注。普通阅读器显示整张双宽页面；支持双屏备注的阅读器
可把两侧分别交给听众与讲者。正文所选的 16:9 或 4:3 比例保持不变。

`make` 在两种设置下都导出带备注的 PPTX。构建过程从同一份 TeX 自动生成
`build/main.notes.pdf`，其右侧只排版备注，再提取为 PowerPoint 讲者备注的纯文本。
有备注的主 PDF 会另生成 `build/main.slides.pdf`，确保 PPTX 图像只含幻灯片。
这些文件是本地生成的工作输出；修改备注应编辑 TeX。公式与图形的完整排版保留在备注 PDF，
PPTX 备注以可提取的文字为准。备注 PDF 会按阶段数和幻灯片指纹核对，过期或错位时停止导出。
导出会合并备注 PDF 的自动折行；TeX 中的分段、列表项以及 `\\`、`\newline` 明确换行仍保留。
旧备注 PDF 保留原来的提取行为，重新运行 `make` 即可使用新的段落导出。
备注渲染出现 Overfull 警告时也会停止导出，保留原有 PPTX，避免把被裁切的文字当作完整备注。
请根据日志定位过长段落或行，精简措辞、调整换行，或按内容拆分页面后重新构建，并核对备注 PDF。

公开演示的讲解直接写在 `examples/example.tex` 与各章节中；
[`备注用法页`](../examples/sections/notes-guide.tex) 展示同源 TeX 备注及 PDF 备注屏选项。
已有 JSON-only 讲稿仍保留兼容导入；
迁移时把有效备注全部放入对应的 `\note`。开始使用原生命令后，所有阶段以 TeX 为准，
包括显式空的 `\note{}`，不混合两份来源。`--notes` 可显式导入旧 JSON，格式见
[兼容导入示例](notes.example.json)。直接转换默认查找同名 `.notes.pdf`，没有时查找 `.notes.json`；
无原生备注的旧讲稿继续采用其 JSON。`--notes-pdf` 指定备注 PDF，`--notes-dir` 选择目录，
`--no-notes` 关闭自动查找。

## 转换为 PowerPoint（保留跳转链接）

### 可编辑文字导出（实验性）

需要在 PowerPoint 中修改文字时，可以选择：

```bash
make pptx-editable                     # 当前入口，保留原来的图片版 PPTX
make pptx-editable MAIN=examples/example
```

输出为 `build/main.editable.pptx`，并生成同名的 `.text-report.json` 报告。
这个模式按 PDF 的行位置重建文字；同一连续行的中英文、数字和不同样式合并为一个文本框，
在框内分别保留各段的字体、字号、颜色和链接，并使用共同基线及原有字距。
表格列、分栏与明显分隔的标签保留独立文本框；修改一行后不会自动让后续行重排。
普通文字可以选择、编辑和搜索，保留字体名称、PDF 中的字号、颜色、粗体、斜体和基线位置；
可编辑版沿用 PDF 的实际页面尺寸，因此无需通过放大字号来适配页面。
模板的页脚色带、校徽底色和标准 box 背景导出为原生形状，可以修改颜色、位置和尺寸。
页脚各行及 box 与内部文字组合，可整体移动，也可取消组合后分别编辑；修改正文后 box 不会自动撑高。
校徽单独导出为透明图片，可以移动、缩放和替换，内部线条仍属于图像。
其余背景、配图、公式与无法可靠转换的文字保留为图像。box 内的公式和插图保留原来的叠放顺序。
报告列出每页转换行数、所需字体、模板对象和保留为图像的内容及原因。
背景默认以 600 DPI 导出；需要缩小文件时可通过 `DPI` 调低分辨率。
整段文字的链接绑定到文本框本身，随文字一起移动和修改，避免播放软件自动添加蓝色或下划线。
一段文字中的局部链接仍绑定到对应文字，保留在同一个文本框内；WPS 等软件可能对这类局部链接应用自己的颜色样式。
图片链接以及大于文字范围的按钮仍保留独立点击区域。

导出端需要 Fontconfig（`fc-match`、`fc-scan`），使用 TeX 字体时还需要 `kpsewhich`；
Ubuntu/Debian 可安装 `fontconfig`，`kpsewhich` 随 TeX Live 提供。
字体必须能在本机精确匹配；未找到时保留原图，不自动替换字体。本模式不嵌入字体，接收方应安装报告中列出的字体。
PowerPoint 与 LaTeX 的字形选择、字距和排版不同，不能保证逐像素一致，正式汇报前应在实际播放软件中检查。
LibreOffice 还可能自动增加中西文之间的间距；若混排行偏宽，可在段落的亚洲版式设置中关闭
[亚洲与非亚洲文字间距](https://books.libreoffice.org/en/IG70/IG7003-AddingFormattingText.html)。
原有链接、备注、分节和换页效果继续导出；PDF 阅读器的搜索按钮不会因此变成 PowerPoint 搜索按钮。

Make 会单独编译带正确文字编码及模板元素标记的 `build/main.editable-slides.pdf`，源文件及原 PDF 不变。
已有可靠文字编码的 PDF 也可直接转换；未经过模板标记的 PDF 仅转换文字，不会猜测哪些图形属于页脚或 box：

```bash
uv run --frozen python tools/images_to_ppt.py build/main.pdf build/main.editable.pptx --editable-text
```

默认 `make` 仍采用下面的图片导出方式，适合优先保持原始排版的场景。

### 交互宏版与多版本导出（实验性）

同一份汇报可按使用场景导出三种版本：

| 命令 | 输出 | 适用场景 |
| --- | --- | --- |
| `make` 或 `make pptx` | `main.pptx` | 图片版，优先保持原始版式 |
| `make pptx-editable` | `main.editable.pptx` | 修改文字、页脚和提示框，无宏 |
| `make pptx-interactive` | `main.interactive.pptm`，并保留可编辑 PPTX | 在桌面 PowerPoint 中用页脚打开缩略图总览、搜索和浏览历史 |
| `make pptx-variants` | 上述三个版本 | 同时准备可编辑、交互及通用播放版本 |

输出均位于 `build/`。例如：

```bash
make pptx-variants MAIN=examples/example
```

宏版在可编辑版上增加以下按钮行为：

- 放大镜：输入关键词，跳转到下一张含该文字的幻灯片；重复相同关键词可循环查找。
  搜索包含组合形状中的文字和表格，不识别保留为图片的公式、插图或文字。
- 左右弯箭头：按实际浏览历史后退和前进；后退后跳到新页面会开始新的历史分支。
- 点击四格按钮打开 PowerPoint 的幻灯片总览，再点击缩略图跳到目标页。
- 封面左上角标志：开始放映后点击一次，启用从封面开始的历史记录。
  也可从 PowerPoint 宏对话框运行 `CampusStart` 来初始化并开始放映。
  如果直接点击页脚按钮，记录从当时开始，无法恢复此前的浏览历史。

宏已随文件打包，不需要手工导入 VBA。打开时仍需由 PowerPoint 的信任设置允许宏执行；
从网络下载的文件可能被阻止，单位策略也可能禁止执行。导出命令不修改这些设置。
宏版以 Windows 桌面 PowerPoint 为验证目标；Linux WPS 不提供 VBA 运行环境，
PowerPoint 网页版也不能执行这些宏。其他平台和 WPS 版本不保证兼容。

**此功能尚未完成桌面 PowerPoint 的实际执行验证。** 本地检查覆盖文件结构、宏源码回读、
按钮动作、坐标、原有链接、媒体及备注保留；这些检查不能证明宏已在播放器中运行。
正式汇报前应在目标电脑测试搜索、前进/后退和普通跳页，保留无宏版本备用。
原有翻页、目录和章节链接仍采用普通超链接；关闭宏不会影响无宏版本。

### 图片导出

`tools/images_to_ppt.py` 将 PDF 的每一页渲染为一张幻灯片，并叠加近乎透明的
可点击区域，保留目录、章节导航、交叉引用、网址、邮箱及本地文件链接。
同时自动写入 PowerPoint 原生分节和文档属性；运行 `make` 即可完成，无需额外参数或元信息文件。
使用 Python 3.10+ 和 `uv`，在模板根目录执行：

```bash
uv sync --frozen
uv run --frozen tools/images_to_ppt.py build/main.pdf build/main.pptx

# 显式指定原生备注渲染；通常由 make 自动完成
uv run --frozen tools/images_to_ppt.py build/main.pdf build/main.pptx --notes-pdf build/main.notes.pdf
```

`pyproject.toml` 是依赖清单，`uv.lock` 固定完整依赖版本。
Make 使用 `--frozen` 按锁文件安装，不重新解析依赖；修改依赖清单后需先运行 `uv lock`，
再执行 `make`。现有锁文件中的下载地址需要能够访问。
直接依赖为 `pymupdf`（渲染 PDF、读取链接）、`python-pptx`（写入 PPTX）和
`pikepdf`（拆分带标记的模板元素并保持绘制顺序）和
`pyOpenVBA`（交互宏版的 VBA 容器与压缩支持）；
其间接依赖由 `uv` 自动安装。转换已有 PDF 时无需安装 LaTeX、Poppler 或 LibreOffice。
只有嵌入本地视频时需要系统命令 `ffmpeg`；普通链接和没有视频的 PDF 不需要它。

原生分节从 PDF 的一级章节书签读取，与 Beamer 的 `\section` 对应；`subsection`
仍属于所在章节。每个 overlay 都归入对应分节。第一章之前的封面、导读等页面单独归入
“封面与导读”（英文模板为 `Introduction`）。同页开始且没有独立页面的空章节会跳过并报告；
没有章节书签的 PDF 不会凭空生成分节。转换器使用
[Microsoft 定义的 PowerPoint section XML](https://learn.microsoft.com/en-us/openspecs/office_standards/ms-pptx/5bd8a237-8753-4d05-b757-c5e84e5d1ba6)，
分节是可在 PowerPoint 中折叠和重命名的原生结构。

`campusbeamer` 自动把封面字段以 Unicode 元信息嵌入 PDF，再传给 PPTX：

- `\title`、`\author` 写入标准标题、作者属性；PDF 的 subject、keywords 也会保留。
- `\subtitle`、`\course`、`\advisor`、`\date`、`\IDnumber` 分别写入自定义属性
  `Subtitle`、`Group`、`Advisor`、`PresentationDate`、`Contact`；未填写的字段不生成。
- 汇报日期来自 `\date`，与文件创建、修改时间分别保存。文件创建时间优先采用有时区的 PDF 创建时间，
  修改时间是本次导出的时间，不使用空白模板里的作者或日期。
  `\date` 接受显示文本，不自动解析 ISO 日期。中文讲稿应将完整指定日期写成
  `\date{2026年10月14日}`；PDF 日期字段及 PPTX 的 `PresentationDate` 同样保存
  `2026年10月14日`，不另存 ISO 值。英文讲稿可保留 `\date{2026-10-14}`。
  省略 `\date` 时默认显示编译当天的本地日期（`\today`）。`\date{}` 和自定义文本仍受支持。
- 文件的扩展属性记录实际幻灯片数、备注页数、嵌入视频数和页面比例，生成程序标记为 `Campus Beamer`。
- 标准文本属性超过 Office 的 255 字符限制时，会报告截断，并在 `FullTitle`、
  `FullAuthor` 等自定义属性中保留完整值。

这些属性保存在文件中，可通过 PowerPoint 的文档属性查看；分节和文档属性可编辑。
转换其他来源的 PDF 时，仅使用其中已有的书签和属性，不从画面猜测封面字段。

```bash
# 省略输出文件名：默认生成同目录、同名的 .pptx
uv run --frozen tools/images_to_ppt.py build/main.pdf

# 提高分辨率，并显示每个链接的去向
uv run --frozen tools/images_to_ppt.py build/main.pdf build/exports/main.pptx --dpi 600 --verbose

# 任何链接无法保留时返回非零退出码，不写入或覆盖输出文件
uv run --frozen tools/images_to_ppt.py build/main.pdf build/main.pptx --strict-links

# 运行回归测试（使用标准库 unittest，无额外测试依赖）
uv run --frozen python -m unittest discover -s tools/tests -v
```

默认分辨率为 600 DPI。混合尺寸页面等比例居中；PDF 每一页（包括 Beamer 的每个
overlay）都会变成独立幻灯片。输出保留视觉外观，文字、公式和图形仍是图像，
不能作为 PowerPoint 原生对象编辑。内部跳转定位到目标幻灯片，不保留 PDF 页内缩放位置；
请在 PowerPoint 放映模式下点击测试。

指向已存在本地文件的 MP4、M4V、MOV、AVI、WMV、MPEG、WebM 或 MKV 视频会作为
PowerPoint movie 对象嵌入 PPTX；视频文件随 PPTX 一起打包，文件体积会增加。远程视频、
缺失的本地视频和其他附件仍保留为文件链接。相对文件路径会按输出目录重新计算，
因此可以将输出放到子目录；分享未嵌入的附件时也需保留相应素材及相对目录结构。
完整示例使用 `assets/presentation_demo.mp4`：约 17 KB 的 6 秒原创 CC0 几何动画，
展示“大纲 → 幻灯片 → 备注”。来源、授权和重建命令见 [素材说明](../assets/README.md#原创演示视频)。
文件链接的起点是 PDF 所在目录。模板 PDF 在 `build/` 中时，正文写
`\href{run:../assets/video.mp4}{点击播放}`，图片插入仍写 `assets/图片.png`。
这使 PDF 的本地视频链接和 PPTX 的视频嵌入都指向根目录的 `assets/`。

`make` 在编译 PDF 后会通过 FFmpeg 提取视频首帧，按画面的实际宽高比等比例缩放，
居中内切到 PDF 的视频框中；PDF 仍保留原有的本地视频链接。随后转换器使用同一首帧
作为 PPTX 的视频海报，并清除 PPT 背景图中的原边框和占位文字。
替换同路径的视频后，重新构建会按文件内容刷新首帧；旧版工具已写入海报的 PDF 需要先从 TeX 重新编译。
直接运行 `latexmk`
时不会执行这一步；需要时可手动运行
`uv run --frozen python tools/add_video_posters.py build/main.pdf`。如果链接只包住框内文字，
转换器会尝试识别包围文字的最小矩形边框；
没有边框时使用链接区域本身。建议使用无边框的占位区域，并让整个区域成为链接，示例写法为：

```tex
\href{run:../assets/video.mp4}{%
  \XeTeXLinkBox{\parbox[c][.30\textheight][c]{.65\textwidth}{\mbox{}}}%
}
\campusvideocaption{视频内容的简短说明}
```

`\campusvideocaption{...}` 在视频下方添加不编号题注，沿用图表题注的字体、间距和换行方式。
“视频”（英文为 `Video`）前缀使用主题色，具体说明使用正常正文色；空说明不显示题注。

缺少 FFmpeg、视频损坏或无法解码时，包含本地视频的 `make` 构建会失败；PPTX 转换器会
保留上一次 PPTX，不会生成没有预览的视频对象。首帧如果本身是黑屏，预览也会是黑屏。
实际播放仍取决于 PowerPoint 对视频编码
的支持；转换器嵌入原视频，不重新编码。
跨 PDF 的页码/命名目标使用 URI 片段，是否定位到对应位置取决于打开文件的应用。
PDF 专有动作（如 JavaScript）不转换；无法解析或无有效热区的链接会被计数并警告，
可用 `--verbose` 查看细节或用 `--strict-links` 阻止保存。

## 逐步显示与换页效果

推导、流程或前后状态有明确讲解顺序时，可用 Beamer overlays 分步展示。
下面的累积列表生成三个 PDF 页面，位置保持稳定；PPTX 对应三张幻灯片：

```tex
\subsection{处理流程}
\begin{frame}{处理步骤}
  \transfade<2-|handout:0>[duration=0.2]
  \begin{itemize}
    \item<1-> 明确输入。
    \item<2-> 展示处理。
    \item<3-> 核对输出。
  \end{itemize}
\end{frame}
```

`\uncover`、`\onslide` 和列表 overlay 适合保留空间的累积显示；`\pause` 可用于
简单顺序显示。替换内容使用固定高度的 `overlayarea` 和 `\only`，避免页面跳动。
需要讲义时，早期替换状态写 `\only<1|handout:0>{...}`，最终状态写
`\only<2|handout:1>{...}`，使 handout 只保留最终状态；累积列表保留全部内容。
完整功能演示中的[渐进显示与导航](../examples/sections/04_navigation.tex)包含逐步显示、
固定区域内容替换和对应的逐阶段备注。
最小编译样例见 [overlay 夹具](../tools/fixtures/overlays.tex) 与
[handout 夹具](../tools/fixtures/overlays-handout.tex)，共用
[页面片段](../examples/sections/overlay-layout.tex)。

转换器读取 PDF 的明确换页设置，将 `\transfade`、`\transdissolve` 分别导出为
PowerPoint 原生淡入、溶解切换。支持的时长以毫秒写入 Office 2010+ 属性；较旧客户端
使用快／中／慢速度近似。其他效果会报告警告并保留普通换页，所有内容阶段仍按原顺序导出。
未设置效果的页面保持普通换页；不依据页面相似度自动添加效果或合并阶段。
PPTX 的正文仍为整页图像，各阶段保留为独立幻灯片，不包含文字对象级动画。

默认由讲者点击推进。仅需计时播放时使用 `\transduration{秒数}`，其明确的 PDF 页面
停留时间会转为 PPTX 自动翻页时间。需要关闭全部切换与自动计时，可直接导出：

```bash
uv run --frozen python tools/images_to_ppt.py build/main.pdf --no-transitions --strict-links --strict-notes
```

每个最终 PDF 页面都对应一条备注，包括同一 frame 的不同阶段；备注说明新增内容及
推进时机。添加 overlay 后重新核对备注、链接目标和总时长。各阶段保留双行页眉、
图注、引用及必要条件，最后一步保持完整可回看。PDF 切换效果依赖阅读器；PowerPoint
客户端的实际播放需另行检查。

## 重构时校验 PDF

修改主题前先保存一次成功编译的 PDF；修改后用逐页比较工具检查：

```bash
uv run --frozen python tools/compare_pdf.py before.pdf build/example.pdf
```

工具默认以 600 DPI 比较所有页面的完整像素、文字及位置、尺寸、链接动作、
PDF 目录和文档信息；任一变化返回非零退出码。创建时间和修改时间单独报告，
不计入内容差异，同时报告文件是否逐字节相同。加 `--strict-bytes` 时，
任何字节差异也会导致校验失败。LaTeX 的重新编译通常会改变
创建时间、字体子集标识和 PDF trailer ID，因此内容一致与文件哈希一致应分开判断。
需要检查逐字节一致时，在前后两次完整编译中使用同一个 `SOURCE_DATE_EPOCH`，例如：

```bash
SOURCE_DATE_EPOCH=1790911667 make pdf MAIN=examples/example LATEXMK="latexmk -g"
uv run --frozen python tools/compare_pdf.py before.pdf build/example.pdf --strict-bytes
```

固定时间必须在保存基线前和重构后同时使用；只对其中一次编译设置时间无法消除差异。
`\today` 的日期随实际编译环境变化，跨日期比较时还应固定演示文稿日期或设置
`FORCE_SOURCE_DATE=1`。

## 文件说明

- `AGENTS.md`：唯一的模型指令文件，包含工作流、确认门槛和质量检查。
- `Makefile`：供人和 agent 共用的一键编译、转换、测试及清理入口。
- `tools/draft_preview.py`：draft 页面图像、缩略图及排版告警报告，不增加依赖。
- `tools/compare_pdf.py`：重构前后 PDF 的完整逐页像素与链接回归比较。
- `outline.md`：根目录中的输入文件，包含基本信息栏与自由草稿区。
- `materials/`：用户提供的论文源码、PDF、图片和数据，本地目录。
- `examples/example.tex`：完整功能演示入口与配置参考。
- `main.tex`：agent 生成的汇报入口、文献资源及章节顺序。
- `sections/`：agent 生成的汇报元信息及正文。
- `examples/sections/metadata.tex`：完整示例的标题、课题组、汇报人、导师和日期。
- `examples/sections/01_*.tex` 至 `05_*.tex`：完整示例的五节正文，每个文件包含本节起始页和 frames。
- `examples/sections/04_navigation.tex`：实际 overlays、淡入/溶解换页和帧标签跳转。
- `examples/sections/notes-guide.tex`：同源 TeX 备注及 PDF 备注屏选项的页面示例。
- `theme/campusbeamer.cls`：文档类选项、中文支持、字体与文献宏包的统一入口。
- TeX 中的 `\note`：与对应 frame 或 overlay 一起维护的讲者备注。
- `build/main.notes.pdf`：自动生成的双屏备注渲染，用于提取 PPTX 备注；不是创作入口。
- `build/main.slides.pdf`：主 PDF 带备注屏时生成的纯幻灯片版本。
- `docs/notes.example.json`：旧 JSON 导入接口的格式示例。
- `theme/beamerthemecampus.sty`：标题页、页眉、页脚、致谢页和引用命令等主题实现。
- `theme/campuscolor.sty`：加载和检查选中的 `theme/<名称>/profile.tex`；学校的配色与品牌素材保存在各自目录，演示元信息和汇报插图路径在正文中维护。
- `examples/bibliography/refs.bib`：示例的文献数据库；`bibliography/main.bib` 是 agent 为汇报建立的本地文献库。
- `docker/`：容器环境定义、Dockerfile 专用构建上下文清单与入口脚本。
- `.latexmkrc`：将 PDF 和编译临时文件统一写入 `build/`，并设置中间文件清理规则。
- `assets/`：随模板分发的标志、校园图片和原创示例视频；自己的素材放在 `materials/`。

## 常用命令

封面只支持 `\titlebackground{primary}`，也是无需额外设置的默认样式：右侧斜边主色区域由主题代码绘制，
右下角叠加配置中的 `\schoolwordmarkondark`。
左侧为白底，标题和个人信息使用封面版式。修改所选学校 `theme/<名称>/profile.tex` 中的 `maincolor` 即可更换主色。
除 `primary` 以外的封面参数会报错。
右侧斜边的中点位于页面半高、页面宽度的 61.8% 处；与水平线的夹角为 72°，
保持上端偏右、下端偏左。从中点水平向右的射线转向斜边右上端，逆时针测量这个角度。
上下端点由中点和角度自动推导：16:9 页面上分别位于页面宽度约 70.94% 和 52.66% 处。
封面主色色块、章节图片分栏和白色章节分栏共用这套斜边几何；默认章节页是整页主色。
主题中的 `\campussplitmidfraction`、`\campussplitangle` 定义这两个参数。
红线版本会标出斜边、中点所在竖线以及角度的测量方向。
标志通过等比缩放，使左边缘与斜边中点所在的竖线对齐，即页面宽度的 61.8% 处；
右边缘停在固定的右边距上，右、下边距均为一个 `\large` 的 `\baselineskip`
（当前为 14 pt，约 4.92 mm）。宽度按 `页面宽度 - 左边距 - 右边距` 自动推导，
高度由素材比例自动确定；当前白色标志约为 56.20 mm × 18.86 mm。
左边距由 `\campussplitmidfraction` 推导，右、下边距分别由
`\campuswordmarkrightskip`、`\campuswordmarkbottomskip` 定义。
启用红线开关时，会标注标志外接矩形、实际宽高、左边缘的 61.8% 对齐线，
以及右、下边距所用的 `\large` 行距基准和实际长度。

公式示例位于 `examples/sections/math-examples.tex`，展示行内数学、多行对齐、梯度、
矩阵和分段函数；`examples/sections/bibliography-guide.tex` 展示文献字段、角落引用和文末列表的对应关系。
两个文件分别由基础页面章节和论文讲解章节引入，通过 `examples/example.tex` 编译查看。

### 汇报与示例目录

用户汇报以 `main.tex` 为入口，元信息写在 `sections/metadata.tex`，
章节直接写在 `sections/01_intro.tex` 等文件中；所需文献放在 `bibliography/`。
公开演示由 `examples/example.tex` 引入 `examples/` 中的正文与文献，两个写作区独立维护。
Agent 可以参考演示中的用法，在用户章节中编写所需页面。

从旧版升级已有汇报时，将原 `sections/talk/` 中的文件移到 `sections/`，
并同步更新 `main.tex` 和章节内的 `\input` 路径。若目标已有同名文件，先核对内容再合并，
保留原始素材与文献；现有汇报也可以暂时沿用旧路径，构建命令不变。

### 分文件组织完整示例

`examples/example.tex` 存放演示配置与章节入口，标题信息和正文分开放：

```text
examples/sections/
├── metadata.tex       标题与个人信息
├── harness-guide.tex  用户提供思路与素材、agent 制作与交付的说明
├── 01_basics.tex      基础页面、公式与图像
├── 02_papers.tex      论文讲解与引用
├── 03_callouts.tex    提示框、定义与示例
├── 04_navigation.tex  四小节导航布局
├── 05_media.tex       视频、参考文献与致谢
├── layout-guide.tex   页面对齐参考线
├── font-guide.tex     字号与用途
├── math-examples.tex  公式示例
├── code-guide.tex     代码展示
├── bibliography-guide.tex 文献用法
└── code/normalize.py  演示中读取的代码源文件
```

正文用 `\input{examples/sections/01_basics.tex}` 等命令按入口中的顺序组合，
章节文件只包含内容，不重复写 `\documentclass` 或 `\begin{document}`。
要给示例增加章节时，在 `examples/example.tex` 中添加一条 `\input`；重排这些语句即可调整章节顺序。
资源和嵌套 `\input` 路径相对于项目根目录，例如章节中使用
`theme/general/assets/backdrop.pdf` 和 `examples/sections/math-examples.tex`。
查看示例时从根目录运行 `make MAIN=examples/example` 或 `make draft MAIN=examples/example`，不单独编译章节；
`latexmk` 会追踪这些文件的变化。调整顺序后同步核对逐页备注。
演示片段与所属章节同放在 `examples/sections/`，由章节中的 `\input` 引入。
自己的汇报先按 `outline.md` 整理并确认大纲，再由 agent 组织在 `main.tex` 与 `sections/` 中，流程见 [Agent 制作指南](agent-authoring.md)。

`examples/example.tex` 在封面后先介绍推荐使用方式，再按“基础页面与图像、论文讲解与引用、提示框、导航布局、媒体与收尾”组织示例，
五节分别包含 1、2、3、4、5 个 subsection，覆盖单列、两列及奇数项最后一行的排列。
每节均显式调用 `\sectioncoverpage`，展示本节标题、全部小节和一句导读；第二节起始页前另有一次内容总览。
五节使用 `theme/general/assets/backdrop.pdf` 的原创几何背景，
展示左侧主色背景文字、右侧斜边图片的样式；原图右边缘贴齐页面右边缘，
可直接修改原图来调整显示区域。新演示文稿的章节起始页默认使用整页主色背景；
需要图片样式时，把图片路径传给 `\sectioncoverpage`。
EVA 主题省略背景参数或使用 `[profile]` 时，会自动绘制右侧标题卡；
前面的章节轮换四种日文构图，最后一节以「終。」收尾。详见 [EVA 主题说明](../theme/eva/README.md)。
每节内先展示效果，再介绍对应命令，便于复制使用。新增 section 时可沿用该结构，起始页可以按需增删。

微调封面、章节起始页或致谢页时，在所选入口（`main.tex` 或 `examples/example.tex`）的文档类选项中加入
`layoutguides=true`，再运行 `make draft`：

```tex
\documentclass[language=chinese,layoutguides=true]{campusbeamer}
```

主题会在这些页面叠加红色边界、对齐线，
并标出各区域字号、字号点数和实际 `\baselineskip` 数值；封面与致谢页还会逐行标出元信息的字号和行距。
章节页会标出编号、标题、小节清单/导读的字号，以及页顶→编号、编号→标题、标题→列表、
列表→导读和导读→页底的实际竖直间距。各箭头给出 `baselineskip` 倍数和所依据的字号；
编号到标题的间距基于 `\Large`；标题到列表、列表到导读的间距基于 `\normalsize`。
完成检查后删除 `layoutguides=true` 或改为 `layoutguides=false`，再运行 `make`
生成无标注的最终 PDF/PPTX。开关默认关闭，不提供命令形式的开关。

主题自带的标签可以统一切换语言。在文档类中设置
`language=chinese`（默认）或 `language=english`；该选项会切换目录标题、
section 起始页的编号标签、指导教师标签、参考文献页标题、致谢文字、图表标签和提示框的默认标题。
用户自己写入的 section、subsection、导读、正文和自定义提示框标题不会被翻译。
文档类也随语言选择是否加载 xeCJK；英文标签配中文正文使用 `cjk=true`。
`\campussetlayout{template language=...}` 只切换标签，不加载或卸载宏包。

中英文共用字号、行距和对齐位置。同时显示汇报人与指导教师时，封面及致谢页的两行标签
（英文为 Speaker／Advisor）以当前字体下两者自然宽度的最大值作为共同宽度；
较长标签保持自然字距，较短标签按字符两端对齐。冒号另占 `1em`，
使两行冒号和姓名起点一致。致谢文字与日期的底部按实际字形边界对齐，
英文中 `y`、`g` 等字母的下伸部分也计入其中。

- `\fitgraphic[width=.8,height=.6]{file}`：把图片或 PDF 等比例放入页面宽度
  80%、页面高度 60% 的方框中。
- `\fitgraphic[width=.8,height=.6,page=2]{file.pdf}`：插入多页 PDF 的第 2 页。
- `\fitfigure[width=.8,height=.6]{file}{图注}`：生成包含自动适配素材和图注的
  完整 `figure`；图注写成空参数 `{}` 时不显示图注。
- `\begin{paperframe}{论文标题}{key1,key2} ... \end{paperframe}`：生成论文
  讲解页，并在右上角自动插入一篇或多篇引用；页眉自动显示当前 subsection。
  在文献键之后添加 `[bottom-left]` 或 `[bottom-right]` 可选择左下或右下位置。
  条目中的 `userb`、`userc`、`usere`、`userf` 可自动追加机构、发表 venue（预印本写 `arXiv`）、引用量和统计日期，
  样式与当前角落引用保持一致。
- `\begin{rightimageframe}[image width=.40]{标题}{图片} ... \end{rightimageframe}`：
  生成右侧图片页，图片不覆盖导航和页脚，左侧保留正文空间。
  默认 `align=right` 将图片右边缘贴齐页面；可加 `align=center` 在图片区域内居中取景，
  适用于人物肖像等主体偏中间的图片，切换页面比例后应检查裁切。
- `\sectioncoverpage[图片]{导读文字}`：按需生成当前 section 的起始页；主标题和编号自动取当前
  `\section`，副标题区域自动列出该 section 下的全部 `subsection`，调用者只需提供图片和导读文字。
  可选参数也可填 `white`（左侧保持主色、右侧纯白）或 `primary`（整页主色、白色标题）：
  `\sectioncoverpage[white]{导读文字}`、`\sectioncoverpage[primary]{导读文字}`。
  省略可选参数或写 `[]` 时使用主题默认背景：EVA 为动态标题卡，其余内置主题为主色背景（general 为石墨灰）。
  `[profile]` 也可显式选择主题绘图；显式图片路径或 `primary`、`white` 则覆盖主题绘图。
  图片默认不裁边。先等比例缩放覆盖右侧面板，再读取缩放后图片的实际宽度，按“左边位置 = 页面宽度 − 缩放后宽度”放置，使图片右边缘与页面右边缘重合；竖直方向居中，最后按斜边区域裁切。可直接调整原图来改变显示区域，图片自带白边也按原图显示。
  需要手动改变取景时，可在导读之后附加 `[trim right=.112,align=center]`：`trim right` 按原图宽度比例裁去右边缘，`align=center` 将照片在右侧面板的外接矩形中居中取景。可根据图片主体和页面比例选择取景；undefined 的 4:3 示例使用居中取景及少量右侧裁边。
  没有 subsection 时自动隐藏列表。每个 subsection 前显示数字编号（如 `1.1`、`1.2`）。
  section 编号使用 `\Large`，subsection 清单和自定义导读语句使用 `\normalsize`。
  1–3 个小节采用单列，4 个及以上自动采用两列，按从左到右、再从上到下的顺序排列；奇数个小节的最后一项位于左列。
  封面、section 起始页和致谢页主标题统一使用 `\Huge` 字号。
  封面和 section 起始页以主标题自身的垂直中心对齐页面中心；多行标题按整个标题文本盒居中。
  封面和致谢页的多行主标题使用一个字号（`1em`）的紧凑行距；含高公式等内容时由 TeX 自动避免行间重叠。
  其余信息跟随标题排布，作者信息和小节数量不会改变标题的居中位置。
  section 起始页中，section 编号与主标题之间留一个 `\Large` 的 `\baselineskip`；
  主标题与 subsection 清单之间、subsection 清单与自定义导读语句之间各留一个
  `\normalsize` 的 `\baselineskip`。
  封面副标题、课程/课题组、汇报人、指导教师（若有）和日期各占当前字体的一个 `\baselineskip`，
  信息行之间没有额外的段落间距。
  封面与致谢页的副标题使用 `\Large`；课程/课题组、汇报人、指导教师和日期使用 `\normalsize`，
  封面中课程/课题组与汇报人、指导教师同为黑色；致谢页全部正文文字为白色。
  主标题下方紧接信息区，不额外留白。
- `\sectiontocpage`：按需生成列出全部 section 的目录页，并突出当前章节；标题自动显示为“目录”或“Table of Contents”。
  `\sectiontocpage[overview]` 使用相同布局，以一致的正常样式显示全部章节，适合在开场展示论文或演讲的完整结构。
  默认值为 `[current]`；两种目录都保留章节跳转，不显示 subsection。
  `\sectioncoverpage` 和 `\sectiontocpage` 都不会由 `\section` 自动调用，二者可以单独使用、同时使用，
  也可以按任意顺序排列。
- 目录、参考文献（含续页）等单行页眉使用 `\LARGE`，文字框底部位于校徽色块底边上方一个 `\tiny` 的 `\baselineskip`（当前为 7 pt）。间隔由主题的 `\campusheaderemptybaseline` 从实际字号读取。缺少小节时也会触发这个兼容回退，但正文制作应补齐小节以使用两行页眉；两种样式的标题左边缘和正文起始位置相同。
- `\cornercite{key}`：在右上角插入一篇默认格式的引用。
- `\cornercite{key1,key2}`：用逗号分隔文献键，每篇引用独立成行。
- `\cornercite[bottom-left]{key}`：将引用放在左下角；也可使用
  `bottom-right`，默认位置为 `top-right`。
  agent 新作讲稿使用 `\cornercite{key}` 和默认 `paperframe`，不自行指定底角位置；
  仅在用户要求或确认后使用位置参数。公开演示保留不同位置以展示 API。
- `\referencespage[shrink][\normalsize]`：汇总正文中已引用文献，内容过多时缩小字号并保持一页。
- `\referencespage[break][\small]`：汇总正文中已引用文献，内容过多时按页续排，并使用指定字号。
- `\referencespage[shrink][\small][twocolumn]`：使用双栏排版；第三个参数省略或写 `onecolumn` 时使用单栏。
- 使用 `\maketitle` 后，文档类默认在文末补一页致谢。已有 `\backmatter` 时不会重复生成。
  需要为致谢页写备注时可显式调用该命令。无需致谢时，使用类选项 `autoclosing=false`。
- `\backmatter`：生成致谢页，并同步显示封面的标题、副标题、课程/课题组、作者、指导教师和日期信息；主标题沿用封面的页面垂直中心锚点。
  信息行分别占用当前字体的一个 `\baselineskip`，不叠加段落间距。右侧两行感谢语句使用 `\LARGE` 并保持右对齐，
  两行基线相距一个 `\LARGE` 的 `\baselineskip`，末行文字下边缘与左侧日期对齐；加入 `[notitle]` 可隐藏主标题。

### 简洁页面与图片背景

需要单行标题和更少导航信息时，在原生 `frame` 上添加 `campusfocus`。
页眉沿用目录页的单行标题样式；页脚仅保留最下面的页码、操作图标与“作者 | 标题”，
隐藏章节、小节导航。普通正文仍使用两行页眉。

```tex
\begin{frame}[campusfocus]{研究全景}
  正文、图表或公式
\end{frame}

\begin{frame}[
  campusbackground=theme/tsinghua/assets/sigs_building.jpg,
  campusbackgroundopacity=.18
]{研究背景}
  正文
\end{frame}
```

`campusbackground` 指定本页的图片或单页 PDF，同时启用简洁样式。
图像保持纵横比，等比缩放至覆盖整张幻灯片，中心与页面中心重合；超出页面的边缘裁去，
不会拉伸或留白。页眉区域透出背景，校徽色块与底行页脚保留。
`campusbackgroundopacity` 是 **不透明度**，取值 0–1，默认 `.18`：0 为完全透明，1 为完全不透明。
图像叠在当前页面底色之上。按照片明暗与内容对比度调整，并检查标题和正文是否清晰。

这些选项仅影响当前 frame，包括它的 overlays 和续页；下一普通 frame 恢复常规布局。
可以与 `fragile`、`allowframebreaks` 和其他 Beamer frame 选项组合。
背景属于装饰素材；承担证据的图片仍使用带图注的正文图像。

### 姓名与职称

封面可以用 `\advisor{姓名}` 增加指导教师信息。该命令是可选的；省略时不增加这一行，填写后会在汇报人
下方显示 `指导教师：姓名`。

需要职称时，将职称和姓名分开填写：

```tex
\author{王芳}
\advisor[副教授]{张晓明}
```

中文版的封面与致谢页会取两个人姓名的最大自然宽度，较短的中文姓名两端对齐；
职称与联系方式不参与宽度计算。导师姓名之后自动留一个当前字体的汉字宽度，再显示职称。
省略 `\advisor` 或使用 `\advisor{}` 时不显示导师行，“汇报人”标签和姓名均保持自然字距，不再预留对齐导师标签的宽度；单字姓名在共同列内左对齐。
英文版保持自然字距，姓名和职称之间用普通空格。包含西文、格式命令或多人标记的姓名保留原排版。
旧的 `\advisor{姓名\,职称}` 仍可编译，但整段作为自由文本显示；需要姓名对齐和自动职称间隔时请使用可选参数写法。
PDF/PPTX 的作者和导师属性保持正常姓名文本，不写入用于视觉对齐的空格。

## 英文 general 示例

`examples/example-en.tex` 是 general 主题的完整英文功能演示，正文在 `examples/english/`。
五章与 52 页顺序对应中文示例，正文、导航、引用字段示例和原生 TeX 备注均为英文。
它使用 `language=english, cjk=false`，无需载入中文排版；主题几何与默认 general 一致。

```bash
make pdf MAIN=examples/example-en
make draft MAIN=examples/example-en
```

分别生成 `build/example-en.pdf` 和 `build/draft/example-en/` 逐页预览。
Release 仅增加 `campus-beamer-X.Y.Z-example-en.pdf`，不打包英文 PPTX。
英文版引用数据库只翻译演示字段的占位说明，论文作者、标题、发表年份等保持与中文示例一致。
修改公开演示功能时同步维护中英文的覆盖范围；翻译可以调整措辞和换行以适应页面。

## 流程图与课堂链接

当页面中的关系适合用图表达时，优先使用
[campus-mermaid](../.agents/skills/campus-mermaid/SKILL.md) 选择合适的 Mermaid 类型：
流程与分支用 flowchart，状态转换用状态图，消息交互用时序图，阶段演进用时间线等。
该 skill 提供按当前 profile 生成共享样式的本地渲染脚本，统一字体、字号、颜色和线条。
颜色从 `maincolor` 和正文色派生，保留 `.mmd`、SVG/PDF 和生成命令。Mermaid 是可选的
预生成工具，不加入默认构建依赖，也不在 `make` 时联网下载。
首次配置请参照 [Mermaid 可选安装指南](installation.md#mermaid-绘图可选)。

图形的最终字号、插入尺寸和版面适配遵循
[AGENTS.md](../AGENTS.md#non-negotiable-boundaries) 中的仓库级图形规则。
精确数学排版、特殊几何和 overlays 可直接使用 TikZ。不用手工文字与
箭头拼图；普通说明句和单个公式箭头不必画图。科研统计图和需精确坐标的图使用绘图工具。

在语义允许时，同层节点使用一致尺寸、对齐基线和等距间隔，并行分支围绕主轴对称排列。
使用 `positioning`、矩阵或统一坐标管理节点，连线从明确的边界锚点出发；调整节点间距与转折点，
使箭头具有清晰的箭杆，避免节点间只剩箭头尖端。以最终插入尺寸检查，不靠放大箭头或缩小节点文字补救。

内容图包括内联 TikZ、预生成 Mermaid 图、流程、拓扑、外部图片与截图。使用标准
`figure + \caption` 或已有图注辅助接口，图注紧邻图下方，说明对象与关系。例如：

```tex
\begin{figure}
  \centering
  \begin{tikzpicture}[node distance=1cm]
    \node[draw=maincolor] (draft) {草稿};
    \node[draw=maincolor,right=of draft] (outline) {详细大纲};
    \draw[->,draw=maincolor] (draft) -- (outline);
  \end{tikzpicture}
  \caption{从用户草稿到详细大纲的内容整理流程}
\end{figure}
```

示例需在导言区加载 `\usetikzlibrary{positioning}`。图注沿用主题字体与间距，
节点标签和页面标题分别定位节点与页面主题。校徽、背景和装饰图形不要求内容图注。
图与图注放不下时精简或拆页，保留正常字号。

课程仓库、学习网站、工具入口、文档和视频等需要听众访问的资源，同页显示
名称和实际 URL，并让可见文字与点击目标完全一致。例如：

```tex
Missing Semester\par\url{https://missing.csail.mit.edu/}
课程视频\par\url{https://www.youtube.com/watch?v=example123}
```

长网址自然折行、拆页或增加条目间距；保留视频 `watch?v=...` 等必要参数。仅供讲者
溯源的辅助来源可以使用短标签并把完整地址写入备注。本地资源显示相对路径，不使用
本机绝对路径作为听众入口。

## 辅助说明框

比较表或流程图作为页面主结构时，相关且必须可见的条件可用一个有具体标题的辅助框组织：

```tex
\begin{notebox}[制作前提]
  详细大纲已确认；正文保留必要证据与限制。
\end{notebox}
```

按语义选择 `tipbox`（操作建议）、`notebox`（条件与补充说明）、`alertbox`（关键限制），
以及定义、示例环境。标题概括说明类别，框内内容与主结构相关；避免机械套框和重复总结。
完整的“主结构 + 条件框”示例见 `examples/sections/callout-layout.tex`。

不需要标题时使用 `campusbox`。它沿用提示框的左侧色条、背景、正文大小和内边距，
完全移除标题栏及其空间。可选参数是颜色，默认为 `tipcolor`：

```tex
\begin{campusbox}
  只显示需要强调的正文。
\end{campusbox}

\begin{campusbox}[notecolor]
  使用备注框配色，不显示标题。
\end{campusbox}
```

可选颜色包括 `tipcolor`、`notecolor`、`alertcolor`、`examplecolor` 和 `definitioncolor`，
跟随当前主题。完整示例第 38 页“无标题正文框”（英文为 “Titleless content boxes”）
专门展示三种配色的无标题框。已有的 `tipbox` 等环境仍使用原来的默认标题和自定义标题规则。

## 代码与终端窗口

`campuscode` 提供深灰代码区、窄标题栏和语言图标。标题栏保留内容类型图标、文件名
或路径以及类型标识；不添加窗口控制圆点。可选的 `caption` 位于代码区下方，使用
图表 caption 相同的字体、字号、间距和换行方式补充全局说明。
“代码”（英文为 `Code`）前缀使用主题色，具体说明使用正常正文色；其中可使用普通 LaTeX 格式，
下划线等特殊字符需按 LaTeX 规则转义。文件名参数则按字面显示。窗口没有阴影，
宽度跟随当前正文或 column；代码使用等宽字体与语法高亮。Python 显示 Python 图标，
`bash` / `text` 显示终端图标（默认类型标签分别为 `Shell` / `Terminal`），Java 显示 Java 图标，其他语言使用通用代码图标。
图标来自 TeX 自带的 Font Awesome 5 包，无需下载图片。

```tex
\begin{frame}[fragile]{归一化函数}
\begin{campuscode}[language=Python,numbers,caption={保留缩进，便于讲解函数结构。}]{normalize.py}
def normalize(values):
    total = sum(values)
    return [value / total for value in values]
\end{campuscode}
\end{frame}
```

直接输入代码时，外层必须是 `frame[fragile]`，`\end{campuscode}` 和
`\end{frame}` 分别独占一行。文件名参数按字面显示，下划线无需转义。
默认语言为 `Python`，默认不显示行号；示例中的 `numbers` 等同于 `numbers=true`。
每个窗口独立恢复默认设置。

```tex
\begin{frame}[fragile]{运行示例}
\begin{campuscode}[language=bash]{Terminal}
$ python normalize.py
[0.2, 0.3, 0.5]
\end{campuscode}
\end{frame}
```

命令与输出是静态文本，编译不会执行代码，不需要 shell escape、Pygments 或新增 Python 依赖。
终端转录用 `bash`，无需语法高亮的日志用 `language=text`。其他语言采用 listings 的名称，
例如 `C++`、`Java` 或 `{[LaTeX]TeX}`；当前图标匹配使用上述大小写。

已有代码文件使用 `\campusinputcode[选项]{文件名或路径}{文件路径}`，路径相对于项目根目录。
这种用法不含逐字输入，外层普通 frame 即可：

```tex
\begin{frame}{关键实现}
\campusinputcode[language=Python,numbers,firstline=2,lastline=5,firstnumber=2]
  {normalize.py}{examples/sections/code/normalize.py}
\end{frame}
```

- `firstline` / `lastline`：读取的首尾行号，包含两端；默认显示全部。
- `firstnumber`：显示的第一个行号，默认 `1`；摘录文件时可手动设为源文件行号。
- `numbers=false`：隐藏行号。
- `caption=...`：在代码区下方显示不编号的全局说明，不占用图编号；`description=...` 是同义别名。
  省略或留空时不显示说明、不预留说明行；每个窗口独立重置。两者同时使用时以后写的值为准。
- `label=...`：覆盖标题栏右侧类型标签，例如 `Config`；不把配置文件标成 `Shell`。
- `icon=\faCode`：覆盖标题栏图标，也可使用已加载 Font Awesome 5 的其他图标，
  例如配置文件可用 `\faFileCode`。
  自定义 `label`、`icon` 应写在 `language` 之后。

中文注释在启用 xeCJK 的汇报中受支持；英文汇报含中文代码时设置 `cjk=true`。
长行会在词元之间自动换行，单个超长标识符仍需手动改写；窗口不会自动跨幻灯片拆分。
建议一页只展示一个短函数，内容较长时
用文件行范围拆成多页；不要缩小字号来隐藏拥挤。标题栏应简短，完整路径放在备注中，
但听众需要访问的配置或学习入口应在正文显示相对路径或 URL。
实现位于 `theme/campuscode.sty`，由主题自动加载。普通 `verbatim` 环境也可以使用。
完整演示见 `examples/sections/code-guide.tex`。

## Section 与小节导航

最底行在页码右侧提供一排操作图标，起点与左上角校徽色块的右边界对齐：

- 逐页导航：最左侧单页矩形两边的三角按实际放映页后退或前进，每个 overlay 算一页。
- 帧导航：左箭头跳到上一帧的最后阶段，叠页图标的左右两半分别跳到当前帧的第一、最后阶段，右箭头跳到下一帧的第一阶段。
- 浏览与查找：弯箭头分别后退、前进浏览历史，放大镜打开文本查找。这些是 PDF 阅读器操作，需要阅读器支持相应命令。
- 幻灯片总览：四格按钮在 HTML 放映中显示所有页面的缩略图，在支持 `ShowThumbs` 的 PDF 阅读器中打开缩略图面板。启用宏的 PPTM 在 PowerPoint 放映中调用“查看所有幻灯片”。使用普通 PPTX 时，可在 PowerPoint 放映中右键选择“查看所有幻灯片”。
- 全屏：图标组最右侧的四角按钮请求 PDF 阅读器切换全屏，在 HTML 放映中切换浏览器全屏。

这组图标也保留在 `campusfocus` 页面，以及关闭章节导航（`navigation=false`）的页面。
图片版和可编辑 PPTX 保留逐页和帧跳转。无宏 PPTX 的全屏放映由播放器启动（桌面 PowerPoint 中可按 Shift+F5 从当前页开始），页内的全屏图标仅保留外观。实验性 PPTM 为全屏按钮绑定了 VBA，可从窗口放映切入全屏，实际行为仍待桌面 PowerPoint 验证。其他失效或不支持的链接仍按原有规则检查。

普通页页脚包含两行紧凑文字导航：上方列出当前 section 下所有 subsection，下方列出当前
`part` 内所有 section 名。当前 section 和 subsection 使用主题强调色，其余项目使用较浅的颜色；
导航栏中的 section 保留序号，subsection 使用 `section.subsection` 层级序号；section 起始页中的
subsection 列表显示 `section.subsection` 编号与名称。
点击名称可以跳到对应页面。同一行的项目按页面宽度均匀分布。两行导航使用页脚的字号、
行高和下沉深度。三行共用页脚 `\scriptsize` 字体的 `\baselineskip` 作为固定网格基准，
每行总高度为 `1` 个基准（盒高 `0.80`、下沉深度 `0.20`），不随页内字号切换而变化。
这些尺寸由主题内部统一推导，图片下边界及底部引用位置随页脚总高度同步。
居中位置根据网格行高和实际文字的高度、下沉深度计算，不使用硬编码的偏移量或额外支撑盒留白，
使文字上下边界的中点与色带中点重合；最底部页脚文字采用相同规则。背景色从下方
section 行到上方 subsection 行逐渐变淡。
导航位于页码和作者标题色条之上，
不改变标题和副标题的位置。
标题页、section 起始页、目录页和致谢页不显示导航。
使用 `plain` 样式，不显示导航。`\sectiontocpage` 只列 section 标题，不展开 subsection，避免小节过多挤满页面。

`\section` 不会自动插入起始页。需要时，在 `\section` 后显式调用下面的命令；两种页面可以同时使用，顺序完全由正文决定：

```tex
\section{研究方法与系统设计}
\sectiontocpage                    % 全部 section 的目录页（标题自动生成）
\sectioncoverpage[assets/section.jpg]{本节的导读文字。}
```

导航自动读取 Beamer 的结构，直接使用 `\section` 和 `\subsection` 即可。
示例 `examples/example.tex` 包含多个小节，可观察翻页时的高亮变化：

```tex
\section[方法]{研究方法与系统设计}
\subsection[建模]{问题建模与基本假设}
\begin{frame}{方法概览}
  ...
\end{frame}
\subsection[训练]{训练流程与实现细节}
```

方括号中的短名称用于导航，完整名称用于 section 目录等位置。section 较多或名称较长时，
优先提供短名称；横向导航保持单行，不自动换行。没有小节时，上方 subsection 行自动留空，导航高度
保持一致。导航名称和链接需要至少两轮 XeLaTeX，`latexmk` 会自动完成。

```tex
\documentclass[language=chinese,navigation=true,cornerwidth=4.8cm]{campusbeamer}
```

`\campussetlayout{section navigation=on/off,corner width=...}` 可以覆盖这些配置。

导航两行和底部页脚的字号由主题统一固定，以保持各行高度和垂直对齐一致。
导航不会增加正文上方的高度，也不会改变标题和副标题的位置。版式参考了 Beamer 官方的
[miniframes 外部主题](https://github.com/josephwright/beamer/blob/main/base/themes/outer/beamerouterthememiniframes.sty)
及[用户手册的导航接口](https://texdoc.org/serve/beameruserguide/0)，
保留原生导航链接，同时将每个 section 和 subsection 放入等宽单元格。

## 图像与引用版式

`\fitgraphic` 的 `width` 和 `height` 是相对于整张幻灯片 `\paperwidth`、
`\paperheight` 的无量纲比例，默认值分别为 `.85` 和 `.60`。命令会创建固定大小
的隐形方框，再将图片或 PDF 页面保持纵横比地水平、垂直居中；内容不会被拉伸或
裁切。方框比例应为正数，通常不超过 `1`。

论文讲解页可以把标题、图片、图注和角落引用写在一起：

```tex
\begin{paperframe}{Paper Title}{paper-key}
  \fitfigure[width=.9,height=.58]{figures/method.pdf}{Method overview.}
\end{paperframe}
```

`paperframe` 自动使用当前 subsection 作为页眉上方的主题名称；文献键参数
同样接受逗号分隔的多个文献键。引用位置可通过末尾的可选参数指定：

```tex
\begin{paperframe}{Paper Title}{key1,key2}[bottom-left][6cm]
  % 正文
\end{paperframe}
```

支持 `top-right`（默认）、`bottom-left` 和 `bottom-right`，与 `\cornercite` 一致。
位置之后的可选参数用于设置本页引用宽度，例如 `[6cm]` 或
`[0.35\paperwidth]`；省略时使用全局 `corner width`。正文中仍可使用
`\setcornercitewidth{...}` 临时调整宽度。
如果引用条目的 `userb`、`userc`、`usere`、`userf` 字段非空，`paperframe` 会在同一引用样式下
依次追加机构、发表 venue 或 `arXiv`、引用量和统计日期；不填写的字段会自动隐藏。
以下为字段填写示意，尖括号内容需要替换为核实后的信息：

```bibtex
userb = {<论文署名机构>},
userc = {<会议或期刊简称，发表年月；预印本填写 arXiv>},
usere = {<引用次数>},
userf = {<统计来源，截至 YYYY-MM-DD>},
```

完整标题仍来自 `title`，年份沿用 `year`；发表 venue、发表年月或 `arXiv` 统一填写在 `userc`。
这些信息逐篇追加在原引用之后，保持灰色、小字号和紧凑行距。
`userf` 随 `usere` 显示；不填写引用量时不单独显示统计日期。
可使用 `make literature QUERY="论文标题"` 搜索 DBLP，再用
`make bibtex DBLP_KEY=conf/... CITE_KEY=MyPaper` 获取 BibTeX 与引用次数快照；
已有条目使用 `make citations DOI=10.../...` 查询。默认引用数来源为 OpenAlex，
可切换 Semantic Scholar；来源与日期写入 `userf`。详见[文献获取流程](literature.md)。
这些字段只用于 `paperframe` 的自动引用，普通 `\cornercite` 和文末参考文献不使用它们。
页眉也可以写在最前面，例如 `\begin{paperframe}[Method]{Title}{key}[bottom-right]`。
需要代码或 verbatim 内容的页面使用普通的
`\begin{frame}[fragile] ... \end{frame}`。

右侧图片页使用普通页面的标题、副标题、页眉和页脚：

```tex
\begin{rightimageframe}[image width=.40,page=2]{Experiment}{figures/result.pdf}
  \begin{itemize}
    \item 左侧可以放置文字、公式或提示框。
    \item 图片保持纵横比，右边缘与幻灯片右边缘重合。
  \end{itemize}
\end{rightimageframe}
```

`image width` 是右侧图片区域占 `\paperwidth` 的比例，默认值为 `.40`；图片会
按可用高度缩放，并在过宽时仅裁去左侧超出图片区域的部分，因此不会侵入左侧正文。
对于多页 PDF，可以使用 `page=...` 选择页面。图片可见区域从页面顶端延伸至页脚
导航上边缘，导航和页脚本身不会被覆盖。若页面包含 verbatim 或代码块，请改用普通的
`frame[fragile]`，并手动安排图文布局。

`main.tex` 的文档类选项中，`navigation=true/false` 控制两层导航，
`cornerwidth=4.8cm` 设置角落引用的默认宽度（默认占页面宽度的 30%）。其余版式由主题固定。
`language=chinese/english` 控制主题自动生成的文字语言和默认中文支持，默认中文。
`\campussetlayout` 的 `section navigation`、`corner width` 和
`template language` 可以做局部覆盖，但不会改变宏包加载。
普通页正文的左右边界采用相同页边距，并与左上角校徽色块的左边缘对齐；普通页标题和副标题从校徽色块右侧
再留一个 `\normalsize` 的 `\baselineskip`，避免与校徽重叠。上方使用 frametitle 字号显示 subsection，下方的页眉副标题行使用 `\normalsize` 显示 frametitle；正文应同时具备非空的小节和本页标题，避免触发缺少 subsection 时的单行兼容回退。
页眉纵向采用三行基线网格：最上方空行占一个 `\tiny` 字体的 `\baselineskip`，中间标题行占一个 `frametitle` 字体的 `\baselineskip`，副标题行占一个 `framesubtitle` 字体的 `\baselineskip`。
该网格从幻灯片上边缘开始，校徽色块作为左上角独立元素覆盖在网格旁边。
校徽色块底边与副标题行的底部对齐；色块左边距以及正文左右边距均采用普通页眉标题字号的一个
`\baselineskip`，色块右边到页眉标题和副标题的间距为一个 `\normalsize` 的
`\baselineskip`，由 `\campusheadertextgap` 控制（当前为 13.6 pt，约 4.78 mm）。
校徽使用配置中的 `\schoolemblemondark`（默认白色图案）和
`\schoolemblemonlight`（general 为黑色图案），背景色块由主题绘制：白色页面上为主色，
主色章节页上为白色。色块宽度为 `\Huge` 与 `\tiny` 的 `\baselineskip` 之和（当前为 30 + 7 = 37 pt），高度采用页眉三行网格。
透明校徽等比缩放并水平居中，其外接矩形到色块左、右和下边各留 `3.5 pt`。
因此当前校徽宽度为 `37 - 2 × 3.5 = 30 pt`；
上方留白由色块高度与校徽高度自动确定。图片尺寸和留白分别由主题中的
`\campuslogoimagewidth`、`\campuslogopadding` 推导，色块本身的几何尺寸保持独立。
description 的可选参数是标签列的**宽度样本**，Beamer 不自动寻找最宽标签。使用当前
字体与字号下实际最宽的标签作为样本，标签右边界和说明文字起点才能对齐；
按字符数估计会受中英文、空格和字体差异影响。例如：

```tex
\begin{description}[Host / HostName]
  \item[Host / HostName] 主机别名与服务器地址
  \item[User] 登录账号
  \item[IdentityFile] 密钥文件
  \item[IdentitiesOnly] 认证选项
\end{description}
```

换字号或放入双栏后重新核对实际宽度；保留正常换行，避免手工空格和负间距。
右侧图片页会依据相同的正文区域自动调整左侧内容宽度。

### 网页来源引用

文献使用 `\cornercite{key}`。网页、教程或工具文档使用
`\campusdoccite{来源名称}{URL}`，默认在右上角同时显示名称和完整可点击地址，
沿用角落引用的字号、灰色、宽度与边距，URL 使用等宽字体；它不新增文献编号或修改 `.bib`。

```tex
\campusdoccite{示例文档}{https://example.org/config\#Options}
```

URL 参数按普通 LaTeX 参数书写，特殊字符如 `#`、`&`、`%` 分别写成
`\#`、`\&`、`\%`；输出保留实际 fragment 和 query。多来源合并到一个引用块：

```tex
\begin{campusdoccites}
  \campusdoccite{配置文档}{https://example.org/config\#Forward}
  \campusdoccite{视频资料}{https://example.org/watch?v=demo123\&lang=zh}
\end{campusdoccites}
```

同页文献与网页也可将 `\cornercite` 放入该环境。单独多次放置角落块会占用同一锚点，
同页来源应合并。上面的地址是接口测试示例；正式演讲填写已核实的来源。

超长地址不能在正常引用字号下与双行页眉共存时，用 `\campusdoccite*` 在角落显示
简洁来源名，并在同页正文显示具名完整 URL。星号形式只用于这个布局备选方案：

```tex
\campusdoccite*{扩展文档}{https://example.org/documentation/network/settings\#Options}
扩展文档\par
\url{https://example.org/documentation/network/settings\#Options}
```

检查来源名与正文地址的对应关系、点击目标及页眉净空。页面正在讲解的配置文档
或学习入口保持可见地址；只有辅助讲者溯源的信息可放入备注。传统论文引用仍按原有格式输出。
来源汇总页复用大纲中已核实的名称与 URL；简单 URL 宏可传入接口，以共享同一条地址。

单页需要不同宽度时，在 frame 内、引用命令之前使用 `\setcornercitewidth`：

```tex
\begin{frame}{实验结果}
  \setcornercitewidth{6cm}
  % 本页正文
  \cornercite{Zadeh2017TensorFN}
\end{frame}
```

此设置仅影响当前 frame 中之后生成的角落引用，下一页自动恢复全局宽度。
也可以写成 `\setcornercitewidth{0.35\paperwidth}`。三个引用位置共用此宽度；
在 `paperframe` 的正文中使用同一命令，也会作用于该页自动生成的引用。
该设置不改变引用的字号、边缘位置或文末参考文献页。

参考文献字号作为 `\referencespage` 的第二个可选参数设置，例如
`\referencespage[shrink][\small]` 或 `\referencespage[break][\footnotesize]`。
第三个可选参数控制栏数：默认是 `onecolumn`，也可以写成
`\referencespage[shrink][\small][twocolumn]` 使用双栏排版。

参考文献汇总页固定使用数字标签；配合 `sorting=none` 时，标签按照文献首次被
引用的顺序排列。个人汇报默认保留原生角落引用。行数太多时，先加宽 `cornerwidth`，
检查与两行页眉的间距，再考虑调整正文或拆页。仅在用户明确要求自定义短文本时使用
`usera = {...}`，该字段不会替换汇总页的数字标签。条目中的 `shorthand`
会按 `usera` 处理。

`.bib` 字段的显示规则（当前 `biblatex` / IEEE 配置）：

- 文献键是 `\cornercite{...}` 的查找标识，本身不作为论文标题输出。
- 无 `usera` 时，角落引用使用 `author`、`year` 和 `title`；作者姓名的缩写和省略由样式控制。
- 有 `usera` 时，角落引用使用 `usera` 和 `title`，不追加作者或年份。
  因此自定义文本中需要的会议简称、年份应自行写入 `usera`。
- `shorttitle` 仅在缺少 `title` 时作为角落标题的备选；它不会覆盖已有的完整标题。
- 文末列表使用标准文献字段；本例 `@inproceedings` 的 `booktitle` 是会议论文集名称，
  与 `author`、`title`、`year` 一起组成完整出处。其他类型可使用 `journaltitle`、
  `volume`、`number`、`pages`、`doi` 等字段，具体输出由条目类型、样式与选项决定。
- 角落引用不自动打印 `booktitle`、页码或 DOI；`usera` 不替换文末列表的数字标签。
  未引用的数据库条目默认不会列入汇总页。


正文页应按 `section → subsection → frametitle` 组织，保持两行页眉：上行是小节主题，下行是本页标题。
每个新 section 的第一张正文页之前都要声明非空的 `\subsection`，短章节也可只设一个小节供多页共用。
小节名称概括主题，本页标题表达具体信息，不需要逐页填写 `\framesubtitle`：

```tex
\section{实验结果}
\sectioncoverpage[primary]{本节介绍实验设置与结果分析。}
\subsection{性能对比}
\begin{frame}{主要结果}
  % 页眉上方自动显示“性能对比”，下方显示“主要结果”。
\end{frame}
\begin{frame}{消融实验}
  % 沿用相同 subsection，只更换本页标题。
\end{frame}
```

`\begin{frame}{标题}` 的标题参数等价于在 frame 内使用 `\frametitle{标题}`。
封面的 `\subtitle` 是整场报告的副标题，仍可按需填写。

示例文件还专门包含了分别拥有 1、2、3、4、5 个 subsection 的 section，便于检查单列、偶数项两列和奇数项两列的显示效果。
其中“版式对齐检查”页会用贯穿页面的红色参考线标出校徽、正文、普通页标题、页脚色带和页面中轴，方便直接比较不同页面的几何位置。
