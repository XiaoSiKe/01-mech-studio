---
name: swarm-cursor
description: 零一机械工坊。用于豆包或 Codex 的 Blender 建模、参考图匹配、材质、动画、灯光、渲染和导出，以及 SW 群光标装配、机械原理推演、工程校核与毕业答辩。用户说连接 BL、用 Blender 做模型、swarm_cursor 或机械毕设全套时使用。按建模要求选取专项，优先调用可用工具完成真实交付。
metadata:
  display_name: "零一机械工坊"
  display_description: "选择这一个技能，附建模要求或参考图。按需调用 Blender 制作模型、分解动画和渲染图，也能生成结构校核与答辩材料。"
  icon: "./assets/icon.png"
  version: "1.2.0"
---

# 零一机械工坊

以能检查的模型贯穿项目。先找机器上决定结果的一个动作，明确输入、固定件、运动副、输出和读数依据。只要演示就先出能看的版本，要求全套时继续做完设计、校核、推演和汇报。本包只有一个入口。已内置机械设计、原理片、空间推演和 Blender 专项资料。无需用户逐项选择或安装。

## 选择技能并给出建模要求时

1. 从本条要求和附件识别对象、尺寸或比例、用途、风格、输出格式和保留项。用户说“连接 BL”时先验证连接。要模型时直接完成建模和回读。只要说明、规划或排错时按指定范围处理。
2. 按[连接与建模](references/blender-bridge.md)检查工具清单。已有 BlenderMCP 时先读当前场景。新建项目可直接调 `mech_blender_probe` 和 `mech_blender_build`，或在有本机执行权的环境中从本技能目录运行 `python3 -B scripts/blender.py connect`。只在工具成功返回后说明已连通，并说明是已有窗口还是独立后台进程。当前窗口不可达时不能把新后台场景当成原场景。没有本地工具时给可执行的项目脚本或建模清单和最短接入说明。
3. 按[专项索引](references/blender/index.md)或 `scripts/blender.py plan "建模要求"` 选本题所需的几份资料。[总导演](references/blender/blender-director/guide.md)帮助安排顺序，[硬表面](references/blender/hard-surface/guide.md)、[材质](references/blender/materials/guide.md)、[摄影机](references/blender/camera-cinematography/guide.md)和[动画](references/blender/animation/guide.md)按题材取舍。参考图任务先看[相机与轮廓比对](references/blender/references/reference-image-match.md)。保留原有工作，先定比例和大形，再补连接、倒角、表面和灯光。不要把外观倒角等同于设计尺寸。
4. 用[复核流程](references/blender/qa-review/guide.md)检查实际生成的文件、单位、基点、运动和预览。写清交付路径、验证结果与尚缺条件。用户指定打开时，在新窗口显示结果。现有项目先读后改，保留原件。外部生成或收费服务只在用户指定并授权后使用。

如需确认依赖，从技能目录运行 `python3 -B scripts/studio.py doctor`。基础构建仅需 Python 3.9 以上标准库。用 `--example tiller --stations 6 --rpm 450` 或 `--example slide --stroke 128 --rate 24` 可快速验证换参数。联轴器用 `--example coupling --diameter 160 --bore 40 --bolts 6`。对群光标演示与推演 HTML，打开同一文件时在网址末尾加 `?scene=1` 可以直接检查三维姿态，默认打开是带分镜的播放器。

## 按素材开始

| 需求 | 做法 |
|---|---|
| 只有题目、任务书、参考图，想自动建模或做毕设 | 按[设计流程](modules/design/workflow.md)做方案比较，先写本题的参数脚本，再按[构建与交付](references/workbench.md)生成项目。可复用的部件、驱动和编号在 [Assembly 接口](modules/design/references/model.md)。 |
| 已有本工坊的 assembly.json | 用 `project` 直接读取实体、运动轴、拆装位移、判据和证据点。先确认版本，按[机械推演](references/direction.md)设计最能证明结论的一镜。 |
| 已有 STEP、STP、STL、GLB 或 SW 录屏 | 按[群光标渲染](references/render.md)选 `model` 或 `overlay`。保留源几何和原声。仅有原生 SLDASM / SLDPRT 时先检查可用的授权转换路径或配套中性文件。 |
| 只想看效果或明确要同款减速器 | `demo` 做双级斜齿减速器。要看机械全流程可用 `--example tiller`，往复机构用 `--example slide`。用户指定别的机器时按实际对象建模，不能套演示件冒充。 |
| 机械原理短片、拆解、文案、分镜 | 按[原理片导演](modules/film/workflow.md)从结果倒推。明确题材、画幅、证据与声音。群光标适合建模段，接触、读数和结论镜头让出视野。 |
| 开题、中期、导师汇报、毕业答辩、改稿 | 先读已有模型和证据，按[阶段与答辩](modules/design/references/defense.md)组织说明书、PPTX、讲稿、追问及修改记录。只做汇报时不重建用户原工程。 |

## 一套数据，两种演示

1. 以任务书、实测或已有模型为先，关键量标明单位、工况、来源和暂定项。缺失尺寸可给清楚标注的概念方案，遇到会改变原理、接口或验证结论的缺口再集中确认。新题保留建模源脚本及计算依据。若需要引用参数、标准、研究或选型资料，核对对应一手资料。
2. 同一参数版本先交可旋转点选、驱动、爆炸、透视和核对间隙的 HTML，再做可播放、暂停、逐帧检查的推演。证据按“观察、假设、模型预测、对照、边界”组织。用真实零件 ID、投影位置、轨迹和几何差值指引镜头。开场快，证据出现时稳，结束回到同一台机器。按题材取舍，避免无关飞线。
3. 全套用 `scripts/studio.py build 新目录 --input 本题.json --full`，有审定稿时加 `--report 汇报.json`。执行细节见[构建与交付](references/workbench.md)。生成的 HTML、BOM、校核表、BAS、CAD、Blender、讲稿和推演应能回到同一项目代号及版次。需要视频时实际渲染，复查署名和片尾。工具缺失时继续能做的部分，精确区分生成、回读、原生运行、分析与实测。
4. 交付前运行 `scripts/studio.py check 项目目录` 并实际打开交互页，检查运动方向、极值、分解复位、接触前中后、字幕、可编辑正文与备注。静态检查不能代替连续碰撞、强度、寿命或实机验证。模拟界面标明动效，禁止把导出宏描述成已在 SolidWorks 成功执行。

本技能目录为命令起点。模块内的相对命令从各自的 `modules/design`、`modules/film`、`modules/geo` 执行。输出用项目内的新路径，视频及公共资源按当前项目约定。保留用户修改，不覆盖旧版。
