# 文档类与前言区

[返回首页](../README.md) · [使用手册](usage.md) · [安装说明](installation.md)

新汇报使用 `theme/campusbeamer.cls`。它继承 Beamer，自动加载 `campus` 主题、
中文支持、默认数学字体和文献配置；不必重复写 `\usetheme`、
`\usepackage{xeCJK}`、`\usefonttheme` 或 `\usepackage{biblatex}`。
使用 XeLaTeX 和本项目的 Make 工作流，通过 `theme=<名称>` 选择 `theme/<名称>/profile.tex` 中的学校配置。
封面默认就是主色斜边版式，无需额外设置。若显式填写，只使用 `\titlebackground{primary}`；
封面颜色通过学校配置中的 `maincolor` 修改。

封面元信息使用 `\title`、`\subtitle`、`\author`、`\course`、`\advisor`、`\date` 和
`\IDnumber`。类会自动将这些字段嵌入 PDF，供 PPTX 导出写入文档属性；无需另外设置导出元信息。
省略 `\date` 时封面使用编译当天的本地日期。`\date{...}` 指定活动日期，`\date{}` 留空。
导师职称用 `\advisor[副教授]{姓名}` 填写；中文版将两人的中文姓名按最大宽度两端对齐，
姓名与职称间留一个汉字宽度。导师可省略，详见[姓名与职称](usage.md#姓名与职称)。
`\section` 的 PDF 书签自动成为 PowerPoint 原生分节，见[转换说明](usage.md#转换为-powerpoint保留跳转链接)。

```tex
\documentclass[theme=general,language=chinese]{campusbeamer}
\campusbibresource{examples/bibliography/refs.bib}
\title{我的研究汇报}
\author{汇报人}
\date{\today}

\begin{document}
\maketitle
\section{研究问题}
\sectioncoverpage[primary]{本节说明要解决的问题。}
\subsection{问题定义}
\begin{frame}{本页的主要结论}
  用简短内容说明论点，并给出必要证据。
\end{frame}
\backmatter
\end{document}
```

所有选项都有默认值，直接写 `\documentclass{campusbeamer}` 即可使用中文版本。
文献文件属于具体汇报，类不会自动指定 `examples/bibliography/refs.bib`；需要引用时用
`\campusbibresource{bibliography/自己的文献文件.bib}`，有多份数据库可调用多次。
原生 `\addbibresource` 也保持可用。
文献支持始终启用，自动配置 `backend=biber,style=ieee,giveninits=true,sorting=none`，
无需设置启用开关。

## 页面比例

```tex
\documentclass[aspectratio=43,theme=general]{campusbeamer}
```

省略 `aspectratio` 或使用 `aspectratio=169` 保持原来的 16:9 布局。
所有内置主题都支持这两个比例，背景图片保持等比缩放并按页面裁切。
切换比例后检查图片主体、图文页和标题与引用的间距；内容不会自动改写。

`make pdf MAIN=examples/example-43` 生成 general 的中文 4:3 示例；Release 附带这份 PDF。
`make examples-43` 可生成所有主题的 4:3 PDF，以及英文 general 的 4:3 示例。
例如 `make pdf MAIN=examples/example-undefined-43`、`make pdf MAIN=examples/example-en-43`。
需要 PowerPoint 时运行 `make MAIN=examples/example-43`，备注与链接保持原有导出流程。

## 原生讲者备注

在 frame 内使用 `\note{...}` 撰写备注；overlay 可用 `\note<1>{...}`、
`\note<2>{...}` 分别说明每个阶段。帧后 `\note{...}` 对应前一帧，适合封面或
生成页面。备注支持普通 LaTeX 段落、列表和公式。

`shownotes=false` 为默认值：PDF 仅含幻灯片，不写入隐藏的备注正文。
设置 `\documentclass[shownotes=true]{campusbeamer}` 后，PDF 左侧为幻灯片、右侧为备注，
可用支持双屏备注的阅读器分别显示。普通阅读器会显示整张双宽页面。
`make` 在两种设置下都把 TeX 备注导入 PPTX，PPTX 页面仍只显示幻灯片。
详细流程见[备注与导出](usage.md#原生讲者备注)。

## 文档类选项

选项由 agent 写在生成入口的 `\documentclass[...]` 中，不必提前填写。功能示例 `examples/example.tex` 列出全部模板选项、
默认值与可选值注释，方便直接修改；实际汇报也可以省略使用默认值的项：

- `aspectratio=169`（默认）或 `43`：选择 16:9 或 4:3。页面分别为 16 × 9 cm 和 16 × 12 cm；
  保持相同宽度、字号与正文边距，4:3 增加纵向空间。PDF 与 PPTX 使用相同比例。
- `theme=general`（默认）、`tsinghua`（清华）、`pcl`（鹏城实验室）、`tokyo-night`（深色）、`undefined`（奶蛙名画）或 `eva`（EVA 标题卡）：选择 `theme/<名称>/profile.tex`；可复制主题目录添加学校，见[主题使用与扩展](../theme/README.md)。
- `language=chinese`（默认）或 `english`：选择主题自动生成的目录、章节标签、
  图表标签、提示框标题、日期和致谢文字。中文版本自动加载 xeCJK；英文版本默认不加载。
  不会翻译用户撰写的正文。
- `cjk=auto`（默认）、`true` 或 `false`：控制中文排版支持。默认随语言选择；
  使用英文主题文字、中文正文或备注时设置 `language=english,cjk=true`。
  `cjk=false` 是供自行安排中文支持的高级选项；它不会删除中文文本。
- `bibstyle=ieee`（默认）：选择 biblatex 样式，例如 `authoryear`。
  改变此项会改变引用或文末参考文献的格式；需要安装相应样式。
- `bibsorting=none`（默认）：按首次引用顺序排列。可用其他 biblatex 排序方案，
  例如 `nyt`；排序与参考文献样式各自生效。
- `mathfont=serif`（默认）或 `sans`：使用衬线数学字体，或使用 Beamer 的
  默认无衬线数学字体。正文使用主题的 Caladea／Carlito 配置。
- `shownotes=false`（默认）或 `true`：控制 PDF 是否包含右侧备注屏。
  备注写在 TeX 的 `\note` 中，PPTX 导出不受此显示开关影响。
- `autoclosing=true`（默认）在使用封面的汇报末尾自动添加原生致谢页。
  显式 `\backmatter` 或 `\backmatter[notitle]` 会替代自动页。设为 `false` 可关闭自动添加。
- `navigation=true`（默认）或 `false`：显示或隐藏页脚的章节／小节导航。
- `cornerwidth=4.8cm`（默认）：角落引用的默认宽度。单页仍可用
  `\setcornercitewidth{6cm}` 局部调整。
- `layoutguides=false`（默认）或 `true`：在封面、章节页与致谢页显示红线诊断。
  只能通过此文档类选项开关，最终导出前关闭。
  普通页面的“版式对齐检查”示例固定显示参考线，不受此选项控制。

Beamer 自身的选项会传递给底层文档类，例如 `handout` 可将 overlays 合并为讲义页。
默认使用 16:9，设 `aspectratio=43` 可切换至 4:3；其他比例暂不支持。通用字体与版式在主题中，学校配色和素材路径在配置文件中。

## 常见用法

英文汇报，有引用：

```tex
\documentclass[language=english]{campusbeamer}
\campusbibresource{examples/bibliography/refs.bib}
```

英文主题文字、中文正文：

```tex
\documentclass[language=english,cjk=true]{campusbeamer}
```

完全不使用文献的汇报：

```tex
\documentclass{campusbeamer}
```

无需指定文献文件或添加 `\referencespage`。文献支持由类自动加载。
若需要正文引用但不需要文末列表，保留文献资源和引用，仅省略 `\referencespage`。

定制默认引用宽度、关闭导航，以及生成讲义：

```tex
\documentclass[language=chinese,cornerwidth=6cm,navigation=false,handout]{campusbeamer}
\campusbibresource{examples/bibliography/refs.bib}
```

`\campusbibresource[...]{...}` 接受原生 `\addbibresource` 的可选参数。
需要其他可运行时调整的 biblatex 设置时，仍可使用 `\ExecuteBibliographyOptions{...}`；
不要再次加载已由类启用的包，以免出现选项冲突。
自定义中文字体时，在启用中文支持后直接使用 `\setCJKmainfont`／`\setCJKsansfont`。

## 改用本文档类

已有的 Beamer 文稿可以改用 `campusbeamer`。把前言里单独加载的主题、xeCJK、数学字体和 biblatex 换成：

```tex
\documentclass[theme=general,language=chinese]{campusbeamer}
\campusbibresource{examples/bibliography/refs.bib}
```

标题、正文、引用和插图可以保留。文献支持由文档类启用。封面默认是主色斜边版式，一般不必写 `\titlebackground`。
语言在文档类里设置：该选项会同时安排中文支持，`\campussetlayout{template language=...}` 只切换主题标签，不会加载或卸载 xeCJK。
导航和引用宽度写在文档类选项里；需要时也可以用 `\campussetlayout` 做局部覆盖。
版式红线使用 `layoutguides=true/false`。

也可以不换文档类，写 `\documentclass{beamer}` 和 `\usetheme{campus}`。
文档类、主题和学校配置都在 `theme/`。复制模板时保留整个 `theme/` 和根目录的 `.latexmkrc`；
`make dist` 的源码包已经包含它们。通过 `make` 或 `latexmk` 编译时会自动配置搜索路径，文档类名称不用加目录前缀。
