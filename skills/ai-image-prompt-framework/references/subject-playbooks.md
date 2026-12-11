# Subject Playbooks · 12 类主体打法

> 主 skill 判定主体档位后，只读对应小节。每节给：必填槽位 → 骨架 → 翻车防护。
> 通用七层结构见 `prompt-anatomy.md`，本文件只写"这一类额外要什么"。

---

## 1. portrait｜人像写真

**必填**：身份约束 / 脸型五官 / 肤质 / 发型剪裁 / 妆容 / 神态 / 光源方向 / 焦段机位。

**骨架（中文）**
```
【身份】<保持参考图一致 / 原创人物>，脸型<…>，<眼型>，<鼻>，<唇>，<肤质>
【妆造】<发型剪裁名>，<妆容程度>，<服装材质+颜色>
【神态】眼神<方向>，嘴角<状态>，<情绪词>
【光线】<方向> + <软硬> + <色温>，发丝轮廓光
【镜头】<焦段>，<景别>，<机位>，<人物位置>，<留白>
【画幅】3:4 或 9:16
【禁止】手指正常、不要把皮肤磨成塑料、不要插画感、无水印
```

**专属词**：可见毛孔、绒毛、次表面散射、眼神光、奶油肌（慎用）、胶片颗粒、真实瑕疵。

**翻车防护**
- 脸崩 → `strict identity lock, exact facial structure, no identity drift`
- 塑料皮肤 → `visible pores, peach fuzz, no over-smoothing`
- 手指 → `correct hand anatomy, five fingers, natural joints`
- 眼神死 → `clear catchlights, focused gaze`

---

## 2. fashion｜时尚大片 / 穿搭

**必填**：服装材质与剪裁 / 姿态与气场 / 刊物或品牌锚点 / 光比 / 色板。

**关键差异**：人像重"人"，时尚重"服装 + 气场"。姿态描述要具体到重心、肩线、手位。

**骨架**
```
Luxury fashion editorial for <品牌/刊物气质>. Full-body model in <服装：材质+剪裁+颜色>,
<姿态：重心/肩线/手位>, <环境>, <光：硬光/柔光 + 方向>, <色板>, <机位：低角度/平视>.
Style lock: ultra-real editorial photography, no CGI look, no plastic retouching.
Format: 3:4, 8K.
```

**专属词**：`editorial`、`campaign`、`couture`、`lookbook`、`Vogue Italia`、`medium format look`、`fabric drape`、`tailoring`。

**翻车防护**：服装变形 → 逐件列出并 `preserve garment structure`；气场弱 → 加 `low angle, strong stance, chin slightly raised`。

---

## 3. product｜产品 / 电商

**必填**：产品不可变形 / 材质 / 承托面 / 光向 / 背景 / 卖点文字 / 画幅。

**铁律**：一张图只讲一个卖点；产品是唯一 hero。

**骨架**
```
【产品】<品牌> <品类>，<材质>，<颜色>，<关键细节：瓶盖/纹理/logo 位置>
【承托】<台面材质>，<是否有水/雾/碎屑>
【光】<主光方向与性质>，<轮廓光>，<硬/软阴影>
【背景】<纯色/渐变/场景>，<虚化程度>
【构图】产品位于<位置>，占画面<比例>，<留白用途>，<机位角度>
【文字】<有则给原文+位置+字体；无则写 no text>
【画幅】1:1 主图 / 4:5 详情 / 9:16 竖版
【禁止】不改变产品外形、logo 不变形、不乱码、无水印
```

**专属词**：`studio hero shot`、`seamless backdrop`、`contact shadow`、`specular highlight`、`anisotropic`、`brushed metal`、`frosted glass`。

**翻车防护**
- 变形 → `preserve exact silhouette, proportions and label placement`
- 平光 → 必须给单侧主光 + 硬阴影
- 材质假 → 写物理属性（反射率、粗糙度、微划痕）

---

## 4. food｜食物饮品

**必填**：新鲜信号 / 质感 / 光位 / 背景明暗 / 机位。

**新鲜信号四件套**：蒸汽、水珠/凝霜、油光/酱汁高光、酥脆断口。

**骨架**
```
Overhead / 45° <菜名> on <器皿>, <新鲜信号：steam, glossy sauce, condensation, crisp texture>,
<光：侧逆光强调质感 / 窗光>, <背景：深色石面/木质/亚麻>, <景深>, editorial food photography.
```

**翻车防护**：不诱人 → 加 `appetizing steam, glossy highlights, fresh garnish, warm side light`；糊成团 → 减少元素、给主次。

---

## 5. poster｜海报 / KV

**必填**：画布分区 / 主视觉 / 标题原文 + 字体 / 副标 / 辅助信息 / 留白 / 色彩。

**铁律**：先定分区比例，再填内容；标题单独占位。

**骨架**
```
【画布】竖版 9:16，上 <X>% 文字区，下 <Y>% 主视觉区
【主视觉】<主体>，<机位>，<光>，占画面 <比例>
【标题】位置：<顶部居中/左下>；内容："<原文>"；字体：<宋体黑体/衬线无衬线>；字重；颜色；效果
【副标】位置 + 原文 + 字体
【辅助】品牌名/日期/二维码/标注 → 各给位置
【色彩】主色 + 辅色 + 对比
【禁止】错字、乱码、多余文字、文字变形
```

**翻车防护**：字糊 → 减少行数（≤3 行）+ `crisp, high-contrast, perfectly legible`；版面乱 → 给栅格与对齐方式。

---

## 6. text-ui｜画面文字 / 信息图 / UI

**必填**：文字清单（逐条原文）/ 位置 / 字体族 / 层级 / 数量 / 版式分区。

