# 参数、接口和运行

所有命令从 Skill 根目录执行。参数路径可换成绝对路径。示例用 Python 3.12、CadQuery 2.6.1、ezdxf 和 Blender 5.2 验证。只看离线 HTML 需要支持 WebGL 2 的现代浏览器，所有脚本、字体回退和数据在本地，浏览器不请求 CDN。Windows 可以用 `py -3` 替代 `python`。检查已有环境，缺依赖时使用项目独立环境，避免覆盖既有环境。

## 完整示例及变体

```sh
python scripts/tiller.py RT-A.json
python scripts/preview.py RT-A.json 预览.html
python scripts/build.py RT-A --input RT-A.json --cad --blender "/Applications/Blender.app/Contents/MacOS/Blender" --stills
python scripts/tiller.py RT-B.json --stations 6 --rpm 480
python scripts/build.py RT-B --input RT-B.json
```

Windows 将 Blender 参数换成实际安装的 blender.exe 路径，路径有空格需引号。可省略 `--stills` 或 `--blender`。CAD 可选依赖只在生成实体、轮廓和静态检查时需要，例如在独立 Python 环境中执行 `python -m pip install "cadquery==2.6.1" "ezdxf>=1.3,<2"`。模板中 `--lift` 移动整个罩板组，仅用于对照几何。变更后固定件与安装接口也要独立复核。传动轴和轮组参数未随刀数重算。修改项目代号或版次后重建全套。

## 不同题目如何建模

先把下例写入自己的项目，命令行传入技能的 scripts 路径和输出 JSON 文件名。各零件局部 XY 截面以中面为原点，沿局部 Z 对称拉伸。位置与轴向采用世界坐标。以下是验证往复运动的双杆滑台示意，尺寸均为假设。

```python
import sys

sys.path.insert(0, sys.argv[1])
from mechanism import Assembly, rect

a = Assembly("SL01", "双杆滑台", "行程与导向", slow=0.5)
a.group("base", "支架", "两端板固定两根导杆。")
a.group("guide", "导杆", "两轴沿 X 方向安装。", (0, 0, 50))
a.group("carriage", "滑块", "两个圆孔沿导杆移动。", (0, 0, 95))
a.slide("travel", "x", 140, 30)
for x in [-118, 118]:
    a.part(
        "base",
        "F01",
        "端板",
        "#1a7d58",
        rect(120, 70),
        16,
        (x, 0, 0),
        "x",
        holes=[[-34, 0, 8], [34, 0, 8]],
    )
for y in [-34, 34]:
    a.part("guide", "G01", "导杆", "#b6c1cf", 8, 252, (0, y, 0), "x")
a.part(
    "carriage",
    "M01",
    "滑块",
    "#e6a52c",
    rect(100, 48),
    50,
    (-70, 0, 0),
    "x",
    holes=[[-34, 0, 8.2], [34, 0, 8.2]],
    drive="travel",
)
a.data.update(
    facts=[["行程", "140 mm"], ["频率", "30 次/min"]],
    overview="滑块在两导杆之间往复。驱动简化为给定位移。",
    flow=["guide", "carriage"],
)
a.data["checks"] = [
    dict(
        name="端部余量",
        groups=["base", "carriage"],
        value=110 - 70 - 25,
        limit=0,
        rule=">",
        unit="mm",
        desc="端板内表面坐标减极限位置和半滑块长度。",
    )
]
a.data["calc"] = [["端部余量", "110 − 70 − 25 = 15 mm。"]]
a.data["sources"] = ["教学假设，未给定载荷。"]
a.data["limits"] = ["暂未展开驱动和定位机构。"]
a.save(sys.argv[2])
```

```sh
python 自己的项目.py scripts 滑台.json
python scripts/build.py 滑台A --input 滑台.json --cad
```

- `Assembly(code,title,subtitle,rev='A',slow=.05)`。单位 mm、度、r/min 或每分钟往复次数。右手系 Z 向上。数值支撑工程量，slow 仅是演示时间倍率。
- `group(id,name,desc,spread)`。spread 为世界坐标下的分解位移。小件必须跟随母件，避免重叠。图号、组、驱动标识用字母起头的 ASCII 字母数字、下划线或短横线。全局图号对应唯一截面、厚度、名称和颜色。
- `part(组,图号,名称,'#RRGGBB',外轮廓,厚度,位置,normal,roll,holes,drive,spread,void,axes)`。从 normal 起均可省略。外轮廓为圆半径或依次排列的[x,y]点，不重复首点。holes 为圆孔 [x,y,r] 列表，void 是一个多边形通孔。不得自交、轮廓相切或孔越界。normal 取 x/y/z，roll 为绕法向角度。x 面两轴为 +Y、+Z，y 面为 +X、−Z，z 面为 +X、+Y。复杂朝向用 axes 传三条局部单位轴的世界分量。
- `rotate(id,axis,pivot,rpm)` 使用世界轴和枢轴点，负转速反转。`slide(id,axis,stroke,cpm,phase=0)` 从基点按 (1−cosθ)/2 运动。相位为度。给定运动仅表达运动学。多个独立转轴、滑动可直接分配。齿形共轭、同步带齿相位、闭环连杆和复杂轨迹需自写求解并同时改网页及 Blender，校核闭合误差。
- `data` 内 facts 放两三项简短指标，overview 讲工作原理，flow 为传动顺序中的组 ID。checks 每项由项目脚本实际计算，rule 为 >、>=、< 或 <=。每条校核可指定 view 为 front、side 或 iso。未指定时优先避开直线运动方向。trial 可选，仅在检查量与移动量完全线性且对照明确定义时用，例如示例上下移动罩板。calc、sources、limits 写公式与量纲、来源、限制。只有已有 STEP 时，保留原模型身份映射，可用 CAD 三角网格定制网页与 Blender，不把原模型替换成默认案例。
- `scripts/preview.py` 读取 本模块的网页和根目录 assets/three-r174.min.js，随包保留 MIT 许可。需要改动演示时优先修改 viewer.js、viewer.html 的项目副本。任何参数改变后重建。HTML 只对当前 JSON 生效，不会自动监听外部文件。

## 一致性复查

`python scripts/check.py 项目目录` 会重算标准输出的 HTML 和 BAS 文本，核对实例坐标、图号、BOM 与检查值。若包含标准 CAD、Blender、汇报目录，还检查记录、文件和 PPT 标题正文与备注。它不代替打开模型、运行 SolidWorks 和视觉验收。自定义模板、文件名或手动改过演示时，应对照差异检查，不要为了通过脚本还原用户的改动。

`python scripts/drawing.py 装配.json 整机.step 总装三视图.svg` 使用实体消隐生成 A3 外形审查图。支持从本工具同版 STEP 生成，图面只标初始位外形。遇到尺寸极端、细节过密、带孔剖面或长标题，应按课题另行调整图幅和标注。打印保持 100% 尺寸，输出后量一个已知尺寸核实比例。
