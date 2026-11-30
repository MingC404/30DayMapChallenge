# Day 29 / Raster — Nanjing, Layer by Layer

当前交付：[单幅循环 GIF](outputs/nanjing_layer_by_layer.gif) · [同版式现代帧 PNG](outputs/nanjing_layer_by_layer_modern.png)，均为 **1600 × 2020 px**，署名 Ming Cao。地图占画幅宽度的 90%，没有四联图框。保留[原四联静态首稿](outputs/nanjing_layer_by_layer_draft.png)供对照。标题沿用 Georgia Regular 2.8% 画幅宽，DAY / THEME 为 Segoe UI Semibold 1.1%、0.08em 字距，副标题 Segoe UI 1.2%。未改 gallery，未 commit 或 push。

循环顺序为六朝建康 → 明代南京 → 民国南京 → 现代南京。每期设置 2000 ms 停留，相邻期有 700 ms 交叉淡化（14 步 × 50 ms）；含过渡终点的全不透明画面实测各为约 2050 ms。全循环 **10.8 秒**，GIF 编码合并相同相邻帧后为 57 帧，约 2 MB。现代画面最后用 350 ms 淡至共同底图，再用 350 ms 淡入六朝；循环首尾画面逐像素相同。

动画只读取首稿保留的四张同网格 GeoTIFF 和 `evidence_utm50n.geojson`，没有重新下载数据、配准或重投影。各期图层位置和几何固定，只混合透明度。共同水系始终在上层保持可见；标题、定位地标、指北针、比例尺和署名固定。时期、年代、证据类型及说明在过渡中点直接切换，在地图淡化之后单独绘制，不叠加两套文字。现代帧保留细明城垣线与最近邻像元纹理。

离线生成与核验动画：

```powershell
python 29/animate.py
python 29/verify_animation.py
```

生成器会自动核验实际解码后的 GIF：检查输入哈希、四期完整停留、10.8 秒总时长、水系及固定版式不动、单一清晰时期标注、共同底图回环及首尾连续，并核对现代 PNG 与 GIF 现代停留帧一致。报告为 `outputs/animation_report.json`、`outputs/animation_validation.json`；临时检查图只存 `.work/animation/`，核验不依赖这些临时图。

这张图提供的阅读线索是：大行宫考古地点定位六朝核心；明代京城将更大范围纳入城垣；民国图可辨认城南密集街区及下关、浦口的沿江片段；2020 建成区越过城垣，向河西、江宁、城东及长江对岸延伸。这是有证据约束的空间对照，不是四张完整建成区图，也不追踪单一“市中心”的连续迁移。

## 四期来源与可画内容