**铁律**：一条一行，格式 `位置 — 内容 — 字体风格`。数量写死。

**信息图五区骨架**
```
顶部：主标题 + 副标题 + 导语
左侧：结构拆解区（引线标注 <N> 条，逐条列出）
右上：材质/工艺区（纹理小样 + 说明）
右中：色彩/纹样区（色板 <3–5> 色 + 含义）
底部：流程/总结区
```

**UI 样机骨架**：容器材质 + 厚度/倒角 + 顶栏元素逐个定位 + `pixel-accurate`。

**翻车防护**：布局乱 → 写 `modular grid, equal margins, consistent spacing`；中文乱码 → 「所有文字必须为简体中文，笔画正确，不要繁体/拼音/英文替代」。

---

## 7. illustration｜插画 / 艺术

**必填**：画风锚点（画派/媒介）/ 笔触 / 纸面质感 / 留白 / 色板。

**铁律**：插画最怕"默认塑料风"，必须锁死媒介。

**骨架**
```
<风格：水彩/水墨/纸雕/扁平/日漫/国漫>，<媒介质感：宣纸/水彩纸/纸板/网点>，
<笔触：干湿/粗细/飞白>，<主体>，<构图与留白>，<色板>，<情绪>。
no photorealism, no 3D render, no plastic shading.
```

**专属词**：`watercolor wash`、`ink outline`、`paper texture`、`layered paper`、`flat vector`、`screen tone`、`gouache`、`risograph`。

**翻车防护**：串味成 3D → `no 3D render, no glossy shading, flat graphic`；风格不稳 → 加画派锚点而非"好看"。

---

## 8. character｜角色设定 / 立绘

**必填**：造型一致性 / 三视图或姿态 / 服装结构 / 材质 / 配色 / 比例。

**骨架**
```
【角色】<身份>，<年龄感>，<体型比例>，<面部特征>
【服装】<逐件：外层/内层/配饰>，<材质与工艺>，<颜色>
【武器/道具】<形态、材质、尺寸>
【姿态】<站姿/战斗/侧身>，<手部动作>
【展示形式】<三视图/立绘/镜头角度>
【背景】<纯色/氛围场景>
【禁止】肢体错误、服装结构错误、比例失调、风格漂移
```

**翻车防护**：多图不一致 → 固化"角色卡"段落原样复用；肢体崩 → `correct anatomy, natural joints, symmetrical proportions`。

---

## 9. scene｜电影感场景 / 叙事

**必填**：事件瞬间 / 镜头语言 / 氛围介质 / 前中后景 / 调色。

**铁律**：写"正在发生的事"，不写静态摆放。

**骨架**
```
【事件】<谁> 正在 <做什么>，处在 <什么瞬间>
【场景】<地点> + <时间> + <天气> + <介质：雾/尘/雨/蒸汽>
【人物】<外貌/服装/表情/与环境的尺度关系>
【镜头】<焦段> + <景别> + <机位> + <是否主观>
【光】<方向> + <冷暖> + <体积光/光束>
【色彩】<主辅色> + <调色风格>
【质感】film grain + slight halation + subtle chromatic aberration
【画幅】16:9 / 2.39:1
```

**翻车防护**：像插画 → `live-action film still, photographic realism`；无电影感 → 补镜头四常数（颗粒/光晕/景深/宽银幕）。

---

## 10. architecture｜建筑 / 室内

**必填**：透视与焦段 / 材质 / 光环境 / 时间 / 人物比例参考 / 后期风格。

**骨架**
```
<建筑类型与风格>，<材质：混凝土/石材/木饰面/玻璃>，
<视角：24mm 广角/轴测/一点透视>，<时间与光：黄昏/正午/夜景灯光>，
<环境：植被/水面/人>，architectural photography, ultra sharp, <画幅>.
```

**翻车防护**：透视崩 → `correct one-point perspective, vertical lines parallel, no distortion`；假 → 写真实材质与反射。

---

## 11. guofeng｜古风 / 国潮 / 东方

**必填**：朝代与形制 / 器物考据 / 画风（水墨/工笔/青绿）/ 留白 / 色彩体系 / 反面清单。

**铁律**：国风失败多因"文化串味"，必须给反面清单。

**骨架**
```
【形制】<朝代> <服饰/器物>，<结构细节>，<材质>
【画风】<水墨/工笔/青绿山水/敦煌壁画>，<纸绢质感>，<笔触>
【构图】中轴对称 / 大面积留白 / 散点透视
【色彩】朱砂 / 石青 / 石绿 / 赭石 / 月白 ...
【气质】清冷 / 禅意 / 苍茫 / 克制
【禁止】不要西式盔甲、哥特边框、赛博元素、影楼风、塑料感
```

**专属词**：留白、晕染、飞白、没骨、界画、绢本、矿物颜料、云雷纹、缠枝莲。

**翻车防护**：西化 → 反面清单；太艳 → `低饱和、矿物颜料、做旧绢本`。

---

## 12. brand｜Logo / 标志 / 品牌视觉

**必填**：可识别性 / 几何结构 / 单色可用性 / 负空间 / 禁用元素 / 应用场景。

**铁律**：logo 求"能缩小、能单色、能刻章"，不求细节多。

**骨架**
```
<图形概念> logo for <品牌名>，<几何构成：正负形/对称/字母变形>，
<风格：极简/几何/手写/徽章>，<配色：单色/双色>，
flat vector, scalable, works in one color, no gradients, no photorealism.
```

**翻车防护**：太复杂 → `simple geometric construction, legible at 32px`；出成 3D → `flat vector logo, no 3D, no bevel`。

**注意**：涉及真实品牌资产时，改为"气质相似但原创"，并说明法律风险。
