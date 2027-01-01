<h1 align="center">⚙️ 零一机械工坊</h1>

<p align="center">一套技能，完成 Blender 建模、群光标装配、机械原理推演和答辩汇报。</p>

<p align="center"><strong><a href="https://xiaosike.github.io/01-mech-studio/">打开三维展台</a></strong>　·　<a href="https://github.com/XiaoSiKe/01-mech-studio/releases/latest/download/swarm-cursor.zip">下载总技能包</a>　·　<a href="#安装">安装</a>　·　<a href="#开始使用">开始使用</a>　·　<a href="#工程交付">工程交付</a></p>

<p align="center"><a href="https://xiaosike.github.io/01-mech-studio/#reducer"><img src="gallery/assembly.webp" width="960" alt="48 支彩色光标分工描出轴、箱体和齿轮，三组轴系装入减速器，箱盖合拢后扫光进入整机展示。"></a></p>

<p align="center"><sub>01 MECH STUDIO　 /　双级斜齿减速器　·　群光标装配节选　·　点击进入可旋转的三维模型</sub></p>

> [!IMPORTANT]
> **只需选择一次「零一机械工坊」。** 已内置 95 个 Blender 专项和 176 份参考资料。建模时可直接运行本机 Blender，或使用已连接的 MCP 工具。需要编辑当前窗口时，先确认工具能读到该场景。[查看连接办法](swarm-cursor/references/blender-bridge.md)
>
> [在线展台](https://xiaosike.github.io/01-mech-studio/)可以直接打开。课堂没有网络时，解压[离线展台](https://github.com/XiaoSiKe/01-mech-studio/releases/latest/download/01-mech-studio-offline.zip)，双击 <code>index.html</code>。两种方式都需要浏览器支持 WebGL 2。
>
> 群光标和 CAD 界面是程序生成的建模动效。示例里的尺寸、转速和间隙用于教学，不能据此判断机器可以加工或安全运行。

## 用一句话试试 Blender

选择「零一机械工坊」并附上建模要求。在 Codex 中也可输入 `$swarm-cursor` 调用。

```text
请连接本机 Blender，新建一个六孔凸缘联轴器。法兰外径 160 mm，
轴孔 40 mm，螺栓分布圆直径 120 mm。法兰用蓝绿色，螺母用金色。
给我带分解动画的 .blend、总装图、分解图和 GLB。
完成后重新打开文件，核对外径、轴孔和螺栓分布。
```

| 总装 · Blender 实渲 | 分解 · 同一模型第 181 帧 |
| :---: | :---: |
| [![蓝绿色凸缘联轴器和六组金色螺母的 Blender 总装图](gallery/blender-fc01.webp)](https://xiaosike.github.io/01-mech-studio/#coupling) | [![两片法兰和紧固件沿轴向拉开的分解图](gallery/blender-exploded.webp)](https://github.com/XiaoSiKe/01-mech-studio/releases/latest/download/FC01-blender.zip) |

[旋转这台联轴器](https://xiaosike.github.io/01-mech-studio/#coupling) · [下载可编辑工程、GLB 和回读记录](https://github.com/XiaoSiKe/01-mech-studio/releases/latest/download/FC01-blender.zip)

示例有 52 个网格实例。生成器在独立进程中保存 Blender 工程，重新导入 GLB，再从两份几何中测量法兰外径、轴孔、紧固件数量、分布圆和角度误差。GLB 保留初始装配姿态，480 帧动画保存在 Blender 工程中。

## 先试一个问题

[旋耕机的刀尖会碰到罩板吗？](https://xiaosike.github.io/01-mech-studio/#tiller) 打开「试调间隙」，先看刀尖转到最高点的位置。点「相切位置」，再把罩板向下拖到底。标尺、刀尖包络和数值会一起变化。

| 设计位置 | 假设罩板下移 55 mm |
| :---: | :---: |
| [![旋耕刀回转半径 217.267 mm，罩板下表面距轴心 255 mm。](gallery/tolerance.webp)](https://xiaosike.github.io/01-mech-studio/tiller.html?cue=6) | [![罩板下移后，红色剖面线标出回转包络越过基准的区域。](gallery/contact.webp)](https://xiaosike.github.io/01-mech-studio/tiller.html?cue=7) |
| **+37.733 mm**　存在间隙 | **−17.267 mm**　轮廓相交 |

数值从刀片的截面顶点和罩板位置复算。完整工程还保留了每隔 1° 的回转记录、对照表和校核判据，便于答辩时说明计算依据。

| 案例 | 可以动手试什么 |
| --- | --- |
| [六孔凸缘联轴器](https://xiaosike.github.io/01-mech-studio/#coupling) | 按轴向分解，再切到法兰端面。用半径、分布圆和孔径复算孔壁余量。 |
| [双级减速器](https://xiaosike.github.io/01-mech-studio/#reducer) | 揭开箱盖，分离三根轴。跳到啮合特写，核对两对齿轮的转向和 14∶1 总传动比。 |
| [侧传动旋耕机](https://xiaosike.github.io/01-mech-studio/#tiller) | 透视机架，沿输入轴追到刀辊。比较名义间隙与假设工况，点选 334 个装配实例。 |
| [双导杆滑台](https://xiaosike.github.io/01-mech-studio/#slide) | 暂停在极限位置，量出端部余量。把行程从 140 mm 改成 128 mm，复算后核对右端多出的 6 mm。 |

## 安装

下载 [swarm-cursor.zip](https://github.com/XiaoSiKe/01-mech-studio/releases/latest/download/swarm-cursor.zip)，将解压得到的 `swarm-cursor` 文件夹放进支持 Agent Skills 的客户端技能目录。全部专项共用一个入口。以下为 Codex 的安装位置，新会话中输入 `$swarm-cursor` 即可调用。

| 系统 | 默认安装后的入口 |
| --- | --- |
| macOS / Linux | `~/.codex/skills/swarm-cursor/SKILL.md` |
| Windows | `%USERPROFILE%\.codex\skills\swarm-cursor\SKILL.md` |

自定义了 `CODEX_HOME` 时使用其下的 `skills` 目录。已有同名技能时先保留本地修改，避免解压出两层同名文件夹。

<details>
<summary>从 GitHub 源码安装并跟随版本更新</summary>

在准备长期保留仓库的位置执行。以下命令适用于 macOS 和 Linux，已有同名入口会跳过链接步骤。

```bash
git clone https://github.com/XiaoSiKe/01-mech-studio.git
cd 01-mech-studio
dest="${CODEX_HOME:-$HOME/.codex}/skills/swarm-cursor"
mkdir -p "$(dirname "$dest")"
if [ ! -e "$dest" ] && [ ! -L "$dest" ]; then
  ln -s "$PWD/swarm-cursor" "$dest"
fi
```

更新时在仓库目录运行 `git pull --ff-only`。需要固定版本时使用[发行页](https://github.com/XiaoSiKe/01-mech-studio/releases)里的安装包。

</details>

## 开始使用

**有任务书**，先对齐几何与验证条件。

```text
$swarm-cursor 读取这份装箱机任务书。先做能点选、运动和分解的三维模型。
跟着一袋大米看它如何被抓起和放下，找出最容易碰到箱口的位置。
用同一版参数生成工程图、计算说明、演示短片和带逐页讲稿的答辩 PPT。
把任务书给定的尺寸、暂定参数和需要实测的数据分开。
```

**已有模型或录屏**，可以只做演示。

```text
$swarm-cursor 用我提供的 STEP 做一段 20 秒群光标装配短片。
分屏描出不同视角，沿装配方向合拢。近景时收起光标，留出两秒看关键配合。
```

### 从终端连接 Blender

需要本机安装 Blender。下面命令从仓库根目录运行，Windows 可将 `python3` 换成 `py -3`。默认创建独立工程，显式传 `--show` 时另开窗口。

```bash
python3 swarm-cursor/scripts/blender.py connect
python3 swarm-cursor/scripts/blender.py plan "参考照片做金属联轴器和分解动画，导出 GLB"
python3 swarm-cursor/scripts/blender.py model demo-fc01 --example coupling --diameter 160 --bore 40 --bolts 6
python3 swarm-cursor/scripts/blender.py inspect demo-fc01/FC01.blend
```

也可以用 `--parts swarm-cursor/assets/blender-base.json` 替换样例参数，生成自定义底座。需要使用工坊内置的本地 MCP 时，`config --workspace` 会按本机路径生成 JSON。连接器接受结构化零件、样例参数和本次任务号，不开放网络端口或通用执行接口。现有 BlenderMCP 和本地脚本可以按建模范围选用。

### 在终端重建样例

从仓库根目录执行。基础构建只需 Python 3.9 或更高版本及标准库，输出目录需为新路径。

```bash
python3 swarm-cursor/scripts/studio.py doctor
python3 swarm-cursor/scripts/studio.py build demo-rt08 --example tiller
python3 swarm-cursor/scripts/studio.py check demo-rt08
python3 swarm-cursor/scripts/studio.py build coupling-study --example coupling --diameter 180 --bore 46 --bolts 8 --paint "#1854D8"
python3 swarm-cursor/scripts/studio.py build demo-slide --example slide --stroke 128 --rate 24
python3 swarm-cursor/scripts/swarm_cursor.py demo --html reducer.html
```

打开 `demo-rt08/01 结构演示.html` 可以点选零件、分解复位、调整运动相位。打开 `demo-rt08/08 机械推演/装配与原理推演.html` 可以跳转章节、逐帧查看和改变对照位置。

## 工程交付

[下载 RT08 完整工程](https://github.com/XiaoSiKe/01-mech-studio/releases/latest/download/RT08-project.zip) · [下载离线展台](https://github.com/XiaoSiKe/01-mech-studio/releases/latest/download/01-mech-studio-offline.zip) · [版本与校验值](https://github.com/XiaoSiKe/01-mech-studio/releases/latest)

| 要做的事 | 使用方式 | 额外环境 |
| --- | --- | --- |
| 装配、BOM、坐标表、校核与讲稿 | `studio.py build` 配合 `--example` 或 `--input` | 基础构建使用 Python 标准库 |
| STEP、截面 DXF、A3 三视图与静态干涉 | 加 `--cad` | CadQuery、ezdxf |
| Blender 工程、演示插图、可编辑 PPTX 与备注 | 加 `--full`，有审定稿可加 `--report` | CAD 环境和 Blender 5.x |
| 群光标演示、镜头取帧与 MP4 | `swarm_cursor.py` 支持 demo、project、model、overlay | 取帧用 Chromium 系浏览器，编码用 FFmpeg |
| 原理片旁白、音效和真实录屏叠加 | 传入逐句 WAV 时间表或已有录屏 | 音效用 NumPy、SciPy，录屏用 NumPy、OpenCV |

新课题由 Codex 结合任务书写参数脚本，命令行的 `--input` 读取工坊装配 JSON。已有 STEP、GLB 或 STL 可以直接走模型演示。真实录屏的光标叠加不会操作系统鼠标。SolidWorks 交付包含 VBA 宏源码，需在具备授权的 Windows 环境另行运行、补配合并复核原生装配。

## 深入使用

- [Blender 连接与实操](swarm-cursor/references/blender-bridge.md) · [95 个专项的中文索引](swarm-cursor/references/blender/index.md) · [按需检索脚本](swarm-cursor/scripts/blender_routes.py)

- [技能入口](swarm-cursor/SKILL.md) · [构建与交付](swarm-cursor/references/workbench.md) · [参数与驱动接口](swarm-cursor/modules/design/references/model.md)
- [群光标与录屏](swarm-cursor/references/render.md) · [机械推演镜头](swarm-cursor/references/direction.md) · [原理片制作](swarm-cursor/modules/film/workflow.md)
- [结构校核](swarm-cursor/modules/design/references/design.md) · [SolidWorks 复核](swarm-cursor/modules/design/references/solidworks.md) · [汇报与答辩](swarm-cursor/modules/design/references/defense.md)

运行 `python3 -B -m unittest discover -s tests -v` 检查构建与校核逻辑。运行 `python3 -B tools/showcase.py demo-site` 生成离线展台。三维渲染使用随包提供的 [Three.js r174](swarm-cursor/assets/three-LICENSE)，包含对应 MIT 许可。

## 来源与复用

Blender 专项资料整合自 [arjun988/blender-skills v2.2.0](https://github.com/arjun988/blender-skills/tree/7867ac6d76b274f6b7fce65d53d996e4aed3ef2c)，随包保留[上游 MIT 许可](swarm-cursor/references/blender/LICENSE)和[逐份清单](swarm-cursor/references/blender/manifest.json)。上游的两套客户端镜像仅取一份，改为单入口下的内部手册。可从[导入脚本](tools/vendor_blender.py)核对具体改动。