| 面板／历史阶段 | 代表资料、资料年代及链接 | 本稿实际画什么／不能支持什么 |
| --- | --- | --- |
| 六朝建康：以东晋—南朝 317–589 年为切片 | 张学锋《六朝建康城的研究、发掘与复原》，2009 年《蒋赞初先生八秩华诞颂寿纪念论文集》276–292 页；前身为 2006 年论文。[作者研究全文及图10的 2025 年转载](https://www.thepaper.cn/newsDetail_forward_31120700)，[南京大学作者书目核对](https://ias.nju.edu.cn/9d/d2/c13139a630226/page.htm) | 采用文章中 L、M 两发掘地点的现代地址近似点；以镇淮桥北侧推定朱雀航附近为起点，画北偏东约 25° 的**推定轴线**。论文复原图有明确出处，但作者承认边界仍是初步推测；本稿**不描绘封闭都城范围，也不填充六朝建成区**。点位不是实测探方，道路也不是连续出土的 5.1 km 线。 |
| 明代南京：约 1386 年京城格局 | 袁俊卿《明朝京城垣》，[故宫博物院公开 PDF](https://img.dpm.org.cn/Uploads/pdf/2203/T00044_00.pdf)，正文及英文摘要记京城修筑为 1366–1386 年。四重体系另参[南京市文旅局城墙专题](https://wlj.nanjing.gov.cn/ztzl/mcq/njmcq/) | 明确只采用**京城／应天府城**，不采用宫城、皇城或外郭。现阶段几何来自下列 1932 历史图上可辨认的城墙线路，是较晚地图对明代线路的近似代理。虚线及淡色栅格表达**约略城垣包围范围**；内部包含空地、宫苑等，不能解释成建成区。明故宫只标定位点，不复原宫城边界。 |
| 民国南京：1932 修订版 | 英国 War Office《NANKING》1:25,000，中研院图层 `Nanking_25K_1932`。[地图入口](https://gis.sinica.edu.tw/showwmts/index.php?l=Nanking_25K_1932&s=nanjing)，[图层目录](https://gis.sinica.edu.tw/nanjing/) | 原图图廓写 **1927 年出版、1932 年 2 月小修**，不能说成 1932 年全面实测。可辨房屋、街区排线、田地、城墙和河港；人工圈出 8 片有明确房屋／街区符号的**选取街区包络**并栅格化。包括城南、下关和浦口；不把道路网、行政范围或规划线当作已建成城区。没有提取全城所有零散房屋，留白是“未描绘／证据不足”，不是“确认未建成”。 |
| 现代南京：实际数据年 **2020** | [UMD GLAD 官方产品](https://www.glad.geog.umd.edu/dataset/GLCLUC2020)，Potapov 等（2022），[DOI](https://doi.org/10.3389/frsen.2022.856903)；采用 [GLCLU v2 年度图下载页](https://storage.googleapis.com/earthenginepartners-hansen/GLCLU2000-2020/v2/download.html)，源瓦片 [2020/40N_110E.tif](https://storage.googleapis.com/earthenginepartners-hansen/GLCLU2000-2020/v2/2020/40N_110E.tif) | 年度图类别 **250 = built-up**。源像元 0.00025°，名义约 30 m；人工地表进入像元即可被识别，不要求人工地表占像元大多数。本稿最近邻投到 60 m 显示网格，保留块状纹理，不平滑、不向量化。不是 2026 年现状。v2 更新过建成区；不混用另一个 built-up change 产品或 GEE 的类别编码。 |

本地仓库没有找到另含 GLAD 链接的 Notes；因此先核查官方 GLAD 产品和类别表，再选定 v2 2020 年度图。官方页也提供单独的 2000–2020 built-up change 产品；本稿没有使用那个产品的 1／2 编码。

## 定位与同网格处理

- 历史图直接采用中研院已配准 WMTS 的 `GoogleMapsCompatible` 坐标，不重新拉伸图像。保留原拼图 `data/sources/nanking_1932_mosaic.jpg`、瓦片起点 `mosaic_grid.json`、服务说明 `wmts.xml`。`data/traces.json` 保存人工描绘的**原拼图像素坐标**，可以回叠检查。
- 用中华门、中山门、仪凤门对照原图城门和 OpenStreetMap 现代位置。OSM 原始 API 窗口保存在 `data/sources/osm_*.osm`；中华门采用节点 1532713438，中山门和仪凤门采用 way 859591128、461035550 的节点坐标均值。未做橡皮拉伸，也未为追求零残差拟合控制点。当前描点距离分别约 **71、228、156 m**，记录于 `outputs/render_report.json`；这是三个地标的核对差，不是整图 RMSE 或历史边界精度。
- 六朝点位用文章的现代地名描述定位：L 在太平南路／中山东路东南侧，M 为南京图书馆新馆工地（现代馆址 way 94327966 作为地址代理）。推定朱雀航取镇淮桥（way 788486982）北侧约百米一带。轴线长度 5.1 km 是图示选取的推定延伸，不是已发掘道路长度；起点和轴向误差会沿线放大。图10原始 JPG 下载失败，保留了含图号、论文出处及定位推论的完整转载 HTML；**没有从不可读图像中虚构城界**。
- 公共网格：**EPSG:32650，WGS 84 / UTM 50N，60 m，440 × 440**；范围 `[655380, 3534000, 681780, 3560400]` m。GLAD 原始窗口保留原有经纬度像元和 affine；`render.py` 用最近邻重投影，用像元中心规则栅格化历史包络。60 m 是制图显示分辨率，不是历史资料的定位精度，也不是 GLAD 的原生分辨率。最近邻会漏取部分窄小地物。
- 四个输出 GeoTIFF 同 CRS、范围、尺寸及 affine。民国层只记录正证据，0 被标为 nodata，不能对其与现代层直接计算增长率；明代层的 1 是城垣包围范围。六朝只输出点／线于 `data/evidence_utm50n.geojson`，不为满足四期栅格而捏造面。
- 四面板浅色水系统一取 GLAD **2020 年度图 207 类（90–100% 时段的水面）**；“permanent water”是图上简写，不表示每年每日无变化。没有复原历史江岸、秦淮河或玄武湖。水系保留栅格形态，因此小水体会有碎点。现代点状地标只是定位参考，不表示各期同名建筑都已存在。

## 复现与核验

Windows 字体需 Georgia、Segoe UI（Regular／Semibold）。安装 `requirements.txt` 后，在仓库根目录运行：

```powershell
python 29/render.py
python 29/verify.py
```

本机已用 `25/.venv/Scripts/python.exe` 完成渲染；离线重绘不需要网络。可选 `python 29/acquire.py` 重取 GLAD 窗口及历史地图瓦片；`prepare_references.py` 保留文献页面，`fetch_extra.py` 取现代控制点窗口，`controls.py` 整理地标候选。外部服务可能限流，复现应优先使用已保留输入；GLAD 全瓦片很大，脚本只用 HTTP range 获取本图窗口。

`outputs/source_manifest.json` 记录输入 SHA-256、URL、抓取时间；`outputs/validation.json` 检查同网格、类别、历史面与描线一致以及 PNG 尺寸／签名。已人工检查原历史图、四联图布局与 100% 像元局部；并检查重复离线渲染的一致性。

仍缺的证据：六朝城墙、宫城边界可统一定位的考古坐标／研究矢量；明代同期、可靠配准的完整京城线路；民国全域逐块建筑符号分类及边界审查。上述不足在图中以点、虚线或留白保留，不以插值补足。没有跨口径面积增长率。

GLAD：CC BY 4.0，按上述 Potapov 等（2022）引用，处理包括窗口裁切、分类及重投影。历史地图：中研院托管的 War Office 老图，仅作为研究与手工重绘依据，本稿不嵌入原图。现代定位数据 © OpenStreetMap contributors，ODbL；研究转载与故宫 PDF 保留供来源核查，不作为背景画面。
