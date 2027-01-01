# 使用与交付

以下命令从技能根目录执行。输出应指向工程内新版本，视频遵循用户指定目录。工具由 <code>studio.py</code> 调度，各模块可以单独运行，不依赖父目录中的旧技能。

运行 `python3 -B scripts/studio.py doctor` 查看 Python、浏览器、CAD、Blender 与导出环境。可加 `--json` 给自动化脚本使用。在 Windows 上将命令开头的 `python3` 换成 `py -3`。本机有公共渲染入口时优先使用，其他电脑使用当前 Python。

## Blender 与工坊模型相互复用

从[连接说明](blender-bridge.md)开始。`scripts/blender.py model` 产生的 assembly.json 可以作为 studio.py 的输入，已有的工坊项目也可通过 `scripts/blender.py model 新目录 --input "项目/02 设计资料/assembly.json"` 新建可回读的 Blender 和 GLB 文件。需要重新建模时调整源参数，保持实例编号与图号。

## 从题目到可交互模型

1. 先提取任务书中的刚性指标和验收格式，按[方案与校核](../modules/design/references/design.md)选工况。列出决定运动的参数与依赖关系、已知尺寸的来源、要验证的最坏位置和已有资产。无尺度照片只做概念初版。对陌生设备优先查制造商原图、标准和论文。
2. 仿照 [slide.py](../modules/design/scripts/slide.py) 或 [tiller.py](../modules/design/scripts/tiller.py) 写自己的参数生成脚本，从技能的 modules/design/scripts 导入 mechanism。先建驱动和最可能干涉的件，检查右手系、mm、角度、转速、孔轴关系。每个图号对应一份几何。复杂齿形、曲面、闭环、柔性件和接触求解超出平面拉伸模板时另写几何后端，保留组 ID、姿态、驱动、报告字段和映射。
3. 用 [推演配置](direction.md) 写出要保留的部件、沿哪个装配点推进、要复算哪个判断。展示任意项目时删掉不适用的示例值。

```sh
python3 -B modules/design/scripts/preview.py 课题.json 首版.html
python3 -B scripts/studio.py build 方案A --input 课题.json
python3 -B scripts/studio.py build 方案B --input 课题B.json --full --report 审定汇报.json
python3 -B scripts/studio.py check 方案B
```

没有现成题目且需要体验时，可以直接试用下列命令。已有输出目录会停止，换一个目录保留旧版。

```sh
python3 -B scripts/studio.py build 旋耕机 --example tiller --full
python3 -B scripts/studio.py build 联轴器 --example coupling --diameter 160 --bore 40 --bolts 6 --pitch 120 --full
python3 -B scripts/studio.py build 六组刀盘 --example tiller --stations 6 --rpm 450
python3 -B scripts/studio.py build 滑台 --example slide --stroke 120 --rate 25 --cad
```

## 输出和依赖

- 基础构建只需 Python 3.9+。生成可转动结构、设计资料和计算、BOM、实例坐标、校核判据、SolidWorks VBA 模块、导师讨论材料、推演依据、可暂停演示与镜头表。HTML 使用内置 Three.js，不走 CDN。基础版不会生成 STEP、Blender 或 PPTX。
- `--cad` 使用 CadQuery 和 ezdxf。通过 `--cad-python` 指定已有环境，或查找相邻 .venv。建议独立环境使用 cadquery 2.6.1、ezdxf 1.3 以上的 1.x 版本。读取实际检查记录，A3 三视图用于外形审查，DXF 为初始位局部轮廓。完整制造图另行标注基准、公差、配合、材料与工艺。按[SolidWorks 验证](../modules/design/references/solidworks.md)在授权 Windows 环境测试 BAS 和原生装配。
- `--blender 可执行文件` 生成独立工程。`--full` 同时做 CAD、Blender 5.x、渲染插图、可编辑 PPTX 与备注。可用 `--report 审定汇报.json` 指定[汇报稿](../modules/design/references/defense.md)。未改动的默认旋耕机可用原教学汇报，其余新题自动生成同参数的基础草稿。先核正文、备注、图号、投影可读性，再按课题写实际开题、中期、答辩及说明书。自动草稿不得冒充已按学校模板验收的定稿。
- 在既有同版的 design/scripts/build.py 新产物上可用 `python3 -B scripts/studio.py finish 新项目` 增补评审、推演和检查。只对本工具新建且尚无推演和同名报告文件的目录使用。已有修改的项目从源文件另建版本。不要对未知旧工程直接执行。
- 命令遇到缺项先看已生成文件。需要视频和报告互相独立时，另用 [swarm_cursor.py](render.md) 读取 02 设计资料/assembly.json。检查失败保留记录，定位失败项，不复用错版数据。原生 SLDASM、工程图、FEA 与实机试验只有实际完成并验证才报告。
- 涉及现场工况、温升、受力或寿命时，补齐载荷、约束、许用值和材料来源。报告把输入、计算、对照、实测分别交代。不能因几何扫描通过而判断机器安全。

## 原理片和导师汇报的交接

```sh
python3 -B scripts/swarm_cursor.py project --source "方案B/02 设计资料/assembly.json" --seconds 36 --fps 60 --fx --narration "配音工程/镜头与旁白.json" --out "成片.mp4"
python3 -B modules/film/scripts/timeline.py "配音工程/镜头与旁白.json" --fps 60 --out 字幕工程
```

不需要机械音效时给 studio.py 加 `--silent`。可通过 `--brand-dir` 或 `--no-brand` 控制署名。也可给 studio.py build 加 `--video 新视频.mp4 --narration 剪辑表.json --seconds 36`。首次旁白制作时先用相同参数生成无声网页，按实听时长确定镜头，再出片。答辩使用互动页指到关键件，测量时切推演，投影电脑不能用 WebGL 时用 Blender 插图和离线视频。

校验命令会查交互 HTML、推演内嵌几何、BOM、坐标、BAS、判据、检查记录和 PPTX 正文备注。核对一张真实图纸的尺寸、一个危险姿态和一条须待试验确认的结论。视频需单独验播和完整解码。最终回复链接到实际文件，分别说明验过什么、哪些是示意、还缺什么。打包前在独立路径重建，不带系统环境、公共署名、个人凭据或未授权资料。
