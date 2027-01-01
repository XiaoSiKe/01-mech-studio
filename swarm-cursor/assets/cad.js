// A drawn CAD workbench. No software UI is captured, automated or injected.
const nav = '#3d5367',
  grey = '#919ea9',
  hair = '#bbc6d0',
  inkBlue = '#2264a5';
function pict(type, x, y, s = 1) {
  c.save();
  c.translate(x, y);
  c.scale(s, s);
  const a = '#546672',
    b = '#87b5d6',
    gold = '#f8cc55',
    white = '#e3edf4';
  const l = (p, f = null, col = a, w = 1.35) => line(p, col, w, f, !!f);
  function box(x, y, top, left, right) {
    l(
      [
        [x - 10, y - 6],
        [x, y - 11],
        [x + 11, y - 6],
        [x, y],
      ],
      top,
    );
    l(
      [
        [x - 10, y - 6],
        [x, y],
        [x, y + 11],
        [x - 10, y + 5],
      ],
      left,
    );
    l(
      [
        [x, y],
        [x + 11, y - 6],
        [x + 11, y + 5],
        [x, y + 11],
      ],
      right,
    );
  }
  switch (type % 16) {
    case 0:
      box(0, 0, white, b, '#5e88ab');
      break;
    case 1:
      rect(-10, -8, 18, 19, '#f9fcff', a, 1.4);
      l(
        [
          [-7, 6],
          [0, -2],
          [5, 2],
        ],
        null,
        inkBlue,
      );
      l(
        [
          [-2, 1],
          [9, -11],
          [12, -8],
          [0, 3],
        ],
        gold,
      );
      break;
    case 2:
      circle(-3, -3, 7, null, a, 2);
      l(
        [
          [3, 3],
          [11, 11],
        ],
        null,
        a,
        4,
      );
      l(
        [
          [-7, -3],
          [1, -3],
        ],
        null,
        inkBlue,
      );
      l(
        [
          [-3, -7],
          [-3, 1],
        ],
        null,
        inkBlue,
      );
      break;
    case 3:
      l(
        [
          [-10, -6],
          [10, -10],
          [10, 4],
          [-10, 10],
        ],
        b,
      );
      l(
        [
          [-10, -6],
          [0, 0],
          [10, -10],
        ],
        null,
        inkBlue,
      );
      break;
    case 4:
      box(0, -1, gold, white, b);
      circle(0, -7, 3.6, '#415667');
      break;
    case 5:
      circle(0, 0, 10, b, a);
      circle(0, 0, 5, '#ecf0f3', a);
      for (let j = 0; j < 4; j++) circle(cos((j * PI) / 2) * 7.4, sin((j * PI) / 2) * 7.4, 1.6, a);
      break;
    case 6:
      for (let j = 0; j < 2; j++)
        for (let i = 0; i < 2; i++) rect(i * 13 - 11, j * 13 - 11, 8, 8, i === j ? gold : b, a, 1.5);
      break;
    case 7:
      l(
        [
          [-11, 10],
          [-11, -5],
          [-4, -11],
          [11, -11],
          [11, 4],
          [5, 10],
        ],
        white,
      );
      l(
        [
          [-11, -5],
          [5, -5],
          [5, 10],
        ],
        null,
        a,
      );
      l([
        [5, -5],
        [11, -11],
      ]);
      l(
        [
          [5, -5],
          [11, -11],
          [11, -5],
          [5, 1],
        ],
        gold,
      );
      break;
    case 8:
      circle(-3, -2, 7, white, a, 1.6);
      circle(4, 4, 7, null, a, 1.8);
      l(
        [
          [-8, 3],
          [-1, 10],
        ],
        null,
        inkBlue,
        2,
      );
      break;
    case 9:
      l(
        [
          [-10, 9],
          [0, -10],
          [10, 9],
        ],
        b,
      );
      l(
        [
          [-10, 9],
          [10, 9],
        ],
        null,
        inkBlue,
        2,
      );
      l(
        [
          [0, 11],
          [0, -12],
        ],
        null,
        a,
      );
      break;
    case 10:
      l(
        [
          [-10, -5],
          [4, -9],
          [11, -5],
          [11, 7],
          [-4, 10],
          [-10, 5],
        ],
        gold,
      );
      l([
        [-10, -5],
        [-4, 0],
        [11, -5],
      ]);
      l([
        [-4, 0],
        [-4, 10],
      ]);
      break;
    case 11:
      for (let i of [-6, 0, 6])
        l(
          [
            [-11, i + 2],
            [1, i - 4],
            [11, i],
            [-1, i + 6],
          ],
          i === 0 ? gold : b,
        );
      break;
    case 12:
      rect(-9, -9, 18, 18, white, a, 1.4);
      circle(0, 0, 7, gold, a);
      circle(0, 0, 3, a);
      break;
    case 13:
      circle(-3, -1, 8, '#66a1ce', a);
      circle(4, 3, 7, '#df6d4a', a);
      circle(2, -5, 6, '#97c460', a);
      break;
    case 14:
      rect(-9, -10, 18, 19, white, a, 1.5);
      rect(-6, 1, 12, 8, b, a);
      rect(-5, -9, 9, 5, a);
      break;
    default:
      l(
        [
          [-9, 0],
          [-4, 6],
          [9, -8],
        ],
        null,
        '#59a954',
        4,
      );
  }
  c.restore();
}
function triad(x, y, yaw = 0.67, elev = 0.3) {
  const pts = [
    [cos(yaw), sin(yaw) * sin(elev)],
    [0, -cos(elev)],
    [-sin(yaw), cos(yaw) * sin(elev)],
  ];
  for (let j = 0; j < 3; j++) {
    const [a, b] = pts[j],
      color = ['#ce3131', '#48aa50', '#356eb0'][j];
    line(
      [
        [x, y],
        [x + a * 34, y + b * 34],
      ],
      color,
      2,
    );
    label('XYZ'[j], x + a * 43, y + b * 43, 10, color, 'center', 600);
  }
  circle(x, y, 3.5, '#f8d257', '#586374');
}
const parts = [
  '输入轴',
  '中间轴',
  '输出轴',
  '斜齿轮  z72',
  '小齿轮  z24',
  '斜齿轮  z84',
  '平键  A型',
  '深沟球轴承  6205',
  '深沟球轴承  6206',
  '深沟球轴承  6208',
  '轴肩挡圈',
  '同心配合',
  '齿轮配合',
  '下箱体',
  '定位销',
  '油面指示器',
  '放油螺塞',
  '上箱盖',
  '调整垫片',
  '轴承透盖',
  '轴承闷盖',
  '检查孔盖',
  '通气塞',
  '内六角螺钉',
  '配合',
];
const tabs = ['装配体', '草图', '标注', '评估', 'DimXpert', 'SOLIDWORKS 插件', '钣金', '直接编辑', '视图'];
const toolsA = [
  ['插入', '零部件', 10],
  ['配合', '', 8],
  ['线性零部件', '阵列', 6],
  ['智能', '扣件', 4],
  ['装配体', '特征', 7],
  ['参考', '几何体', 3],
  ['新建', '运动算例', 9],
  ['移动', '零部件', 0],
  ['显示', '隐藏', 11],
  ['外观', '', 13],
  ['爆炸', '视图', 5],
  ['干涉', '检查', 8],
  ['切换', '透明度', 11],
  ['Instant3D', '', 10],
];
const toolsS = [
  ['草图绘制', '', 1],
  ['智能尺寸', '', 2],
  ['剪裁实体', '', 9],
  ['转换实体', '引用', 3],
  ['等距实体', '', 11],
  ['草图', '圆角', 7],
  ['线性草图', '阵列', 6],
  ['移动实体', '', 0],
  ['显示', '几何关系', 15],
  ['拉伸', '凸台/基体', 10],
  ['旋转', '凸台/基体', 5],
  ['拉伸', '切除', 4],
  ['圆周', '阵列', 6],
  ['Instant3D', '', 10],
];
const commands = [
  [0.74, 0],
  [1.46, 1],
  [1.88, 10],
  [2.32, 11],
  [2.65, 12],
  [3.1, 0],
  [4.31, 1],
  [5.25, 7],
  [6.24, 0],
  [7.3, 7],
  [9.27, 0],
  [10.38, 2],
  [11.1, 1],
];
function toolAt(t) {
  return commands.filter((a) => t >= a[0]).at(-1)?.[1] ?? 1;
}
function toolbar(t, names) {
  const sketch = !names && t > 0.65 && t < 3.06,
    title = names ? G.name.slice(0, 23) : '二级斜齿圆柱齿轮减速器';
  rect(0, 0, W, 153, '#f1f3f5');
  rect(0, 0, W, 30, '#fafafa');
  c.save();
  c.transform(1, 0, -0.17, 1, 0, 0);
  label('SOLIDWORKS', 73, 16, 17, '#c43835', 'left', 750);
  c.restore();
  label('文件(F)    编辑(E)    视图(V)    插入(I)    工具(T)    窗口(W)    帮助(H)', 207, 16, 13.3);
  [0, 1, 14, 2, 8, 11, 6, 12, 13, 3, 5].forEach((k, i) => pict(k, 656 + i * 26, 15, 0.6));
  label(
    (names ? title + '.' + G.fmt.toUpperCase() : sketch ? '04_斜齿轮.SLDPRT' : title + '.SLDASM') + ' *',
    1092,
    16,
    13.4,
    '#304254',
    'center',
  );
  rect(1464, 4, 242, 22, 'white', hair);
  label('搜索命令', 1494, 16, 12.5, '#738293');
  pict(2, 1688, 15, 0.54);
  label('ⓘ      ⚙        ─       □       ×', 1731, 15, 16, nav);
  const a = toolAt(t);
  (sketch ? toolsS : toolsA).forEach(([u, v, k], i) => {
    const x = 101 + i * 86;
    if (i === a || i === 13) rect(x - 39, 33, 78, 87, i === a ? '#c7e6fb' : '#deebf4', '#94c2dc', 1, 2);
    if ([1, 3, 5, 8, 10, 13].includes(i))
      line(
        [
          [x - 43, 38],
          [x - 43, 115],
        ],
        hair,
      );
    pict(k, x, 57, 1.18);
    label(u, x, 85, 13, '#202e39', 'center');
    label(v, x, 101, 12.5, '#202e39', 'center');
    label('▾', x, 114, 10, nav, 'center');
  });
  for (let i = 0; i < 3; i++) {
    pict([6, 11, 7][i], 1322, 47 + i * 28, 0.68);
    label(['显示临时轴', '查看配合关系', '更新标准视图'][i], 1341, 48 + i * 28, 12.8);
  }
  rect(0, 124, W, 29, '#e1e5e9', hair);
  let x = 0;
  tabs.forEach((s, i) => {
    let w = 39 + s.length * 13;
    rect(x, 124, w, 29, i === Number(sketch) ? '#fcfcfc' : '#e6e8eb', '#bcc6ce');
    label(s, x + w / 2, 139, 13.4, nav, 'center');
    x += w;
  });
  rect(0, 153, 286, H - 206, '#fcfdfd', hair);
  rect(0, 153, 286, 30, '#edf0f2');
  [10, 1, 6, 11, 13, 5].forEach((k, i) => pict(k, 18 + i * 35, 168, 0.72));
  label('«', 266, 167, 18, grey);
  rect(4, 186, 276, 26, '#fff', '#cfdae2');
  label('▽', 18, 201, 13, grey);
  label('过滤器', 37, 201, 12, '#a2aab1');
  const head = ['历史记录', '传感器', '注解', '前视基准面', '上视基准面', '右视基准面', '原点'];
  const sk = [
    '草图1',
    '旋转凸台-薄壁1',
    '切除-拉伸1',
    '圆周阵列1',
    '螺旋线/涡状线1',
    '扫描-切除1',
    '圆周阵列2',
  ];
  const cnt = names
    ? names.length
    : t < 0.7
      ? 0
      : sketch
        ? Math.floor(E(t, 1, 2.89) * 6) + 1
        : Math.round(
            track(t, [
              [3, 1],
              [3.39, 3],
              [4, 7],
              [4.92, 11],
              [5.7, 13],
              [6.82, 17],
              [9, 17],
              [9.78, 19],
              [10.7, 24],
              [11, 25],
            ])[0],
          );
  const list = [
    sketch ? '04_斜齿轮 (默认)' : title + ' (默认)',
    ...head,
    ...(names || (sketch ? sk : parts)).slice(0, cnt),
  ];
  c.save();
  clip([1, 216, 283, 795]);
  line(
    [
      [23, 233],
      [23, 226 + 23 * (list.length - 1)],
    ],
    '#b7c8d4',
  );
  list.slice(0, 34).forEach((s, i) => {
    const y = 228 + 23 * i,
      shift = i ? 23 : 0;
    if (i === list.length - 1 && cnt > 0) rect(46, y - 10, 202, 21, '#cdebf9', '#66afdf');
    if (i)
      line(
        [
          [23, y],
          [38, y],
        ],
        '#b7c8d4',
      );
    label(i ? '▸' : '▾', shift + 4, y, 10, nav);
    pict(i === 0 ? 10 : i <= 3 ? 1 : i < 7 ? 3 : i === 7 ? 9 : i % 4 ? 10 : 0, shift + 23, y, 0.686);
    const suffix = i > 7 && !sketch && !names ? ' <1>' : '';
    label(String(s).slice(0, 22) + suffix, shift + 39, y, 13.5, '#222f36', 'left', i ? 400 : 600);
  });
  c.restore();
  line(
    [
      [11, 238 + 23 * min(33, list.length - 1)],
      [272, 238 + 23 * min(33, list.length - 1)],
    ],
    grey,
    1.3,
  );
  rect(1887, 153, 33, 872, '#ecf0f3', hair);
  [9, 0, 1, 10, 13, 11, 5, 3].forEach((v, i) => {
    rect(1888, 154 + i * 38, 31, 37, '#f1f4f6', hair);
    pict(v, 1903, 172 + i * 38, 0.84);
  });
  rect(0, 1025, W, 28, '#e5e8eb', hair);
  label('◀    ▶      模型       3D 视图       运动算例 1', 24, 1040, 13, nav);
  rect(0, 1053, W, 27, '#f7f8fa');
  label('建模动效模拟', 15, 1067, 13, nav);
  label(sketch ? '正在编辑草图' : '正在编辑装配体', 1317, 1067, 13, nav);
  label('MMGS       ▾', 1796, 1067, 13, nav);
  if (!sketch) {
    [2, 2, 0, 11, 3, 5, 13, 4, 0, 10, 6, 7].forEach((k, i) => pict(k, 949 + i * 26, 174, 0.72));
    label('−    ◻    ×', 1812, 172, 14, nav);
  } else
    panes.forEach(([x, y, w], i) => {
      rect(x, y - 27, w, 27, '#f4f7fa', '#a4b3bf');
      pict(10, x + 14, y - 13, 0.53);
      label(['01_输入轴', '07_下箱体', '04_斜齿轮'][i] + '.SLDPRT *', x + 32, y - 13, 12.8);
      label('−     ◻     ×', x + w - 74, y - 14, 12);
      line(
        [
          [x, y],
          [x, 1025],
        ],
        grey,
        1.5,
      );
    });
}
