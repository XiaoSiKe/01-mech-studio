"""Bilingual, deterministic shortlist. The agent reads only suitable playbooks."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIB = ROOT / "references/blender"
TOPICS = """
# 制作与建模
blender-director|制作总览|统筹 规划 pipeline
blender-modeler|基础建模|基础建模 网格 白模 建模 造型 模型 blockout mesh
hard-surface|机械与硬表面|机械 工业 硬表面 法兰 联轴器 轴承 齿轮 电机 减速器 倒角 布尔 装配 机器人 刀辊 旋耕 滑台 转轴 hard-surface mechanical industrial bevel
prop-artist|道具与产品|产品 家具 道具 杯 椅子 手机 键盘 箱子 产品设计 prop furniture
vehicle-artist|载具与机甲|车辆 汽车 跑车 赛车 船 飞艇 飞机 飞船 机甲 机车 无人机 载具 vehicle spaceship aircraft
environment-artist|环境搭建|景观 地形 山地 自然场景 街区 城市 环境场景 园区 校园 environment terrain
vegetation-artist|植物与植被|树木 绿化 植被 森林 花丛 草地 植物 tree foliage
character-artist|人物与服饰|人物 人体 人物角色 角色 人物建模 人脸 服饰 character human
creature-artist|生物与动物|怪兽 怪物 生物 动物 宠物 小猫 小狗 creature monster
character-archetypes|角色原型|角色原型 职业设定 角色设定 archetype
sculpting|数字雕刻|雕刻 雕塑 刻痕 褶皱 sculpt
meshy-3d|Meshy 外部生成|meshy
reference-image-match|参考图对齐|参考图 按图 照片 图片 图生 三视图还原 实物图 复刻 参考照片 reference
# 场景、材质与镜头
archviz|建筑可视化|建筑 室内 住宅 客厅 写字楼 立面 展厅 家装 建筑漫游 archviz interior architecture
geometry-nodes|几何节点|几何节点 节点散布 点分布 geometry-nodes geonodes 散布
procedural-modeling|程序化建模|参数化 阵列 程序化 管线 管道 线缆 电缆 桥梁 procedural cable
scene-assembly|场景装配与分层|装配 爆炸 分解 组装 大场景 拼装 assembly
set-dressing|场景陈设|布景 道具摆放 陈设 置景 clutter
materials|材质与着色|金属 拉丝 塑料 玻璃 材质 质感 涂层 铝合金 钢 漆 pbr material shader
uv-workflow|UV 与展开|展uv 展开贴图 拆uv uv udim
texture-workflow|纹理与烘焙|贴图 纹理 烘焙 法线图 贴花 texture baking
lookdev|外观调试|外观 样片 色样 外观开发 lookdev
lighting|布光|布光 光照 灯光 灯带 补光 轮廓光 影棚 棚拍 lighting
camera-cinematography|摄影机与运镜|镜头 相机 摄影机 环绕 运镜 俯冲 特写 广角 短片 摄影 camera cinematic
rendering|渲染输出|渲染 效果图 出图 成片 棚拍 透明背景 render cycles eevee
compositing|后期合成|合成 后期 通道 调色 compositing compositor
vfx-fx|视效与粒子|粒子 火焰 烟雾 特效 爆炸烟尘 vfx particles
# 动画与模拟
rigging|骨架与约束|骨架 骨骼 绑定 权重 蒙皮 约束 rigging armature ik
animation|动画与动作|动画 运动 运转 转动 旋转 关键帧 传动 联动 往复 轨迹 分解 漫游 动效 装配过程 animation keyframe
physics-sim|物理模拟|刚体 柔体 物理 仿真 模拟 流体 碰撞 physics rigid-body
cloth-sim|布料解算|布料 织物 衣物 旗帜 布幔 披风 布裙 cloth
hair-groom|毛发|毛发 头发 绒毛 梳理 hair groom
# 优化、导出与复核
retopology|重拓扑|重拓扑 拓扑 减面 retopology retopo
asset-optimization|资产优化|优化 性能 面数 压缩 轻量化 低面数 手机端 optimization polycount
lod-pipeline|多层细节|多层细节 多级细节 lod
collision-proxy|碰撞代理|碰撞体 碰撞代理 碰撞盒 collider ucx
export-pipeline|通用导出|导出 输出模型 跨引擎 export gltf glb fbx obj stl usd usdz abc Alembic
unity-export|Unity 交付|unity
unreal-export|虚幻引擎交付|虚幻引擎 虚幻 unreal ue5 ue4
godot-export|Godot 交付|godot
qa-review|交付复核|质检 回读 验收 复核 排错 qa
# 美术风格
realistic-style|写实|写实 真实感 逼真 拟真 照片级 photoreal realistic
lowpoly-style|低多边形|低多边形 低模 低面 low-poly lowpoly
stylized-style|风格化|风格化 stylized
cartoon-style|卡通|卡通 cartoon
anime-style|日系动画|日漫 二次元 赛璐璐 anime
manga-style|漫画线稿|漫画 黑白漫画 manga
comic-book-style|美漫|美漫 网点 comic
chibi-style|Q 版|q版 萌系 chibi
painterly-style|绘画感|绘画感 油画 水彩 painterly
hand-painted-style|手绘纹理|手绘 手绘风 hand-painted
isometric-style|等轴测|等轴测 等距视角 等角视图 isometric
pixel-art-style|像素艺术|像素风 像素画 pixel-art
voxel-style|体素|体素 方块风 voxel
vector-style|矢量|矢量 插画 vector
minimalist-style|极简|极简 minimalism
retro-8bit-style|八位机|八位机 8bit 8-bit
retro-16bit-style|十六位机|十六位机 16bit 16-bit
psx-horror-style|复古主机低清风|低清恐怖 psx ps1
hd-2d-style|高清二维与三维融合|高清像素 hd-2d
frutiger-aero-style|千禧年透明拟物风|透明拟物 水晶拟物 frutiger-aero
stop-motion-craft-style|定格与手作|定格 黏土 手作 stop-motion clay
dream-weirdcore-style|梦核与怪核|梦核 怪核 dreamcore weirdcore
visual-console-eras|主机时代美术|主机时代 复古主机 console-era
# 世界观与氛围
fantasy-worlds|奇幻世界|幻想 中世纪 奇幻 魔法 fantasy
historical-worlds|历史场景|历史 古代 古建 historical
sci-fi-punk-worlds|科幻世界|科幻 赛博朋克 蒸汽朋克 sci-fi cyberpunk
biome-worlds|生态地貌|沙漠 雨林 冰川 群落 生物群系 biome
apocalypse-worlds|末日世界|废土 末日 apocalypse
cozy-wholesome-mood|温馨氛围|治愈 温馨 cozy
dark-gritty-mood|粗粝暗调|粗粝 暗黑 gritty
dream-surreal-mood|超现实|超现实 梦境 surreal
noir-style|黑色电影|黑色电影 黑色侦探 noir
brutalist-mood|粗野主义|粗野主义 brutalist
neon-retrofuturism|霓虹复古未来|霓虹 复古未来 neon
# 惊悚题材
horror-style|惊悚氛围|恐怖 惊悚 horror
body-horror-style|异变造型|异变 body-horror
cosmic-eldritch-horror|宇宙惊悚|宇宙恐怖 cosmic-horror
folk-horror-style|民俗惊悚|民俗恐怖 folk-horror
liminal-space-style|阈限空间|阈限空间 后室 liminal
indie-horror-aesthetics|独立惊悚美术|独立恐怖 indie-horror
analog-found-footage-horror|模拟影像|模拟恐怖 伪纪录 analog-horror
mascot-puppet-horror|玩偶造型|玩偶恐怖 吉祥物恐怖 puppet-horror
# 玩法与关卡美术
genre-action-combat|动作冒险|动作游戏 格斗游戏
genre-card-party-idle|卡牌与派对|卡牌 派对游戏 放置游戏
genre-metroidvania-roguelike|探索与随机地牢|随机地牢 roguelike metroidvania
genre-narrative-vn|叙事与视觉小说|视觉小说 叙事游戏
genre-open-world-sandbox|开放世界|开放世界 沙盒游戏
genre-puzzle-platformer|解谜与平台|解谜 平台跳跃
genre-racing-sports|竞速运动|竞速游戏 体育游戏
genre-rpg|角色扮演|角色扮演 rpg
genre-shooter|射击类场景|射击游戏
genre-soulslike|高难动作场景|魂系 soulslike
genre-stealth|潜行|潜行游戏 stealth
genre-strategy-sim|策略与模拟经营|模拟经营 策略游戏
genre-survival|生存建造|生存游戏
"""


def topics():
    result = {}
    for line in TOPICS.strip().splitlines():
        if line.startswith("# "):
            group = line[2:]
            continue
        slug, title, signals = line.split("|")
        result[slug] = (group, title, signals.split())
    return result


def guide(slug):
    return "references/blender/" + (
        "references/reference-image-match.md" if slug == "reference-image-match" else slug + "/guide.md"
    )


def shortlist(request, reference=False):
    request = re.sub(
        r"(?:免|不需要|不需|无需|不要|不用|跳过|不做|无须|不|禁止)\s*(?:做|输出|生成)?\s*(?:渲染图?|出图|效果图|灯光|布光|绑定|动画|材质|导出|传动|meshy|贴图|uv)",
        " ",
        request,
        flags=re.I,
    )
    request = re.sub(
        r"\b(?:no|skip|without)\s+(?:render(?:ing|s)?|lighting|animation|rigging|meshy|textures?)\b",
        " ",
        request,
        flags=re.I,
    )
    text = re.sub(r"\s+", "-", request.lower())
    catalog = topics()

    def match(w):
        w = w.lower()
        if re.search("[a-z0-9]", w):
            return re.search(r"(?<![a-z0-9])" + re.escape(w) + r"(?![a-z0-9])", text) is not None
        return w in text

    hits = [
        k for k, (group, title, signals) in catalog.items() if match(k) or any(match(w) for w in signals)
    ]
    core = ["blender-director"]
    if reference or "reference-image-match" in hits:
        core.append("reference-image-match")
    if not hits or all(k in core + ["qa-review"] for k in hits):
        hits.append("blender-modeler")
    if "hard-surface" in hits and "materials" not in hits:
        hits.append("materials")
    if (
        any(k in hits for k in ("godot-export", "unreal-export", "unity-export"))
        and "export-pipeline" not in hits
    ):
        hits.append("export-pipeline")
    if "rendering" in hits and "lighting" not in hits:
        hits.append("lighting")
    order = list(dict.fromkeys(core + [k for k in hits if k != "qa-review"] + ["qa-review"]))
    return [dict(id=k, title=catalog[k][1], file=guide(k)) for k in order]
