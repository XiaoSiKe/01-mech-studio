# Blender 专项索引

下表是同一个技能内部的资料。先按任务查其中两三份，缺什么再补。参考图对齐是共享流程，单列方便检索。

改编自 [arjun988/blender-skills v2.2.0](https://github.com/arjun988/blender-skills/tree/7867ac6d76b274f6b7fce65d53d996e4aed3ef2c) 的 95 个专项和 176 份参考资料，保留 [MIT 许可](LICENSE)。导入时合并两套镜像中的一份，移除重复入口元数据，按内部文件名修复链接。参见[版本清单](manifest.json)。

各专项提供制作建议，不授予软件、终端、外部服务或文件权限。涉及 MCP、外部素材、现有工程和交付范围时，以[连接与执行](../blender-bridge.md)及当前任务为准。文中 activate 或 delegate 指查阅本地专项，不需要安装更多技能或启动其他智能体。

## 制作与建模

| 专项 | 典型输入 |
| --- | --- |
| [制作总览](blender-director/guide.md) | 统筹、规划、pipeline |
| [基础建模](blender-modeler/guide.md) | 基础建模、网格、白模、建模、造型、模型、blockout |
| [机械与硬表面](hard-surface/guide.md) | 机械、工业、硬表面、法兰、联轴器、轴承、齿轮 |
| [道具与产品](prop-artist/guide.md) | 产品、家具、道具、杯、椅子、手机、键盘 |
| [载具与机甲](vehicle-artist/guide.md) | 车辆、汽车、跑车、赛车、船、飞艇、飞机 |
| [环境搭建](environment-artist/guide.md) | 景观、地形、山地、自然场景、街区、城市、环境场景 |
| [植物与植被](vegetation-artist/guide.md) | 树木、绿化、植被、森林、花丛、草地、植物 |
| [人物与服饰](character-artist/guide.md) | 人物、人体、人物角色、角色、人物建模、人脸、服饰 |
| [生物与动物](creature-artist/guide.md) | 怪兽、怪物、生物、动物、宠物、小猫、小狗 |
| [角色原型](character-archetypes/guide.md) | 角色原型、职业设定、角色设定、archetype |
| [数字雕刻](sculpting/guide.md) | 雕刻、雕塑、刻痕、褶皱、sculpt |
| [Meshy 外部生成](meshy-3d/guide.md) | meshy |
| [参考图对齐](references/reference-image-match.md) | 参考图、按图、照片、图片、图生、三视图还原、实物图 |

## 场景、材质与镜头

| 专项 | 典型输入 |
| --- | --- |
| [建筑可视化](archviz/guide.md) | 建筑、室内、住宅、客厅、写字楼、立面、展厅 |
| [几何节点](geometry-nodes/guide.md) | 几何节点、节点散布、点分布、geometry-nodes、geonodes、散布 |
| [程序化建模](procedural-modeling/guide.md) | 参数化、阵列、程序化、管线、管道、线缆、电缆 |
| [场景装配与分层](scene-assembly/guide.md) | 装配、爆炸、分解、组装、大场景、拼装、assembly |
| [场景陈设](set-dressing/guide.md) | 布景、道具摆放、陈设、置景、clutter |
| [材质与着色](materials/guide.md) | 金属、拉丝、塑料、玻璃、材质、质感、涂层 |
| [UV 与展开](uv-workflow/guide.md) | 展uv、展开贴图、拆uv、uv、udim |
| [纹理与烘焙](texture-workflow/guide.md) | 贴图、纹理、烘焙、法线图、贴花、texture、baking |
| [外观调试](lookdev/guide.md) | 外观、样片、色样、外观开发、lookdev |
| [布光](lighting/guide.md) | 布光、光照、灯光、灯带、补光、轮廓光、影棚 |
| [摄影机与运镜](camera-cinematography/guide.md) | 镜头、相机、摄影机、环绕、运镜、俯冲、特写 |
| [渲染输出](rendering/guide.md) | 渲染、效果图、出图、成片、棚拍、透明背景、render |
| [后期合成](compositing/guide.md) | 合成、后期、通道、调色、compositing、compositor |
| [视效与粒子](vfx-fx/guide.md) | 粒子、火焰、烟雾、特效、爆炸烟尘、vfx、particles |

## 动画与模拟

| 专项 | 典型输入 |
| --- | --- |
| [骨架与约束](rigging/guide.md) | 骨架、骨骼、绑定、权重、蒙皮、约束、rigging |
| [动画与动作](animation/guide.md) | 动画、运动、运转、转动、旋转、关键帧、传动 |
| [物理模拟](physics-sim/guide.md) | 刚体、柔体、物理、仿真、模拟、流体、碰撞 |
| [布料解算](cloth-sim/guide.md) | 布料、织物、衣物、旗帜、布幔、披风、布裙 |
| [毛发](hair-groom/guide.md) | 毛发、头发、绒毛、梳理、hair、groom |

## 优化、导出与复核

| 专项 | 典型输入 |
| --- | --- |
| [重拓扑](retopology/guide.md) | 重拓扑、拓扑、减面、retopology、retopo |
| [资产优化](asset-optimization/guide.md) | 优化、性能、面数、压缩、轻量化、低面数、手机端 |
| [多层细节](lod-pipeline/guide.md) | 多层细节、多级细节、lod |
| [碰撞代理](collision-proxy/guide.md) | 碰撞体、碰撞代理、碰撞盒、collider、ucx |
| [通用导出](export-pipeline/guide.md) | 导出、输出模型、跨引擎、export、gltf、glb、fbx |
| [Unity 交付](unity-export/guide.md) | unity |
| [虚幻引擎交付](unreal-export/guide.md) | 虚幻引擎、虚幻、unreal、ue5、ue4 |
| [Godot 交付](godot-export/guide.md) | godot |
| [交付复核](qa-review/guide.md) | 质检、回读、验收、复核、排错、qa |

## 美术风格

| 专项 | 典型输入 |
| --- | --- |
| [写实](realistic-style/guide.md) | 写实、真实感、逼真、拟真、照片级、photoreal、realistic |
| [低多边形](lowpoly-style/guide.md) | 低多边形、低模、低面、low-poly、lowpoly |
| [风格化](stylized-style/guide.md) | 风格化、stylized |
| [卡通](cartoon-style/guide.md) | 卡通、cartoon |
| [日系动画](anime-style/guide.md) | 日漫、二次元、赛璐璐、anime |
| [漫画线稿](manga-style/guide.md) | 漫画、黑白漫画、manga |
| [美漫](comic-book-style/guide.md) | 美漫、网点、comic |
| [Q 版](chibi-style/guide.md) | q版、萌系、chibi |
| [绘画感](painterly-style/guide.md) | 绘画感、油画、水彩、painterly |
| [手绘纹理](hand-painted-style/guide.md) | 手绘、手绘风、hand-painted |
| [等轴测](isometric-style/guide.md) | 等轴测、等距视角、等角视图、isometric |
| [像素艺术](pixel-art-style/guide.md) | 像素风、像素画、pixel-art |
| [体素](voxel-style/guide.md) | 体素、方块风、voxel |
| [矢量](vector-style/guide.md) | 矢量、插画、vector |
| [极简](minimalist-style/guide.md) | 极简、minimalism |
| [八位机](retro-8bit-style/guide.md) | 八位机、8bit、8-bit |
| [十六位机](retro-16bit-style/guide.md) | 十六位机、16bit、16-bit |
| [复古主机低清风](psx-horror-style/guide.md) | 低清恐怖、psx、ps1 |
| [高清二维与三维融合](hd-2d-style/guide.md) | 高清像素、hd-2d |
| [千禧年透明拟物风](frutiger-aero-style/guide.md) | 透明拟物、水晶拟物、frutiger-aero |
| [定格与手作](stop-motion-craft-style/guide.md) | 定格、黏土、手作、stop-motion、clay |
| [梦核与怪核](dream-weirdcore-style/guide.md) | 梦核、怪核、dreamcore、weirdcore |
| [主机时代美术](visual-console-eras/guide.md) | 主机时代、复古主机、console-era |

## 世界观与氛围

| 专项 | 典型输入 |
| --- | --- |
| [奇幻世界](fantasy-worlds/guide.md) | 幻想、中世纪、奇幻、魔法、fantasy |
| [历史场景](historical-worlds/guide.md) | 历史、古代、古建、historical |
| [科幻世界](sci-fi-punk-worlds/guide.md) | 科幻、赛博朋克、蒸汽朋克、sci-fi、cyberpunk |
| [生态地貌](biome-worlds/guide.md) | 沙漠、雨林、冰川、群落、生物群系、biome |
| [末日世界](apocalypse-worlds/guide.md) | 废土、末日、apocalypse |
| [温馨氛围](cozy-wholesome-mood/guide.md) | 治愈、温馨、cozy |
| [粗粝暗调](dark-gritty-mood/guide.md) | 粗粝、暗黑、gritty |
| [超现实](dream-surreal-mood/guide.md) | 超现实、梦境、surreal |
| [黑色电影](noir-style/guide.md) | 黑色电影、黑色侦探、noir |
| [粗野主义](brutalist-mood/guide.md) | 粗野主义、brutalist |
| [霓虹复古未来](neon-retrofuturism/guide.md) | 霓虹、复古未来、neon |

## 惊悚题材

| 专项 | 典型输入 |
| --- | --- |
| [惊悚氛围](horror-style/guide.md) | 恐怖、惊悚、horror |
| [异变造型](body-horror-style/guide.md) | 异变、body-horror |
| [宇宙惊悚](cosmic-eldritch-horror/guide.md) | 宇宙恐怖、cosmic-horror |
| [民俗惊悚](folk-horror-style/guide.md) | 民俗恐怖、folk-horror |
| [阈限空间](liminal-space-style/guide.md) | 阈限空间、后室、liminal |
| [独立惊悚美术](indie-horror-aesthetics/guide.md) | 独立恐怖、indie-horror |
| [模拟影像](analog-found-footage-horror/guide.md) | 模拟恐怖、伪纪录、analog-horror |
| [玩偶造型](mascot-puppet-horror/guide.md) | 玩偶恐怖、吉祥物恐怖、puppet-horror |

## 玩法与关卡美术

| 专项 | 典型输入 |
| --- | --- |
| [动作冒险](genre-action-combat/guide.md) | 动作游戏、格斗游戏 |
| [卡牌与派对](genre-card-party-idle/guide.md) | 卡牌、派对游戏、放置游戏 |
| [探索与随机地牢](genre-metroidvania-roguelike/guide.md) | 随机地牢、roguelike、metroidvania |
| [叙事与视觉小说](genre-narrative-vn/guide.md) | 视觉小说、叙事游戏 |
| [开放世界](genre-open-world-sandbox/guide.md) | 开放世界、沙盒游戏 |
| [解谜与平台](genre-puzzle-platformer/guide.md) | 解谜、平台跳跃 |
| [竞速运动](genre-racing-sports/guide.md) | 竞速游戏、体育游戏 |
| [角色扮演](genre-rpg/guide.md) | 角色扮演、rpg |
| [射击类场景](genre-shooter/guide.md) | 射击游戏 |
| [高难动作场景](genre-soulslike/guide.md) | 魂系、soulslike |
| [潜行](genre-stealth/guide.md) | 潜行游戏、stealth |
| [策略与模拟经营](genre-strategy-sim/guide.md) | 模拟经营、策略游戏 |
| [生存建造](genre-survival/guide.md) | 生存游戏 |

## 共享资料

- [asset-pipeline](references/asset-pipeline.md)
- [mcp-integration](references/mcp-integration.md)
- [mcp-tools](references/mcp-tools.md)
- [naming-conventions](references/naming-conventions.md)
- [polycount-budgets](references/polycount-budgets.md)
- [reference-analysis-template](references/reference-analysis-template.md)
- [reference-image-match](references/reference-image-match.md)
- [validation-checklist](references/validation-checklist.md)
- [visual-match-checklist](references/visual-match-checklist.md)
