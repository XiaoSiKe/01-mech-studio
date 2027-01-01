# SolidWorks 原生建模与复核

适用于由本工具生成的 BAS 源码。STEP 适合查看结构和接收几何。需要可编辑特征时，在装有授权版 SOLIDWORKS、已启用 VBA 的 Windows 环境中运行源文件。两条路线可相互核对。

## 先核对几何

用「文件 → 打开」选择 STEP。按装配结构导入，检查导入诊断、实体数和一个已知尺寸。若软件合并成多实体零件，核对 STEP 导入选项和 3D Interconnect 设置后在副本上再试。实体数与顶层组件数可能不同。

## 用 BAS 建立原生拉伸和装配

1. 保存手头文件。准备空白会话、标准前视面为 XY 的默认零件和装配模板，并准备本地工作目录。先审阅 BAS。它仅新建文件，生成时会同时打开多份零件，适合先用小样确认模板。
2. 在「工具 → 宏 → 新建」中创建一个空的 SWP。进入 VBA 编辑器，选择「文件 → 导入文件」，导入本工程的 BAS。请勿改名伪装为 SWP。若默认模块也有 main，把光标放在本模块的 `BuildMechanism.main` 内运行。必要时在工程引用中确认 SOLIDWORKS 类型库和常量库。不要关闭宏安全保护。
3. 先执行「调试 → 编译」。运行后输入已存在的本地父目录，例如 `C:\Work`。程序创建带时间戳的新文件夹，遇到同名或错误会停下。保留部分输出和报错，修正后另建一版。函数名称和菜单以安装版为准。
4. 按图号创建带中面拉伸的 SLDPRT。草图以坐标绘制，尚未标全约束。装配按局部轴和位置矩阵插入并固定，生成 SLDASM。对照实例表核对计数及一件非对称件的方向。宏末尾尝试静态干涉检查，记录实际返回值。没有运行记录时原生结果一律标为待验证。
5. 另存运动装配，固定机架，解除运动件固定。以实际工作面建同心和轴向定位，滑块保留行程方向，转轴保留转角。再配速比与方向。按驱动的起点、极限、避让点和闭环复位检查，记录漏约束和过约束。固定展示装配不具备这些运动配合。
6. 执行强制重建，在新的会话中重开，排查压缩、缺失引用与零件错版。交付时用 Pack and Go 收集相关文件，在另一路径再开。核对软件版本，区分宏源码、导入体、固定装配和可运动原生装配。

## 继续出图

按学校图框和投影法制作总装图、剖视、件号与明细表。零件图标注基准、功能尺寸、配合、公差、表面和材料。未给出的制造要求保留待定状态。DXF 只含局部原始截面、厚度与数量，不能代替完整工程图。复杂铸件、齿形、自由曲面、轴承内部和焊接工艺另建特征。

## 宏接口依据

- [拉伸特征](https://help.solidworks.com/2025/English/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.IFeatureManager~FeatureExtrusion3.html)
- [装配插入和预加载](https://help.solidworks.com/2025/English/api/sldworksapi/SOLIDWORKS.Interop.sldworks~SOLIDWORKS.Interop.sldworks.IAssemblyDoc~AddComponent5.html)
- [变换矩阵的轴、平移和比例](https://help.solidworks.com/2026/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.IMathUtility~CreateTransform.html)
- [干涉检查示例](https://help.solidworks.com/2020/english/api/sldworksapi/Run_Interference_Detection_Example_VB.htm?format=P&value=)
