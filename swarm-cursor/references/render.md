# 群光标与成片

从技能根目录调用。把示例中的新输出路径换成项目目标。系统有“视频渲染”时优先用它，其他环境改用相应的 Python。导出通过独立无头 Chrome 的 WebGL 2 渲染和本机 FFmpeg 编码。渲染进程仅接收本次帧和授权署名资源，不操作用户浏览器或系统鼠标。CAD 视口为程序绘制。录屏模式直接保留输入画面。

## 四个入口

```sh
python3 -B scripts/swarm_cursor.py demo --fx --out "减速器.mp4" --html "逐帧演示.html"
python3 -B scripts/swarm_cursor.py project --source "项目/02 设计资料/assembly.json" --seconds 36 --fx --out "推演.mp4"
python3 -B scripts/swarm_cursor.py model --source "机器.step" --frames "检查帧" --at 1.7 3.7 9.5 12.5 17
python3 -B scripts/swarm_cursor.py model --source "机器.step" --yaw 30 --up z --count 36 --out "机器.mp4"
python3 -B scripts/swarm_cursor.py overlay --source "录屏.mp4" --save-cues "追踪草稿.json" --frames "录屏核对" --at 0.5 1.5
python3 -B scripts/swarm_cursor.py overlay --source "录屏.mp4" --cues "审定轨迹.json" --out "录屏动效.mp4"
```

- `demo` 用真实三维网格表现斜齿副、轴承、分体箱体、端盖及棚拍。传动齿数 18/72 与 24/84。面板尺寸用于视觉示意，不生成制造图。默认 20 秒正文，改变时长时按比例重排。
- `project` 保留参数模型的结构和指定运动，分屏投影、装配、传动、假设对照与扫光取自同一参数源。采用 [sequence 配置](direction.md)。网页按空格暂停、左右键逐帧，点击下方章节定位。带基准板对照时，复算镜头提供实时滑杆。HTML 用于无声讲解，音效与旁白进入 MP4。
- `model` 使用真实外形。STEP 由 CadQuery 拆实体，颜色用于展示；STL 通常为一个网格；GLB 使用自包含、无压缩、已烘焙的静态网格。默认 STEP/STL 为 Z 朝上，GLB 为 Y 朝上。检查正面、比例、薄件和原点。自动分开回位是展示位移，单体模型只展示轮廓与实体。没有驱动和尺寸依据时，不推断真实传力关系。要演示运动，按原件映射补驱动与变换。
- `overlay` 读取本地恒帧率录屏。保持源长宽比，默认输出宽 1920。先用自动变化区与边缘采样生成候选路径，核看后编辑。镜头切换和大量 UI 变化时手工路径更准。此功能不判断鼠标是否真的点击，也不会自动操作 SolidWorks。优先以用户指定的原声为准，自动解码保留源音轨。源中已有片尾或角标时避免重复署名。可变帧率和旋转标志素材先核对显示方向和时间，必要时转为无损中间件。

## 轨迹约定

```json
[
  {"start":0,"end":2,"origin":[0.54,0.51],"burst":true,"count":24,
   "paths":[[[0.25,0.33],[0.48,0.33],[0.48,0.51]],[[0.68,0.24],[0.81,0.39],[0.72,0.59],[0.60,0.39],[0.68,0.24]]]},
  {"start":2.2,"end":4.2,"origin":[0.54,0.52],"gather":true,"loop":1,
   "paths":[[[0.32,0.36],[0.65,0.29],[0.84,0.56],[0.58,0.74],[0.32,0.36]]]}
]
```

时间段不重叠，秒数左闭右开，中间空白不显示光标。坐标为整幅画面归一化值，左上原点。每条折线至少两点，多个光标均分各段。burst 从一个指针旋开，gather 收束回 origin，loop 适合闭合折线。count 不超过命令的总数。首尾、接触点和遮挡时换到精确的轨迹，特写留白。

## 选项与环境

默认 `--width 1920 --fps 60 --count 48 --size 1 --trail 1 --seed 17`。实物小、孔位多时优先减数量，再减尺寸。常用 24–52 支，方向稳定，速度越快拖尾越长。可用 `--paint '#006276'` 改减速器漆面。取帧和 MP4 可同次生成；图片名以实际秒数标记。更换输出名保存旧版。

HTML 演示只需现代浏览器和 Python 3.9+ 标准库。使用 `--chrome 路径` 或 CHROME_PATH 指定浏览器。STEP 另需可导入 CadQuery 2.x 的解释器，传 `--cad-python` 或设置 CAD_PYTHON。录屏需要 OpenCV 与 NumPy。音效或旁白需 NumPy、SciPy。第三方包使用项目独立环境，保留公共环境只读。本机示例用 Three.js r174、Chrome、FFmpeg 7。引擎已内置，可用 npm 的 three@0.174.0 和 esbuild 对 assets/engine.mjs 执行 `esbuild assets/engine.mjs --bundle --minify --format=iife --global-name=T --outfile=assets/three-r174.min.js` 重建，保留同目录的 MIT 许可。

未设置署名时可直接导出。使用 `--brand-dir`、环境变量 `MECH_STUDIO_BRAND` 或技能根目录 `brand.local` 中的一行本地目录路径配置署名，优先级从前到后。目录存放 `logo.png` 和 `outro.png`，也兼容同前缀的独立 Logo 和片尾文件。片尾默认 2 秒。指定资源缺失时提示修复。技术测试可用 `--no-brand`。带署名的 HTML 通过相对路径引用资源，移动后复核。请勿将本地配置或个人资源加入分发包。

`--fx` 生成机械点击、风声、传动和落座声。配音按用户项目约定逐句合成，检查 WAV 后再定剪辑表。用 `--narration 剪辑表.json` 混入旁白和可切换中文字幕，单声道或立体声 PCM 16 位 WAV 均可。清单字段见[时间轴](../modules/film/references/production.md)，voice 相对清单目录。音效版不擅加参考片音乐。导出后完整解码，检查首帧、分屏、装配、峰值、扫光、最终署名与音画时长。

## 演示控制

演示与推演 HTML 的网址末尾可加 `?scene=1` 打开三维展台，拖动旋转，双击复位。加 `?at=7.9` 则停在第 7.9 秒，也可用 `?cue=3` 选择第 3 个章节。播放时空格切换、左右键逐帧移动、Home 与 End 跳至首尾。聚焦滑杆时方向键交给滑杆。相切按钮只在零间隙落在给定对照范围内时显示。
