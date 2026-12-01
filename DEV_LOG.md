# 智能制造专区 · 开发日志（DEV_LOG）

> 项目：智能制造专区（ai-manufacturing-zone）
> 服务器：阿里云 ECS 47.115.223.159（Docker Compose）→ 应用端口 8804 → 外部地址 http://47.115.223.159:8804
> 技术栈：前端 React + Vite（单文件 SPA），后端 Flask（Python），数据存 JSON 文件
> 本文档用通俗中文记录开发过程，方便非技术同事看懂在做什么。

---

## 一、项目背景

专区原本是一个"项目矩阵"展示页：顶部大标题（Hero）+ 解决方案卡片 + 智能体项目卡片 + 管理后台。

老板提出改进要求：在专区顶部做一张**"智能制造 AI 智能体整体解决方案架构图"**，逻辑是
`企业层级 → 部门 → 业务场景 → 智能体集群 → 能力中台 → 技术底座 → 算力/基础设施`，
风格参照组织架构图，用户点击业务场景能看到对应智能体列表。

采用敏捷开发：先做原型，每一步跟老板确认。

---

## 二、需求对齐记录

### 第一轮（原型阶段）
| 决策点 | 结论 | 理由 |
|--------|------|------|
| 架构图位置 | 替换原 Hero 区 | 老板说"展示在专区顶部" |
| 点击交互 | 弹出右侧侧边栏展示智能体 | 不离开当前视图，体验流畅 |
| 视觉风格 | 现代科技感（深色+发光边框+渐变+hover动效） | 契合专区整体暗色调 |
| 数据来源 | 原型先硬编码，结构按可配置设计 | 快速出效果给老板看 |

### 第二轮（本轮 · 老板给了真实企业资料）
老板发来《东莞市老友五金制品有限公司2025》产品册 PDF，说"这个企业就是智能制造行业"，
并强调"还有一些行政、管理部门"。

**从 PDF 提炼出的真实组织架构（第3页组织架构图）：**
- 顶层：总经理 → 副总 / 生产厂长
- 8 个部门：财务部、工程部、行政部、业务部、PCM部、生产部、模具部、品质部
- 各部门下属岗位见"功能清单"

**结论：把原型里的通用部门换成这家企业的真实 8 部门，并补齐行政/管理部门的场景。**

---

## 三、功能清单（通俗中文）

1. 专区顶部展示一张五层架构图，最上方是"总经理→副总/生产厂长"的组织层级。
2. 架构图按真实企业 8 个部门展开：每个部门列出它的典型业务场景。
3. 每个业务场景对应一个 AI 智能体，点击场景从右侧滑出详情栏，显示智能体名称、职责、能力清单。
4. 架构图往下依次是：智能体集群 → Agent协同调度中枢 → AI能力中台 → 技术底座&算力 → 三种部署模式 → 数据流闭环。
5. 排版参照组织架构图风格，层级清晰、连接线明确。
6. 管理后台可维护项目卡片（沿用原有能力，本轮不动）。

**明确不做的（边界）：**
- 本轮架构图数据仍硬编码，不做后台可视化编辑架构（下一轮再做）。
- 不改后端 Flask 接口。
- 不做真实智能体的对接，只做展示原型。

---

## 四、真实部门 → 业务场景 → AI 智能体 映射（依据 PDF 整理）

| 部门 | 典型业务场景 | 对应 AI 智能体 |
|------|-------------|---------------|
| 生产部 | 压铸排产、产线异常处置、产能分析、装检工单跟踪 | 生产调度智能体 |
| 品质部 | AI视觉质检、不良根因分析、SPC数据分析(CPK)、质检报告生成 | 质检分析智能体 |
| PCM部 | 库存优化、物料齐套(MC)、生产计划(PC)、仓库出入库 | 供应链计划智能体 |
| 模具部 | 模具设计评审、制模进度跟踪、CNC加工排程、模具验收 | 模具工艺智能体 |
| 工程部 | 项目交付跟踪、图纸/BOM设计问答、新品试产分析 | 工艺研发智能体 |
| 业务部 | 订单跟单、客服问答、交期预警、客户报价 | 业务跟单智能体 |
| 行政部 | 智能考勤排班、设备科预测性维护、IT运维、后勤管理 | 行政人事智能体 / 设备运维智能体 |
| 财务部 | 智能报销审核、成本核算分析、应收应付预警 | 财务分析智能体 |

（设备运维单列：PDF 里"设备科"隶属行政部，但预测性维护是独立智能体，映射时兼顾。）

---

## 五、任务拆分（垂直切片）

| 任务 | 内容 | 依赖 | 状态 |
|------|------|------|------|
| T0 曳光弹 | 架构图替换 Hero + 点击场景弹侧边栏（通用部门版） | — | ✅ 已完成 |
| T1 真实部门 | 重构 architectureData.js 为真实 8 部门 + 总经理层级 + 子岗位 + 10 智能体 | T0 | ✅ 已完成 |
| T2 排版优化 | 新增 OrgTree 组织架构图（总经理→副总/生产厂长→8部门），部门卡带岗位标签 | T1 | ✅ 已完成 |
| T3 部署验证 | 上传构建、本地 8804 验证、外部地址确认 | T2 | ✅ 已构建，待老板外部确认 |

---

## 五·补 本轮（第二轮）实现记录

**改动的三个文件：**

1. `architectureData.js` — 全量重写为真实企业数据。
   - `enterprise`：东莞老友五金制品有限公司（专业光模块结构件 · 锌合金压铸）。
   - `org`：新增组织架构树 `{ ceo: 总经理, branches: [副总 → 财务/工程/行政/业务, 生产厂长 → PCM/生产/模具/品质] }`。
   - `departments`：8 个部门，每个带 `positions`（子岗位）和 `scenarios`（业务场景，指向 agentId）。
   - `agents`：10 个智能体（生产/品质/供应链/模具/工艺研发/业务跟单/设备运维/行政人事/财务/经营决策），各含描述与能力清单。
   - 新增导出 `getDepartmentById(id)` 供组织树取部门名/颜色。

2. `ArchitectureDiagram.jsx` — 新增 `OrgTree` 组件（总经理 → 副总/生产厂长 → 部门叶子），
   插在"企业顶层"和"部门场景层"之间；`DepartmentLayer` 每列加上部门英文名与子岗位标签；
   侧边栏顶部同步显示部门岗位。

3. `architecture.css` — 加组织树样式（顶部连接线、分支框、部门彩色叶子），
   部门网格从 5 列改为 8 列，并补 1280px→4 列、1100px→3 列、768px→2 列（组织树转竖排）响应式。

**部署方式（沿用第一轮踩坑后的方案）：**
文件 base64 分块 → SSH 里 `base64 -d` 落盘 → `rm -rf node_modules/.vite` → `npx vite build` → dist 由 Flask 直服，无需重启后端。

---

## 五·补2 第三轮微调（老板反馈后）

1. **去除具体公司名称（通用官网要求）** — commit `807268e`
   - 顶部企业框：`东莞老友五金制品有限公司` → `智能制造企业`，副标题改为通用表述。
   - 顺带中性化厂商特征词：生产调度去掉"锌合金"，质检"光通信级"→"高精度品质管控"（保留 CPK>1.67、≤50PPM 等通用质量指标）。
   - 组织架构/部门/岗位/场景这些通用内容不动。

2. **字号整体放大（照顾不同年龄段阅读）** — commit `d7395b3`
   - `architecture.css` 全站字号上调一档：正文类 12→15、标签类 10→12、标题类同比放大（主标题 32→40、企业名 18→24 等）。
   - 容器加宽 1400→1560px；部门网格由 8 列改为 **4 列两行**，让放大后的文字有空间不挤。
   - 侧边栏加宽 420→480px，点击/触控留白同步加大；响应式断点重排（≤1100 两列、≤768 单列）。

---

## 五·补3 第四轮（老板反馈项目矩阵三个问题）

老板在后台添加了好几个项目，反馈三个问题：

1. **明明地址能访问，页面却显示"离线"。**
2. **添加项目时选的"主题色"没有任何效果。**
3. **后台配颜色只能手输十六进制，应该有调色板。**

### 问题1：诊断"离线"根因（心跳探测走的是服务器端）

- 现象：外部浏览器能打开的项目地址，后台仍显示"离线"。
- 排查：心跳是**服务器自己去访问**那个地址（`app.py` 后台线程 + requests），不是老板的浏览器。
  经实测确认是 **回环（hairpin NAT）问题**——容器里访问自己的公网地址:端口（`180.127.11.169:2188X`）连不通：
  只有配了内网心跳地址（`127.0.0.1:8800`）的 Pascal 显示在线，其余填公网地址的全部 ConnectTimeout；
  填另一台服务器（219.133.7.139）公网的被 Connection reset。
- 内网实测确认在听的服务端口：8800 / 8801 / 8803 / 8804 / 8805 / 8806（外加 8901 next-server）。
- 解决方案（老板选"加测试按钮 + 我填内网口"）：
  - `app.py` 新增 `probe_url()` + `/api/admin/probe`（需登录），返回 `{alive, status, error}`，
    带中文可读错误（区分"无法建立连接 / 超时 / 5xx / SSL 告警但可达"）。
  - 编辑弹窗里"访问地址""心跳检测地址"各加一个「测试连接」按钮，实时给出在线/离线判定和原因。
  - "心跳检测地址"下加醒目提示：本机项目心跳地址请填**内网** `http://127.0.0.1:<内部端口>/`（如 8804），
    公网地址服务器无法回环访问会误判离线。
  - 即"访问地址"给访客点、保持公网 URL；"心跳地址"给系统探、填内网 URL，两者分开。

### 问题2：让"主题色"真正起作用（老板选"卡片主视觉配色"）

- 根因：主题色以前只体现在"无图片时的头像底色"，且写死成 blue/green… 几个命名类，有图或选任意色就看不见。
- 改法：卡片渲染时用 `toHex()` 把命名色或任意十六进制解析成真实色值，写入 CSS 变量
  `--proj-color / --proj-soft / --proj-glow`，驱动卡片主视觉：
  顶部 4px 渐变条、头像底、角色副标题文字、能力要点圆点、"访问"链接、hover 边框与光晕。
  调色板选任意颜色都能立刻体现在卡片上。

### 问题3：手输十六进制 → 原生调色板

- 项目编辑弹窗 + 后台"外观配置"（主色调 / 画布背景色）全部换成 `<input type="color">` 原生取色器，
  旁边保留一个文本框可微调精确值（用 `.color-picker-row` 布局，色块 + 十六进制预览）。
- 遵循"优先用平台原生能力"原则，不引第三方调色板库。

**本轮改动文件：** `app.py`（新增探测端点，需重启后端）、`src/main.jsx`（测试按钮/提示/色板/卡片配色变量）、
`src/style.css`（`--proj-color` 主视觉 + `.field-hint`/`.probe-badge`/`.color-picker-row` 等表单辅助样式）。

**部署：** base64 上传 3 个文件 → `rm -rf node_modules/.vite && npx vite build` → **`bash start.sh` 重启 Flask**
（本轮不同于前几轮：改了 `app.py`，必须重启后端才生效；前端改动无需重启）。

**验证：** 登录后实测 `/api/admin/probe`——内网 8800/8801/8803/8804/8805/8806 全部 `alive:true (200)`，
公网 `180.127.11.169:21886` 返回 `alive:false` 并给出清晰中文原因，证实回环判断与测试按钮均正常。

---

## 五·补4 第五轮（官网迁移阿里云 + 侧边场景"价值卡"新样式）

### 1. 官网迁移到阿里云，部署方式改为 Docker

老板把官网从原容器迁到了阿里云：新地址 **http://47.115.223.159:8804/**，SSH `root@47.115.223.159:22`。
实测确认新部署形态（和老服务器完全不同，务必记住）：

- 端口 8804 由 **docker-proxy** 监听 → 应用跑在名为 `ai-manufacturing-zone` 的容器里，`python app.py`。
- 工程在宿主机 `/data/projects/ai-manufacturing-zone/`，用 **docker compose** 管理（service=app）。
- 目录：`Dockerfile` + `docker-compose.yml` + `.env`（端口/管理员账号密码/SECRET_KEY）+ `NOTES.md` + `source/` + `data/`。
- **只有 `data/` 是挂载卷**（映射到容器 `/app/data`，存 projects.json、uploads），容器重建不丢。
- `source/` 里只有 `app.py`、`requirements.txt` 和**已编译的 `dist/`**——**没有前端 src 源码，宿主机也没装 node**。
- Dockerfile 逻辑：装 python 依赖 → COPY app.py → COPY source/dist/ → CMD python app.py。

**新的前端部署流程（和以前"上传 src 到服务器再 build"不一样）：**
1. 本地 `F:\projects\ai-manufacturing-zone` 编辑 src → `npm install`（首次；Windows 默认 npm 缓存会 EPERM，
   加 `--cache <工作区目录>` 绕过）→ `npx vite build` 生成 `dist/`。
2. 把 `dist/`（index.html + assets/*.js/*.css）上传覆盖宿主机 `source/dist/`。
3. `cd /data/projects/ai-manufacturing-zone && docker compose up -d --build` 重建镜像并重启容器。
4. `curl 127.0.0.1:8804` 确认返回的是新 hash 的 bundle。

### 2. 侧边弹窗"价值卡"新样式（老板给了参考图，先做 1 张样板）

老板发来 4 张"AI Agent 场景"参考卡（星纪元公众号），说这种效果吸引用户，问加在哪些侧边弹窗合适。
拆解参考卡好看的三要素——**① 三个量化 KPI 大数字 ② 一条"处理流程"步骤链 ③"引入前痛点✗/引入后收益✓"对比色块**，
这三样我们原来的侧边弹窗（点业务场景滑出的 `DetailSidebar`）都没有。

**契合度判断：** 这套"流程+数字"叙事最适合**交易/决策类、能量化前后对比**的场景——业务部（订单跟单/客服/交期）、
PCM（齐套/库存/排程）、财务（报销发票识别）、品质（视觉质检）、生产（排产/异常）、设备（预测性维护）。
**不适合**的是仪表盘类（经营看板）和纯知识问答类（人事政策/IT运维/图纸问答），它们没有清晰步骤链，硬套别扭。

**老板拍板：** 先做 1 张样板（选最契合的「业务部 · 订单智能跟单」），用行业标杆示意数字，满意再铺开。

**实现（向后兼容，最小改动）：**
- `architectureData.js`：给 `biz-order` 场景加一个可选的 `feature` 对象（category / summary / metrics[3] /
  flowLabel+flow / before / after）。**只有带 feature 的场景走新样式，其余场景保持原样**，方便逐张铺开。
- `ArchitectureDiagram.jsx`：`DetailSidebar` 判断 `scenario.feature` 存在则渲染价值卡（分类标签→高亮描述→
  KPI 三宫格→流程链→痛点/收益对比块→"核心能力"补充），否则走旧的简洁布局。加了个 `highlightAI()`
  把描述里的"AI 智能体"高亮（用 split+map，不用 innerHTML）。
- `architecture.css`：新增 `.arch-feature/.arch-metrics/.arch-flow/.arch-callout(-before/after)` 等样式，
  沿用站点暗色主题（痛点红调、收益绿调），未做浅色版。

**部署：** 本地 build 出 `index-BNP_Z86c.js` / `index-fvoekS0l.css` → 上传覆盖 `source/dist/` →
`docker compose up -d --build` → 容器重建，线上已返回新 bundle 且含"引入前痛点"标记。

**老板确认：** 打开后满意，拍板"就这个观感，全部场景铺开"。

### 3. 样板验收后铺开到全部 24 个业务场景

老板认可样板观感，要求所有场景弹窗统一升级为价值卡。逐场景补 `feature` 内容：

- 8 个部门 24 个业务场景全部加 `feature`（category / summary / metrics[3] / flowLabel+flow / before / after），
  KPI 仍用行业标杆示意数字（通用站无真实客户数据）。
- **流程链有两种形态**：大多数场景是"接收→处理→输出"的线性步骤，用 `→` 箭头；
  但「产能瓶颈分析」「模具设计评审」本质是**并列评估维度**、没有先后顺序，硬套箭头会别扭。
  给 `feature` 加了可选的 `flowStyle:'dims'`，侧边栏据此把分隔符从 `→` 换成中点 `·`（`.arch-flow-dot`），
  `flowLabel` 也相应写成"评估维度"。
- 无 `feature` 的场景保留旧简洁布局（向后兼容判断仍在），目前 24 个都已带上，等于全量切换。

**部署：** 本地 build 出 `index-D4PNeRoN.js`（189 kB）/ `index-BIRSsk1_.css`（34 kB）→ 上传覆盖 `source/dist/` →
`docker compose up -d --build` → 容器重建，线上 `curl` 返回新 bundle 且含"引入前痛点"标记。

---

## 五·补5 第六轮（底层知识库：公网采集 + 用户上传 + RAG 问答 + 友情链接）

### 1. 需求背景（与老板对齐）

老板要求"底层知识库要采集行业的公网信息 + 企业用户上传"，页面上要有问答功能。
经逐项确认的决策：

| 决策点 | 结论 |
|--------|------|
| 数据源 | 公网采集 + 用户上传，一期同时做 |
| 检索方案 | FAISS 文件型（本地 index 文件，无外部数据库） |
| LLM/嵌入 | 阿里云百炼 MaaS：qwen-plus + text-embedding-v3（compatible-mode/v1，OpenAI 协议） |
| 用户上传审核 | 需要管理员审核（pending → approve 入库 / reject） |
| 上传格式 | TXT / Markdown / PDF |
| 采集方式 | 管理员后台录入 URL 触发抓取（不做定时爬虫） |
| 问答入口 | 首页新增"知识库问答"模块，访客免登录可用 |
| 友情链接 | 底部展示权威站点；后台可增删改；每条链接可"一键采集入库"（解决"不知道去哪爬"） |
| 用户隔离 | 不做（全部公共知识库，私人库后续扩展） |

### 2. 实现内容

**后端（新增 `kb.py` 知识库引擎 + `app.py` 新增 13 个路由）：**

- `kb.py`：百炼嵌入/LLM 客户端（每批最多 10 条嵌入、失败给中文错误）、
  文本切块（约 600 字/块、重叠 80、句读处断开）、网页正文抓取（requests + BeautifulSoup，剔除导航/脚本）、
  PDF 文本提取（pypdf）、`KnowledgeStore` 类（文档审核流转 + FAISS IndexIDMap2 索引读写 + 检索 + RAG 问答 + 友情链接管理）。
- 数据文件全部在 `data/` 挂载卷内：`kb_docs.json`（文档元数据）、`kb_chunks.json`（分块文本）、
  `kb_index.faiss`（向量索引）、`kb_meta.json`（自增 id）、`links.json`（友情链接）。
- 审核流转：用户上传 → pending（只存文本不嵌向量）；管理员通过 → 此时才嵌入入索引；拒绝/删除 → 索引同步移除（remove_ids）。
- 管理员主动采集（后台录 URL / 友情链接一键采集）视为已审核，直接 approved 入库。
- 问答：检索 top-5 → 拼参考资料 prompt → qwen-plus 生成，带引用来源（标题+URL+摘要，去重）；
  知识库无相关内容时诚实告知，不让模型编造。
- 防滥用：公开问答限流每 IP 每分钟 10 次、上传每 5 分钟 6 次；上传限 TXT/MD/PDF、10MB。

**前端（新增 4 个组件 + main.jsx 接入）：**

- `KnowledgeQA.jsx`：首页"知识库问答"模块——对话式 UI（建议问题气泡、回答带参考来源）、
  旁边"＋上传资料"公开上传按钮（免登录，提示审核后入库）。
- `LinkFooter.jsx`：底部"推荐站点"友情链接条——访客点击跳转；管理员登录时每条链接旁出现"采集"小按钮。
- `AdminKB.jsx`：后台"知识库管理"标签——URL 采集输入框、统计（已入库/待审核/知识块数）、
  状态筛选（待审核/已入库/已拒绝/全部）、审核操作（通过/拒绝/重新通过/删除）。
- `AdminLinks.jsx`：后台"友情链接"标签——链接增删改 + 每条"采集入库"按钮。
- 导航栏加"知识问答"锚点；首次启动自动预填 6 个智能制造权威站点（工信部、e-works、工控网、中国智能制造网、赛迪、电子标准院）。

**部署配置：** `Dockerfile` 加 `COPY source/kb.py`；`docker-compose.yml`/`.env` 加 `DASHSCOPE_API_KEY`
（`.env.example` 提供模板，真实 key 只在服务器 `.env`，不进 git）；`requirements.txt` 新增
numpy / faiss-cpu / pypdf / beautifulsoup4。Dockerfile 与 docker-compose.yml 从此纳入 git 版本控制。

### 3. 端到端验证（全部通过）

| 验证项 | 结果 |
|--------|------|
| 公开上传 TXT → pending | ✅ 返回"等待管理员审核" |
| 管理员登录 → 通过审核 | ✅ 嵌入入库（真实调百炼嵌入） |
| RAG 问答（内网+公网） | ✅ qwen-plus 基于知识库回答，带引用来源，未编造 |
| 后台录 URL 采集工控网首页 | ✅ 8546 字、15 个知识块直接入库 |
| 友情链接一键采集 e-works | ✅ 4441 字、8 个知识块直接入库 |
| 删除文档 | ✅ 向量同步移除（16→15 块） |
| 公网 47.115.223.159:8804 | ✅ 新 bundle index-BnShum0V.js 上线 |
| 默认友情链接初始化 | ✅ 6 条权威站点 |

### 4. 踩坑记录

- **本地冒烟测试用 mock 嵌入**：写了个临时脚本 mock `kb.embed_texts`，把"切块→pending→approve→search→reject→delete"
  全流程在本地跑绿再上服务器，避免拿线上环境试错。真实百炼调用只在服务器端验证。
- **Git Bash 的 curl -o /tmp/xxx 路径陷阱**：Windows 原生 curl 不认 MSYS 虚拟 `/tmp`，文件写到了别处；
  验证公网接口时改为直接管道输出，不落盘。

---

## 六、踩坑记录（现象 → 原因 → 解决）

1. **黑屏 + `DEFAULT_FEATURES is not defined`**
   - 现象：外部地址访问全黑，控制台报 ReferenceError。
   - 原因：删掉了 DEFAULT_FEATURES 常量，但下方"解决方案"区还在 `.map()` 引用它。
   - 解决：连带删除整个 solutions section（架构图已覆盖该内容）。

2. **构建产物不含新数据（grep 到 0）**
   - 现象：源码明明有"生产部"，但 dist 里搜不到。
   - 原因：Vite 缓存 node_modules/.vite 未清。
   - 解决：`rm -rf node_modules/.vite` 后重新 build。

3. **SFTP 上传超时 / shell 吞引号**
   - 现象：直连 SFTP createWriteStream 卡住；python3 -c 内联命令引号被吞报语法错。
   - 原因：容器网络 + 多层 shell 转义。
   - 解决：文件 base64 单行编码，SSH 里 `echo '<b64>' | python3 decode_b64.py <目标>` 落盘。

4. **后台"心跳"把能访问的项目误判为离线**
   - 现象：外部浏览器能打开的项目，后台显示"离线"。
   - 原因：心跳是服务器端主动探测，容器无法回环访问自己的公网地址:端口（hairpin NAT）。
   - 解决：本机项目的"心跳地址"填内网 `http://127.0.0.1:<内部端口>/`；
     "访问地址"仍填公网 URL 给访客点。新增「测试连接」按钮 + `/api/admin/probe` 让管理员自查并看到具体原因。

5. **改了 `app.py` 但后端行为没变**
   - 现象：加了新接口，请求却 404。
   - 原因：前几轮只改前端，dist 由 Flask 直服无需重启；但后端代码改动必须重启进程。
   - 解决：`bash /root/ai-manufacturing-zone/start.sh`（内含 pkill + setsid 重启）；watchdog 每 30s 兜底，端口活着就不干预。

6. **迁阿里云后按老办法上传 src 到 /root 失败**
   - 现象：`/root/ai-manufacturing-zone` 不存在，8804 由 docker-proxy 监听，宿主机没有 node，也找不到前端 src。
   - 原因：迁移改成了 Docker 部署，源码只在宿主机 `source/`（且只留 app.py + 编译好的 dist），前端 src 不在服务器上。
   - 解决：改为"本地 vite build → 上传覆盖 `source/dist/` → `docker compose up -d --build`"；
     本地 `npm install` 报 EPERM（Windows 默认 npm 缓存被占用），加 `--cache <可写目录>` 绕过。

---

## 七、项目结构

```
ai-manufacturing-zone/
├── app.py                    # Flask 后端：配置/项目/心跳/上传/登录/知识库/友情链接 API + 静态托管
├── kb.py                     # 知识库引擎：百炼嵌入/LLM、切块、抓取、FAISS 索引、KnowledgeStore
├── Dockerfile                # Docker 镜像构建（纳管版本控制）
├── docker-compose.yml        # 编排（含 DASHSCOPE_API_KEY 透传）
├── .env.example              # 环境变量模板（真实 .env 不进 git）
├── index.html                # Vite 入口
├── vite.config.js            # base:'./' 相对路径
├── package.json              # react + vite
├── requirements.txt          # flask + requests + numpy + faiss-cpu + pypdf + bs4
├── start.sh                  # 启动脚本（PORT=8804，历史遗留）
├── watchdog.sh               # 进程守护（历史遗留）
├── data/                     # 运行时数据（挂载卷，不进 git）
│   ├── projects.json         # 项目卡片数据
│   ├── config.json           # 站点外观配置
│   ├── kb_docs.json          # 知识库文档元数据
│   ├── kb_chunks.json        # 知识库分块文本
│   ├── kb_index.faiss        # FAISS 向量索引
│   └── links.json            # 友情链接
└── src/
    ├── main.jsx              # 主应用（导航/管理后台/项目矩阵）
    ├── KnowledgeQA.jsx       # 首页知识库问答 + 公开上传
    ├── LinkFooter.jsx        # 底部友情链接（管理员可快捷采集）
    ├── AdminKB.jsx           # 后台知识库管理（审核/URL采集）
    ├── AdminLinks.jsx        # 后台友情链接管理
    ├── style.css             # 全局样式
    ├── ArchitectureDiagram.jsx  # 五层架构图组件 + 侧边栏
    ├── architecture.css      # 架构图样式
    └── architectureData.js   # 架构数据（部门/场景/智能体映射）
}
```

---

## 八、启动方式

**当前（阿里云 Docker）：** 工程在 `/data/projects/ai-manufacturing-zone/`，`docker compose up -d --build` 起停；
访问 http://47.115.223.159:8804/。端口/管理员账号密码/SECRET_KEY 在 `.env` 改，改完 `docker compose up -d` 生效。
前端改动：本地 `F:\projects\ai-manufacturing-zone` 编辑 src → `npx vite build` → 覆盖 `source/dist/` →
`docker compose up -d --build`（宿主机没有 node，不能就地 build）。后端 `app.py` 改动同理走 `--build` 重建镜像。

**（历史·已废弃）原容器直跑：** `cd /root/ai-manufacturing-zone && bash start.sh`（Flask 监听 8804），
前端上传 src 后在服务器 `npx vite build`。迁阿里云后不再用这套。

---

## 九、已知限制

- 架构图数据硬编码，改内容需改代码重新构建（下一轮做后台可配置）。
- 智能体是展示原型，未对接真实可运行的智能体服务。
- 知识库为全局公共库，无用户/企业隔离（后续按需扩展私人知识库）。
- 文本切块为固定长度策略（600 字/块），未做语义切块；检索 top-5 固定。
- 问答限流为单进程内存计数，容器重启清零（够用，未上 Redis）。
- 采集仅支持单页抓取，不做整站爬取/定时任务（边界明确，防止失控）。

---

## 十、第七轮：回答 Markdown 渲染 + 采集结果可见性

**需求来源**：用户实测反馈两个问题——
1. 首页问答回答仍是 Markdown 源码（`**加粗**`、`- 列表` 直接显示），对访客不友好；
2. 管理员采集后不知道"采到了哪些数据、采下来的内容长啥样"。

**改动**：
- 前端新增 `src/markdown.js`：轻量 Markdown→HTML（标题/加粗/斜体/有序无序列表/行内代码），先做 HTML 转义再渲染，可安全 `dangerouslySetInnerHTML`；不引入额外 npm 依赖（绕开本机 npm safe-delete 卡死）。
- `src/KnowledgeQA.jsx`：AI 回答改走 `renderMarkdown` 渲染，新增 `.qa-answer-content` 暗色主题排版样式（标题/列表/加粗/code 均按现有设计令牌）。错误与用户消息仍纯文本。
- 后端 `kb.py` 新增 `get_doc_detail(doc_id)`：返回文档元数据 + 完整分块文本 `chunks` + `chunk_count`。
- 后端 `app.py` 新增 `GET /api/admin/kb/docs/<doc_id>`（管理员鉴权），用于单文档预览。
- 前端新增 `src/DocPreview.jsx` 弹窗组件：展示标题/URL/状态/来源/字数/知识块数，并逐块预览正文（超 240 字折叠"展开/收起"）。
- `src/AdminKB.jsx`：文档列表每行加"预览"按钮；管理员 URL 采集成功后自动弹出所采文档的预览（显示字数、块数、分块内容）。
- `src/AdminLinks.jsx`：友情链接"采集入库"成功后同样自动弹出预览。

**验证**：
- 公网首页 `index.html` 含新 bundle 指纹（`index-CCO6lwVH.js`）→ 前端已生效；
- `GET /api/admin/kb/docs/<id>` 返回 `chunk_count` + `chunks`（实测首份文档 7 块、首块 587 字）；
- `GET /api/kb/stats` 返回 `approved:7, chunks:101`（知识库存量未丢，重建后数据卷正常）。

**已知限制更新**：问答 Markdown 已渲染；采集结果可在后台预览。仍不支持整站爬取/定时自动采集（边界明确）。

---

## 十一、第八轮：修「看不到入库内容」+「采集全是子标题没用」

**需求来源**：老板实测反馈两个问题——
1. 后台"知识库管理"里看不到入库的东西是什么；
2. 采集下来的基本都是网站的子标题，没什么用。

**根因定位（读代码 + 跑测试确认，非猜测）**：
- 问题①其实不是没入库，是**列表默认停在"待审核"标签**（`AdminKB.jsx` 里 `useState('pending')`）。
  而采集入库走的是 `_crawl_to_kb`，以 `approved`（已入库）状态直接写，绕过待审核 → 待审核页永远空。
  预览正文的能力第七轮已经有了（每行"预览"按钮 + `DocPreview`），只是被默认筛选挡住了入口。
- 问题②是**喂给采集器的是门户网站首页**（提示语举例、6 条友情链接默认值全是首页）。
  首页正文本来就是一堆栏目名 + 文章标题；旧的 `fetch_url_text` 只是"整页去标签"，
  于是把首页的标题列表当成正文入库（第七轮验证里"采集工控网首页 8546 字""采集 e-works 4441 字"其实多是这类标题）。

**改动**：
- `src/AdminKB.jsx`：默认筛选 `pending → all`；采集输入框提示语改成"粘贴【具体文章页】地址（不要网站首页）"；
  下方加一条黄色提示 `.kb-crawl-hint`，说明首页抓出来只有栏目导航、采集成功会自动弹预览。
- `src/style.css`：新增 `.kb-crawl-hint` 样式（复用 `--surface-2 / --warning` 设计令牌）。
- `kb.py` 重写 `fetch_url_text` 为简易正文抽取（readability-lite）：
  ① 丢弃结构性噪音标签（script/style/nav/header/footer/aside/form/button…）；
  ② id/class 命中噪音词（comment/related/recommend/copyright/menu…）且文本 <600 字的块删掉（阈值防误删正文）；
  ③ 用"语义正文容器优先（article/main/.content/.TRS_Editor/#UCAP-CONTENT…）→ 否则按 `文本量×(1-链接密度)` 打分取最高"
     定位正文（链接密度低=像正文，高=像导航列表）；④ 标题优先 `og:title`/`twitter:title` → `<h1>` → `<title>`（去掉 `_站点名` 后缀）。
- `kb.py` 新增 `looks_like_nav_page(text)`：抽出来的"正文"若没有一行像句子（长度≥40 或含句读），判定为首页/列表页。
- `app.py` `_crawl_to_kb`：入库前调用 `looks_like_nav_page`，命中就报错
  "抓到的内容像是网站首页/栏目列表（全是标题、没有正文），请粘贴具体文章的详情页地址"，不再静悄悄入库垃圾。

**验证**（本地确定性 fixture 测试，内置 HTML，不依赖外网）：
- 门户首页样本 → 抽出 65 字全是标题；`looks_like_nav_page=True`（会被后端拦截）。
- 文章详情页样本 → 标题正确取到 `og:title`（非带 `_某智造网` 后缀的 title）；正文抽到；
  导航/相关推荐/网友评论/版权"均未误入"（断言 False）；`looks_like_nav_page=False`（正常放行）。
- `python -m py_compile kb.py app.py` 通过。

**部署状态（重要）**：本轮 + 知识库整套（`kb.py`、`app.py` 的 KB 路由、`AdminKB/DocPreview/KnowledgeQA` 等）
目前**只在本地 F 盘，尚未部署到阿里云**——服务器仍跑旧的 308 行 `app.py`（没有知识库）。
上线需要：本地 `npx vite build`（前端）→ 上传 `dist/` + `kb.py` + `app.py` → 镜像装 `faiss-cpu / beautifulsoup4 / pypdf` →
`.env` 配 `DASHSCOPE_API_KEY` → `docker compose up -d --build`。建议先在 PyCharm 本地跑通再部署。


---

## 十二、第九轮：RAG 模块拆分（单文件 kb.py → rag/ 可插拔包）

**需求来源**：老板问「智能制造源码有没有用工厂模式」+「把 rag 代码拆一下，不要一个 kb.py 就是一整个模块」。
核查结论：智能制造源码（`app.py` + 旧 `kb.py`）**没用工厂/策略模式**，旧 `kb.py` 是一个巨型 `KnowledgeStore` 类
把存储、切块、嵌入、检索、生成、采集、友链全包在一起，切块只有单一 `split_text`、检索只有纯向量，加新策略就得改主流程。

**方法论**：先用 disciplined-engineering 对齐需求（复用边界 / 分块生效粒度 / 检索时机 / v1 范围 / 指标类型 / 裁判触发），
达成共识写进 `KB_RAG_REFACTOR_SPEC.md`；再用 TDD 红→绿实现纯逻辑；ponytail 保证不投机抽象（retriever/reranker 等
真实 seam 等到需要第二个实现时再建，本轮不预先塞空壳）。

**本轮做了什么（Slice 1：地基）**：
- 新建 `rag/` 包，把旧 `kb.py` 按职责拆开：
  - `rag/config.py` 配置与默认策略；`rag/embedding.py` 百炼请求+嵌入；`rag/llm.py` 生成；
  - `rag/ingest.py` 网页/文档解析（`fetch_url_text`/`looks_like_nav_page`/`extract_pdf_text` 原样搬来）；
  - `rag/store.py` = `KnowledgeStore`（旧逻辑，仅两处结构变化：切块走 chunker、嵌入/生成改为 import）。
- 引入「注册表（轻量工厂）」：`rag/registry.py` 通用 `Registry`；
  `rag/chunkers/` 下 `base.py`(接口+CHUNKERS 注册表) + `fixed.py`(FixedChunker，等价旧 split_text) + `semantic.py`(段落语义分块)，
  `build_chunker(name, **opts)` 一个工厂函数搞定分块策略选择——**以后加分块策略 = 注册一个类，不动主流程**。
- `rag/fusion.py`：RRF 融合，纯函数、独立可测（混合检索在 Slice 2 接入，本轮先把地基与用例测好）。
- `kb.py` 改成**薄兼容层**：只做 `from rag.store import KnowledgeStore` 等再导出。→ **`app.py` 一行未改**，
  `import kb` 照旧可用（已 `py_compile` + 注入假依赖跑通整条 import 链验证）。

**测试（离线确定性，不碰网络/LLM/FAISS）**：`tests/test_rag_unit.py` 11 条断言全过——
S1 RRF（期望值按 1/(k+rank) 手算：b>a>c）；S2 固定窗口（空/短文/滑动计数 [0:100][80:180][160:250]/句读回缩不吞字）；
语义分块（短段合并/超长段回落固定窗口/短文单块）；注册表（names + 未知策略抛 KeyError）。
默认策略 `fixed` 且参数(600/80)与旧 `split_text` 一致 → **本轮问答行为零变化**。

**尚未做（留给后续切片，见 SPEC §六）**：Slice 2 检索层 retriever 抽象 + BM25/混合 + 提问时选检索方式；
Slice 3 入库逐文档选分块 + 全库重建；Slice 4 在线问答看板（拒绝率/各策略对比/未答清单/👍👎）；
Slice 5 离线 RAGAS-lite 手动评测 + 抽样裁判。

**依赖变化**：新增纯 Python 轻依赖 `rank_bm25`、`jieba`（Slice 2 才真正用到，届时补进 requirements）。
`faiss-cpu / beautifulsoup4 / pypdf` 沿用。

**部署状态**：仍未上线阿里云，全程本地 F 盘 + PyCharm 验证。本轮属纯结构重构，风险低；
建议老板在 PyCharm 里跑一遍现有问答确认无回归后，再继续 Slice 2。

---

## 十三、第十轮：检索层可插拔（向量 / BM25 / 混合 + 提问时选检索方式）

**目标（Slice 2）**：把「检索」从旧 kb 里写死的纯向量，抽成和分块一样的可插拔策略，
让管理员**提问时**就能在向量 / BM25 / 混合之间切换对比，且切换是秒级的（不重跑 embedding、不重建索引）。

**本轮做了什么**：
- 新建 `rag/retrievers/` 子包，沿用 Slice 1 的注册表模式：
  - `base.py`：`Retriever` 接口 + `RETRIEVERS` 注册表；
  - `vector.py`：`VectorRetriever`，把原 `_vector_rank_locked`（FAISS 相似度）包成一个策略；
  - `bm25.py`：`BM25Retriever`，用 `jieba` 分词 + `rank_bm25.BM25Okapi` 建关键词索引；
  - `hybrid.py`：`HybridRetriever`，向量与 BM25 各取 top_n×2 召回，再用 Slice 1 的 `reciprocal_rank_fusion`（k=60）融合排名；
  - `__init__.py`：`build_retriever(name, *, vec_search, bm25, k)` 工厂，**加一种检索 = 注册一个类 + 工厂加一个分支，主流程 store 不动**。
- `rag/store.py` 接入：
  - 新增 BM25 缓存 `_bm25_cache / _bm25_dirty`，文档增删改时置脏，下次检索懒重建（避免每次问答都重算全库 BM25）；
  - `_vector_rank_locked`（拆出的纯向量排名）、`_get_bm25_locked`（建/取 BM25 缓存，**缺 jieba/rank_bm25 或建索引失败时打日志并降级为纯向量，不抛错**）；
  - `search(query, top_k, retrieval=None)` 按名选策略，命中项带 `retrieval` 标注实际生效策略；`ask` 同步透传并把生效策略回给调用方。
  - 默认策略 `hybrid`（`config.DEFAULT_RETRIEVAL`，可用环境变量 `KB_RETRIEVAL` 覆盖）。
- `app.py` `/api/kb/ask`：接收可选 `retrieval` 入参，**在信任边界按注册表白名单校验**（非法值退回默认，防注入未知策略名）；
  `kb.py` 薄兼容层再导出 `RETRIEVAL_OPTIONS / DEFAULT_RETRIEVAL` 供前台下拉与校验取用。**`app.py` 其余路由零改**。

**测试（离线确定性）**：
- `tests/test_rag_unit.py` 仍 11/11（回归不受影响）。
- 新增 `tests/test_rag_retrieval.py` 9/9：BM25 关键词命中（"茅台 营业收入"→茅台、"研发费用"→宁德、分数降序、无匹配返回空、遵守 top_k）；
  混合 RRF（用假向量+假BM25手算融合序 a>c>b>d、两路并集、top_k 截断）；检索注册表 names。
- 端到端集成（注入假 faiss/bs4 + 假零向量嵌入绕开联网）：`search(...,retrieval="bm25")` 与 `retrieval="hybrid"`
  均命中正确文档且 `retrieval` 标注正确；**FAISS 索引为空时 hybrid 自动只走 BM25、不报错**（降级链路验证通过）。

**踩坑**：
- `KB_RAG` 早期把检索写死在 `KnowledgeStore.search` 里；本轮把「选哪个策略」和「策略怎么算」分离——store 只管装配原料（向量排名函数、BM25 实例），
  retriever 只管排名，便于单测里塞假原料、也便于以后加 rerank。
- 验证时发现 2 篇文档的小语料下 BM25 分数恒为 0——这是 `rank_bm25` 的 idf 在极小语料上的固有退化（词只出现在半数文档时 idf=0），**非代码 bug**；
  换成 4 篇正常语料分数即恢复，真实测试用例即用 4 篇。

**依赖变化**：`rank_bm25`、`jieba` 本轮正式启用，需补进 `requirements`（部署时容器内 `pip install`）。

**部署状态**：仍未上线阿里云。KB 整个功能（含这两轮重构）只活在本地 F 盘，服务器仍是旧的、不含知识库问答的 `app.py`。
建议老板在 PyCharm 跑通问答 + 后台切检索方式无异常后再继续；前端「后台下拉选检索方式」属 Slice 2 收尾，需 `npx vite build`，下一步再定。

---

## 十四、第十一轮：后台鉴权收敛成装饰器（去重复样板）

**缘起**：排查「前后端本身有没有用工厂模式」时发现——工厂/注册表在这个项目里其实没有用武之地
（后端 25 个路由各做各的事、前端是数据驱动 React，都不是"同一类事情的多路变体"，硬套反而违反 YAGNI）。
但确实有一处**纯重复样板**：15 个后台路由里每个都手写了两行一模一样的
`if not verify_token(...): return 401`。这不是工厂模式问题，是 DRY 问题，正解是**装饰器**。

**本轮做了什么**：
- `app.py` 新增 `require_admin(fn)` 视图装饰器（内含 `functools.wraps`，保留原函数名，
  否则 Flask 会把所有 endpoint 塌成 `wrapper` 而互相冲突）。
- 把 15 个 `@app.route` 后台路由的鉴权样板统一换成 `@app.route(...)` 下一行的 `@require_admin`。
  路由函数体逻辑、返回结构、状态码**一字未改**，只是删掉了重复的两行守卫。
- 公开路由（`/api/kb/stats`、`/api/links`、`/api/kb/ask`、`/api/kb/upload`）与登录 `/api/admin/login`
  本就不该鉴权，保持不变。

**验证**：`py_compile` 通过；用 Flask `test_client` 冒烟——无 token 访问 4 个后台路由均 401、
带合法 token 放行（200）、公开 `/api/kb/stats` 不受影响、`url_map` 里 25 个 endpoint 名字正常无塌陷。行为与改前完全一致。

**教训（写进 skill）**：抽东西前先分清「这是重复分支该上注册表/策略」还是「这只是重复样板该上装饰器/函数」。
别把工厂模式当万金油——**没有"多态变体"就不要建抽象基类/注册表**，普通去重（鉴权、日志、限流、事务）用装饰器或工具函数更轻更准。

---

## 十五、第十二轮：逐文档选分块 + 重建（Slice 3，D2 落地）

**目标**：让管理员**入库时逐篇选分块方式**（固定窗口 / 语义），策略随文档记录；并提供**单篇重建**（换策略重切重嵌）
和**全库重建**（按各篇自己的策略整体重切重嵌）——这正是把 Slice 1 的 chunker 抽象用起来的地方。

**关键设计发现（先想清楚再动手）**：要「换策略重新切块」，就必须留着**原始全文**。
现有 `kb_chunks.json` 只存切好的块，而 fixed 分块带 80 字重叠，把块拼回去是**有损**的（重叠区会重复、分隔符丢失）。
→ 因此新增一份 `kb_raw.json`（doc_id → 原始全文），入库时写、删除时清。这是重建的前提，不先想透这点会做出个拼不回去的重建。

**本轮做了什么（后端）**：
- `rag/store.py`：
  - `add_text` 记录 `self.raw[doc_id]=全文` 并落盘；`delete` 同步清 raw；
  - 新增 `rebuild_doc(doc_id, chunking=None)`：清旧块+旧向量 → 按新（或沿用原）策略重切 → approved 的重新嵌入。
    **历史无原文的老文档**只能原样重嵌入、拒绝换策略（抛友好提示：请重新上传/采集），不硬拼残缺文本；
  - 新增 `rebuild_all()`：逐篇按各自记录策略重切、从零重建 FAISS 索引，索引向量数 = 所有 approved 篇的块数之和（pending 不进索引）；
  - 抽了两个共用小函数 `_new_chunk_ids`（分配自增块 id）、`_rechunk_locked`（切块+更新元数据），
    让 add_text / rebuild_doc / rebuild_all 复用同一套「分配 id 写块」逻辑，不再各写一遍重复循环。
- `kb.py` 兼容层再导出 `CHUNKING_OPTIONS / DEFAULT_CHUNKING`（取自 CHUNKERS 注册表，单一事实来源）。
- `app.py`：
  - `GET /api/admin/kb/options`：一次返回分块 + 检索的可选项与默认值，**前端下拉框改成读这个接口，不再硬编码策略名**；
  - `POST /api/admin/kb/rebuild`（全库）与 `POST /api/admin/kb/docs/<id>/rebuild`（单篇，body 可选 `chunking`）；
  - `/api/admin/kb/crawl` 采集时也可带 `chunking`；`_crawl_to_kb` 相应加参数透传；
  - 抽 `_clean_choice(raw, options)` 小工具：可选入参「空/非法→退回默认、合法→原样」，
    retrieval 与 chunking 两处共用（又是一处该抽函数、不该抽工厂的样板去重）。
  - 默认全局 `DEFAULT_CHUNKING` 仍为 `fixed`（公开上传零回归）；管理员在后台按需选，语义分块作为可选项。

**测试与验证**：
- 新增 `tests/test_rag_rebuild.py` 6/6（注入假 faiss + 假嵌入，纯离线）：入库记录原文、单篇换策略重切且块 id 全重分配、
  未知策略抛 KeyError、老文档缺原文拒绝换策略、全库重建索引向量数=approved 块数总和、老文档块被保留。
- 回归：`test_rag_unit.py` 11/11、`test_rag_retrieval.py` 9/9 仍全过。
- 端点冒烟（Flask test_client，临时库不碰真实 data/）：options 返回 fixed/semantic + vector/bm25/hybrid；
  一篇 fixed(2块) 换 semantic 重建→1 块且 `re_sharded=True`；全库重建 vectors 与 approved 块数一致；非法 chunking 退回默认不报错；未带 token 一律 401。

**前端收尾（Slice 2+3 合并，一轮做完）**：后台 UI 一次补齐并只 `npm run build` 一次——
- `src/AdminKB.jsx` 重写：进入页面先 `GET /api/admin/kb/options` 拉可选项，**分块 / 检索下拉全部数据驱动，不再硬编码策略名**；
- 「问答调试」面板：选检索方式（vector/bm25/hybrid）→ 调 `/api/kb/ask` → 显示答案 + 参考来源 + 「本次实际检索」标签（读接口回的 `retrieval`，验证退化是否生效）；
- 采集行加「分块方式」下拉（fixed/semantic），采集时随 body 带上 `chunking`；
- 文档表加「分块」列显示每篇记录的策略；每行加「换策略重建」下拉 + 「重建」按钮（单篇 `POST /docs/<id>/rebuild`），工具栏加「全库重建」按钮（`POST /rebuild`，二次确认提示会重花 embedding 额度）；
- 策略中文名在前端集中映射（`CHUNK_LABEL`/`RETR_LABEL`），未知 key 直接原样显示，容错。
- `src/style.css` 补 `.kb-debug*` / `.kb-tag` / `.kb-rebuild-select` / `.kb-crawl-row select` 等样式，全部复用既有 CSS 变量（surface-2/hairline/radius/ink/accent…），不引新色值。

**构建与验证**：`npm run build` 成功（39 模块），产物 `dist/assets/index-*.js` 已含新增串（`admin/kb/rebuild`、`换策略重建`、`问答调试`、`固定窗口`、`语义分块`）。
用假 faiss + 假 bs4 + 假嵌入起完整 Flask 栈冒烟：静态资源 200、`/api/kb/ask`（bm25 / 非法 retrieval）均 200、`options` 返回 `chunking:[fixed,semantic] retrieval:[vector,bm25,hybrid]` 及默认值。
> 注：Windows 本机 `.js` 的 MIME 注册成 `text/plain`（浏览器按内容仍可执行，Linux 部署为 `application/javascript`），冒烟只验状态码 + 产物字节数 + bundle 含新码，不因该 MIME 差异判失败。

**至此 Slice 1/2/3 全部完成（后端 + 前端 + 测试），无遗留。** 下一切片：Slice 4 在线问答看板（`telemetry.py` + 👍/👎 反馈接口 + 后台分析页）。

**部署状态**：仍未上阿里云；`kb_raw.json` 是新数据文件，部署时容器内 data 卷会自动生成，老库首次「全库重建」会把没原文的历史篇按原块保留。前端 `dist/` 为 gitignore 构建产物，未入库。

---

## 十六、第十三轮：在线问答看板（Slice 4，D5-a 落地，零 token）

**目标**：把真实问答流量记下来并聚合成看板，让管理员**不花额度**就能看到「问了多少、哪些答不上、哪种检索更稳、用户满不满意」，据此补知识库缺口或换策略（SPEC §3.3 US-20~24、§四 1–4、§五 Seam S4）。

**关键设计取舍**：
- **聚合写成纯函数** `summarize(records, days, now)`——不读盘、不碰网络/LLM，`now` 可注入，因此 Seam S4 能喂合成日志做确定性断言（拒绝率/命中率/各策略分组/未答清单计数/趋势铺桶/边界口径）。落盘与写反馈留给 `Telemetry` 类，另用临时目录小测覆盖「滚动上限丢最旧」「反馈写回」。
- **「相似度」诚实处理**：`top_score` 是**当前策略返回的首位原始分数**，vector≈余弦、bm25 无界、hybrid 是 RRF 融合值（量纲不同，跨策略不可直接比）。故看板只在**同一策略内**用平均分看趋势（UI 标成「平均最高分」且仅显示数值），顶部数字卡改用**策略无关**的指标：总问数 / 拒绝率 / 👍率 / 平均命中数。避免拿 0.016 和 0.8 摆一起误导。
- **遥测绝不能拖垮问答**：`store.ask` 里 `_log_ask` 用 try/except 包住，写失败只 warning，照常返回答案。遥测用独立文件 `kb_telemetry.json` + 自己的锁，和文档锁解耦；体量小（上限默认 5000 条），沿用项目既有「文件型 + 全量读改写」风格，不引 DB。
- **反馈用 ask_id 关联**：每次 `ask` 生成 `ask_id` 随答案返回；前台 👍/👎 打 `POST /api/kb/feedback{ask_id,rating}` 写回对应记录。反馈是公开接口（访客也能点），故限流 + 校验 rating 归一 + ask_id 必须存在（否则 404），同一条只记一次。

**本轮做了什么**：
- 后端：
  - 新增 `rag/telemetry.py`：`summarize` 纯聚合 + `Telemetry`（`record`/`set_feedback`/`aggregate`，滚动上限 `config.TELEM_MAX`）+ `normalize_question`（未答清单去重归一）。
  - `rag/config.py` 加 `TELEM_MAX`(5000)、`TELEM_TREND_DAYS`(30)（可 env 覆盖）；`kb.py` 兼容层再导出 `TELEM_TREND_DAYS`。
  - `rag/store.py`：`__init__` 建 `self.telemetry`；`ask()` 计时、取 top_score/命中数/是否拒答、生成 `ask_id`、落一条日志并回传 `ask_id`（两条返回路径都带）。
  - `app.py`：`POST /api/kb/feedback`（公开👍👎）、`GET /api/admin/kb/analytics?days=`（`@require_admin`，days 夹在 1–90）。
- 前端：
  - `src/KnowledgeQA.jsx`：答案下加 👍/👎，点一次记一次并回填 `feedback` 状态（已反馈显示「感谢你的反馈」）。
  - 新增 `src/AdminAnalytics.jsx`：顶部数字卡（带轻量 count-up 补间）、各策略并排 CSS 条形对比、问答量趋势（内联 SVG 折线+面积，近 7/14/30 天切换）、未命中问题清单（按频次降序表格）。**零图表库**（§四 决定：几根条用不上重库，且本机装库有坑）。
  - `src/main.jsx` 后台加「问答分析」标签页；`src/style.css` 补 `.qa-feedback*` 与 `.an-*`，全部复用既有设计令牌（surface/hairline/ink/accent/success/warning），不引新色值、暗色一致。
- `.gitignore` 加 `data/kb_telemetry.json`。

**测试与验证**：
- 新增 `tests/test_rag_telemetry.py` **10/10**（Seam S4，纯离线确定性）：总量与各率、窗口过滤与 7 天边界口径、按策略分组（含 avg_top_score 只算非空、up/down 计数）、未答清单归一化去重与频次降序、趋势铺满 N 天且日期升序、空输入安全、文件滚动丢最旧、set_feedback 命中/未命中。
- 回归：`test_rag_unit` 11/11、`test_rag_retrieval` 9/9、`test_rag_rebuild` 6/6 仍全过（合计 **36/36**）。
- 全栈冒烟（假 faiss/bs4/嵌入/LLM）：①store↔telemetry——ask 回传 `ask_id` 且落一条含全字段的记录、未命中记 `refused=True`/`top_score=None`、👍 写回、aggregate 反映 total/feedback_up/趋势 30 桶/未答计数；②端点——analytics 无 token 401、带 token 200 且 `days=14` 生效、feedback 未知 id 404 / 非法 rating 400 / 缺 id 400，且不写真实 data。
- `npm run build` 成功（40 模块，`dist/assets/index-*.js` 219.81 kB、css 48.03 kB），产物含新看板与反馈代码。

**至此 Slice 4 完成（后端+前端+测试），无遗留。** 下一切片：Slice 5 离线 RAGAS-lite 评测（内置小标准题集 + 手动「重跑评测」才花 token + 四指标横向对比 + 可选真实问答抽样裁判 + 后台评测卡 + Seam S5）。

**部署状态**：仍未上阿里云；`kb_telemetry.json` 为新数据文件，容器 data 卷自动生成。公开 `/api/kb/feedback` 与既有 `/api/kb/ask` 同属免鉴权前台接口，靠限流兜底。

---

## 十七、第十四轮：意图路由 + 多轮对话（Slice 5，老板临时改需求）

> **计划变更说明（务必留痕）**：SPEC §六 原定 Slice 5 是「离线 RAGAS-lite 评测」，且「多轮对话记忆」在 SPEC §三被明确列为**超出范围**。本轮老板拍板把 Slice 5 改成**意图路由 + 多轮对话**，RAGAS-lite 评测**顺延为 Slice 6**。多轮记忆从「超范围」改纳入本切片，属对已签功能清单的有意调整，已在此记录，非擅自扩范围。

**目标**：让知识库问答从「单轮死答」升级成——① 先判**意图**（行业知识 / 闲聊问候 / 明显跑题）分流处理；② 支持**多轮追问**，能听懂「那它呢」「还有呢」这类靠上下文的追问；③ 无登录前提下按访客隔离会话，并把上面这些自然接入 Slice 4 的遥测看板。

**关键设计取舍**：
- **意图识别走「规则」不走大模型**：`rag/intents/rules.py` 是纯函数（领域词命中→知识；短寒暄词→闲聊；跑题词→超范围；判不准→默认知识，宁可多答不误拒）。零 token、确定性、可单测，也符合老板「能不调模型就不调、省额度」的取向。`classify_intent / pick_retrieval / needs_rewrite / build_messages` 全可离线断言（Seam S5）。
- **三种意图用「注册表 + 策略类」**（和 Slice 1 分块、Slice 2 检索一个套路）：`rag/intents/` 子包，`base.py` 定义 `IntentHandler` 抽象 + `INTENTS` 注册表，`handlers.py` 注册 knowledge / smalltalk / offtopic 三个处理器，`store.ask` 只做「分类→取处理器→执行→落遥测」的分发。**知识问答分支的系统人设文案与 Slice 4 的旧 `ask` 一字不差**，保证单轮零回归。闲聊走轻量 LLM 友好回应（LLM 挂了降级固定话术），跑题直接给引导话术、**一次都不调模型**。
- **多轮记忆 = 前端带历史、后端保持无状态**：后端不存会话状态，每次请求由前端把 `history`（最近若干条 user/assistant）随 `question` 一起发来。好处：① 天然免登录、无需服务端会话存储；② **每个访客各看各的**——对话记录存在浏览器 `localStorage`（`kb_chats_v1`），换浏览器/清缓存即分开，不同访客互不可见，符合老板「没有注册登录也要每人历史不同」的诉求。
- **多会话侧栏（类 ChatGPT）**：前端 `KnowledgeQA.jsx` 重写成左侧会话列表 + 右侧对话区，可新建/切换/删除会话（删除带二次确认）；窄屏侧栏收成抽屉，用「☰ 会话」顶栏唤出。
- **上下文改写（追问补全）**：`needs_rewrite` 命中指代词或极短追问时，先用一次 `temperature=0` 的小 LLM 调用把追问改写成「不依赖上下文、能独立检索」的完整问题（`REWRITE_SYSTEM`），再拿改写后的句子去检索与作答；改写失败（无 Key / 异常）自动回退原问题，不阻断。`config.HISTORY_MAX`（默认 12，可 env 覆盖）统一裁剪历史长度。
- **遥测顺手记意图**：Slice 4 的 `summarize` 向后兼容——老记录没有 `intent` 字段一律归入 knowledge；`by_strategy` 只统计**真正走了检索**的问答，闲聊/跑题的 `retrieval=None` 被剔除，不污染各策略对比。看板新增 `intents` 三分类计数，`Telemetry` 记录新增 `intent / rewritten / turns` 三字段。

**本轮做了什么**：
- 后端：
  - 新增 `rag/intents/`（`__init__.py` 触发注册并再导出 `classify_intent/build_intent`；`rules.py` 纯规则；`base.py` 抽象+注册表；`handlers.py` 三处理器 + `_rewrite_query`）。
  - `rag/config.py` 加 `HISTORY_MAX`(12)。
  - `rag/store.py`：`ask()` 重写为**意图分发**（分类→`build_intent`→处理器→`_log_ask` 带 intent/rewritten/turns），新增 `_clean_history` 过滤/裁剪历史；返回体加 `intent`。
  - `rag/telemetry.py`：记录新增三字段；`summarize` 加 `intents` 分布、`by_strategy` 跳过非 KB 检索（向后兼容）。
  - `app.py`：`/api/kb/ask` 透传前端 `history`（非 list 视为 None）。`kb.py` 无需改（`ask` 签名向后兼容，多轮只是新增入参）。
- 前端：
  - `src/KnowledgeQA.jsx` 重写为**多会话侧栏**（`localStorage` 持久化、每轮携带 `history`、答案下显示**意图标签**、保留 Slice 4 的 👍/👎 与公开上传）。
  - `src/style.css` 补 `.qa-layout/.qa-sidebar/.qa-newchat/.qa-chat*/.qa-mobile-bar/.qa-sidebar-toggle/.qa-intent-tag` 及 ≤860px 抽屉响应式，全部复用既有设计令牌，暗色一致，未引新色值。

**测试与验证**：
- 新增 `tests/test_rag_intents.py` **15/15**（Seam S5，纯离线确定性）：三意图分类（含领域词优先压过寒暄、判不准默认知识、带历史追问归知识交改写）、精确型号/编号词偏好 bm25、`needs_rewrite` 三类判据、`build_messages` 顺序/角色/裁剪/空历史、`summarize` 意图分布 + 老记录缺字段归知识 + `by_strategy` 剔除非 KB 检索。
- 回归：`test_rag_unit` 11/11、`test_rag_retrieval` 9/9、`test_rag_rebuild` 6/6、`test_rag_telemetry` 10/10 仍全过（五文件合计 **51/51**）。
- 全栈冒烟（假 faiss/bs4/嵌入/LLM）28 项断言全绿：① 知识单轮——`intent=knowledge`、`answer` 来自 KB-LLM、有 sources、回传 `ask_id`；② 多轮追问——`needs_rewrite` 命中→`_rewrite_query` 恰调用一次→遥测 `rewritten=True/turns=2/intent=knowledge`；③ 闲聊——`intent=smalltalk`、`retrieval=None`、走轻量 LLM 一次；④ 跑题——`intent=offtopic`、返回引导话术、**全程零 LLM 调用**；⑤ 遥测 `intents` 三分类计数正确、`by_strategy` 无非 KB 键；⑥ `app.test_client()` POST `/api/kb/ask` 带 `history` → 200 且响应含 `intent/ask_id`。
- `npm run build` 成功（40 模块，`dist/assets/index-*.js` 222.12 kB、css 50.70 kB），产物已确认含多会话侧栏与意图标签新码。

**至此 Slice 5（意图路由 + 多轮对话，后端+前端+测试）完成，无遗留。** 下一切片：Slice 6 = 原 SPEC 的离线 RAGAS-lite 评测（内置小标准题集 + 手动「重跑评测」才花额度 + 四指标横向对比 + 可选真实问答抽样裁判 + 后台评测卡 + Seam S5 评测向）——**开工前先与老板确认**。

**部署状态**：仍未上阿里云。后端**无状态**，本切片不新增数据文件（会话状态只在访客浏览器 `localStorage`）；遥测多出的 `intent/rewritten/turns` 字段随 `kb_telemetry.json` 落盘，容器 data 卷自动生成，老记录无这些字段也能被 `summarize` 兼容处理。

---

## 十八、第十五轮：RAGAS-lite 离线评测（Slice 6，回到 SPEC 主线）

**目标**：把 SPEC §3.4 的 D5-b + D6 落地——管理员在后台点一下「重跑评测」，用一份内置的**小标准题集**跑一次问答 + 四段裁判 LLM 打分，看**忠实度 / 答案相关性 / 上下文精确率 / 上下文召回率**四个维度的均分，配合每次跑落盘的**当时策略快照**（chunking / retrieval / top_k / chat_model / judge_model …），实现"换策略前 vs 换策略后"的**量化横向对比**，弥补 Slice 4 在线看板只能看真实流量、看不到"标准答案命中率"的短板。

**关键设计取舍**：
- **不引 ragas 重依赖，自写四段裁判提示词**：SPEC §六 D5-b 明确"不引 ragas"，与 Slice 4 定"不引图表库"同源，避开本机装依赖踩坑。四段裁判各管一件事：忠实度看"回答有没有编造上下文以外的事实"、答案相关性看"切不切题"、上下文精确率看"检索到的段落里有多少是真有用"、上下文召回率看"标准答案要点被上下文覆盖多少"。每段独立调用一次 `chat(messages, temperature=0)` 让裁判返回"分数：X.XX"格式，`parse_score` 用两段正则（带中文标签优先 → 兜底抓任意浮点）抠出 0–1 数值并夹到区间。**18 题一轮 = 72 次 LLM 调用**，估算 2–3 元/次，只在手动点按钮时发生。
- **异步后台线程 + 状态轮询**：一次评测要跑 2–4 分钟，绝不能占用 HTTP 请求线程。`start()` 立刻返回 202 + 启动快照，评测在线程里跑，逐题更新模块级 `_STATE` 的 `current / current_qid / running / error / last_record_id`；前端每 3 秒轮 `GET /api/admin/kb/eval/status`。同模块级 `_LOCK` 保证**同一进程只允许一次评测在跑**，避免管理员手滑连点双倍烧额度。
- **对照组从主指标里剔除**：题集里 3 道 control 题（天气 / 写诗 / 世界杯）故意让 KB 答不出，用来**自检评测体系对失败模式是否敏感**。`summarize_items` 把 `overall` 只按 knowledge 题平均，`by_type.control` 单列；前端主卡片显示 knowledge 均分，横向条形对比图用粗条=knowledge / 细条=control 并排，control 分数越低说明裁判越严。
- **每次落盘带策略快照**：`strategy_snapshot()` 抓当前 config 的 chunking / retrieval / top_k / embed_dim / chunk_size / chunk_overlap / rrf_k / chat_model / judge_model / history_max 十项，作为评测记录的一部分写进 `data/kb_eval_results.json`。这样换 `KB_RETRIEVAL` 环境变量重启后跑一次，就能和上次直接对比"bm25 vs hybrid 谁的上下文召回率高"。
- **无 API Key 直接拒绝启动 + 前端按钮置灰**：`has_api_key()` 检环境变量，`start()` 抛 `RuntimeError`，`app.py` 路由翻成 **400**；`GET /api/admin/kb/eval/status` 一直可用（不需要 Key），前端首次挂载拿到 400 就把按钮 disable 并显示原因，符合 US-34。
- **裁判 LLM 挂掉不阻断整轮**：`judge_one` 内部 `try/except` 返回 `None`；`summarize_items._avg` 过滤 None 后取均值，全 None 时返回 None；`counts.skipped` 逐指标统计跳过数——这样单题某指标偶发网络问题不会毁掉整轮 2–3 元的评测。

**本轮做了什么**：
- 后端：
  - 新增 `rag/eval_questions.json`（题集数据，**随代码走版本控制**）：**18 题 = 15 knowledge + 3 control**，覆盖概念定义 / 方法路径 / 具体技术 / 对比概念 / KPI 计算 / 标准合规 / 型号精确词 / 经典理论 / 前沿应用共 9 类，题目和标准答案要点均为老板参与拟定（老板最初问要不要就 6 题、后要求扩到 18 题并补供应链 / 能耗）。
  - 新增 `rag/evaluate.py`：`load_questions`（含字段/类型/id 唯一性校验）→ `parse_score`（带中文标签优先 + 任意浮点兜底 + 越界夹到 [0,1]）→ `JUDGE_PROMPTS` 四段（各自说明评分维度 + 强制"分数：X.XX"结尾）→ `build_judge_messages` 固定四段结构（问题/参考要点/上下文/模型回答）→ `judge_one` 单次调用 → `run_one_question` 串起 `store.ask` + `store.search` 拿上下文 + 4 次裁判 → `summarize_items` 分 knowledge/control 聚合 → `EvalStore` 文件型滚动上限落盘（默认 20，env `KB_EVAL_MAX` 覆盖）→ `start / get_state / reset_state` 三件套管线程与状态。
  - `rag/config.py` 加 `EVAL_MAX_RESULTS`(20)、`EVAL_JUDGE_MODEL`（默认与 CHAT_MODEL 一致，可独立换更便宜的）、`EVAL_METRICS` 元组（前后端共享的四指标顺序，避免拼写漂移）。
  - `app.py` 新增三端点：`POST /api/admin/kb/eval/run`（202 启动 / 409 已在跑 / 400 无 Key）、`GET /api/admin/kb/eval/status`（轮询进度）、`GET /api/admin/kb/eval/results?limit=N`（读历史 + 四指标元数据 + 中文标签）。全部 `@require_admin` 装饰。
  - `.gitignore` 加 `data/kb_eval_results.json`（滚动历史数据，不进仓库）。
- 前端：
  - 新增 `src/AdminEval.jsx`：顶部四指标卡（带 count-up 补间 + 右上角 Δ 徽标显示与上次比较的绝对百分点差，`首次` / `↑x.x pt` / `↓x.x pt`），下方一行策略快照 chip 列出当次配置，主区"knowledge vs control"双条横向对比（粗渐变条=knowledge 均分、细灰条=control 均分），底部折叠表格"逐题分数明细"（control 行淡底 + 前置"对照"角标）。工具栏「▶ 重跑评测」+ 「刷新」，`running` 时按钮文案变"评测中…"并禁用；顶部一条进度条 + `当前 i/18 · 当前题目 qXX`。首次挂载并行拉 `/results` + `/status`，`running=true` 时起 3 秒轮询定时器。
  - `src/main.jsx` 加"评测"标签按钮 + `{activeTab === 'eval' && <AdminEval token={token} />}` 面板挂载。
  - `src/style.css` 补 `.ev-*`（panel / run-btn / progress / delta chip / snapshot chip / compare row / detail table / control-row），全部复用 Slice 4 已建的 `.an-*` 令牌，暗色一致，未引新色值。≤720px 响应式收窄 compare-row 列宽、隐藏 category 列。

**测试与验证**：
- 新增 `tests/test_rag_eval.py` **24/24**（Seam S5，纯离线确定性）：题集加载字段/类型/唯一性 + 文件缺失抛错、`parse_score` 中英文/带分数/越界/垃圾输入 5 类边界、`build_judge_messages` 结构与 metric 特定关键字、`JUDGE_PROMPTS` 与 `METRIC_LABELS` 覆盖四指标、`judge_one` 假 chat 正确解析 + 异常时返回 None、`strategy_snapshot` 十项齐全且与 config 同步、`run_one_question` 假 store + 桩 chat 串起完整链路并回填四分数、无命中场景不崩、`summarize_items` 主指标只算 knowledge / by_type 分开 / 单指标 None 计入 skipped / 空集合不炸、`EvalStore` append + 补 id/ts + 滚动上限 + latest、`has_api_key` 环境驱动、`start` 无 Key / 已 running 两种拒启动、`get_state` 字段齐全。
- 回归：`test_rag_unit` 11/11、`test_rag_retrieval` 9/9、`test_rag_rebuild` 6/6、`test_rag_telemetry` 10/10、`test_rag_intents` 15/15 仍全过（**六文件合计 75/75**）。
- 全栈冒烟 42 项断言全绿（假 faiss/bs4/嵌入/LLM）：① 无 Key 拒启动 + 状态未 running；② 设 Key + 桩 store + 假 chat 调 `start()` → 起真线程 → 30s 内跑完 18 题 → 状态 `current==total` / `finished_at` / `last_record_id` / `last_summary` 都齐；③ 落盘记录结构完整（id/ts/elapsed/strategy_snapshot/counts/overall/by_type/per_question 全在），counts 分布 15+3，overall 四指标都 == 0.83（假 chat 恒定分数），per_question 覆盖 q01–q18 且 q06 intent=offtopic；④ 触发滚动上限验证丢最旧；⑤ HTTP 层——无 token 401 / 缺 Key 400（错误原因回显）/ 带 Key 202 启动 / `/status` 轮询到完成 / `/results` 返回 metrics + 中文 labels + 完整 history + 最近一条含 overall 与 per_question。
- `npm run build` 成功（41 模块，`dist/assets/index-*.js` 229.84 kB、css 53.80 kB），产物已确认含新「评测」标签、`重跑评测` 按钮与相关 CSS 类。

**关于范围与后续**：SPEC §3.4 里的 US-33「对近期 N 条真实问答抽样裁判打分」按老板意愿**顺延为 Slice 7**——Slice 4 的在线看板已经通过 👍/👎 与拒绝率给了真实流量的反馈信号，再叠一层 LLM 打分边际价值不高且要多花额度。SPEC §三"超出范围"里"多轮对话记忆"一项在 Slice 5 已改纳入，本切片无新的越范围动作。

**至此 Slice 6（离线 RAGAS-lite 评测，后端 + 前端 + 测试）完成，无遗留。** 下一切片候选（**开工前先与老板确认**）：
- Slice 7：US-33 真实问答抽样裁判（勾选才跑，默认关）+ 从 `kb_telemetry.json` 挑最近知识问答喂给评测器打分并入看板；
- 或阿里云部署（前 6 个切片累积的 KB RAG 全功能一次性上线）；
- 或其他老板临时想加的需求。

**部署状态**：仍未上阿里云。`rag/eval_questions.json` 是题集**源码**，随代码部署，不进 gitignore；`data/kb_eval_results.json` 是运行时数据，容器 data 卷自动生成，滚动 20 条上限；无 `DASHSCOPE_API_KEY` 时评测端点走 400 分支，前端按钮置灰，与问答主流程无耦合，可正常上线。

---

## 十九、部署上线（前 6 个切片累积的 KB RAG 全功能一次性上阿里云）

**老板指令**：「你先部署进阿里云吧。」

**现状盘点（先只读探查，未动生产）**：`ai-manufacturing-zone` 早已作为 docker compose 项目常驻阿里云 ECS（`/data/projects/ai-manufacturing-zone`，宿主机 8804 端口，跑的是 8-29 的旧镜像、**只含单文件 `kb.py` 版 KB，没有本次重构的 rag/ 包**）。服务器采用 `source/` 打包约定：Dockerfile 里 `COPY source/app.py` 等，构建上下文根放 `Dockerfile + docker-compose.yml + source/`。`.env` 里 `DASHSCOPE_API_KEY` **已配置**（非空），embedding + 问答可直接用。`data/` 是服务器独有挂载卷，内含旧 KB 数据 8 篇文档 / 111 分块（`kb_docs/kb_chunks/kb_index.faiss/kb_meta`，但**无 `kb_raw.json`**——旧版单文件 kb.py 不存原文）。

**动手前先解决的两个关键风险**：

1. **本地 Dockerfile 过时且不匹配服务器约定**——旧 Dockerfile 只 COPY `source/{app.py,kb.py,dist}`，完全没有 `rag/` 包；而重构后的 `app.py` 依赖整条 `import kb → from rag...` 链，直接构建会得到一个 import 即崩的镜像。本地那份我改成了仓库根风格（`COPY app.py kb.py ./ && COPY rag/ ./rag/ && COPY dist/ ./dist/`），并补了 `.dockerignore`（排除 node_modules/.git/.venv/data，加速构建上下文）。但**服务器用的是 source/ 约定**，所以为保持这台机器的既有运维方式，交付包里的 Dockerfile 沿用 `source/` 前缀、只新增一行 `COPY source/rag/ ./rag/`。两套 Dockerfile 各有用途：仓库根那份给 clone/本地用，source/ 那份给这台服务器用。

2. **新代码能否读旧 KB 数据（最要命的一条）**——读 `rag/store.py` 确认 Slice 1 是**纯结构搬迁**（其 docstring 自陈"把旧 kb.py 的 KnowledgeStore 原样搬来"），schema 未变：所有新字段都用 `.get(...)` 带默认值读取，`kb_raw.json` 缺失时 `self.raw={}`（只影响"换分块策略重建"，不影响检索/问答），`kb_meta.next_id` 容错读取，`kb_docs/kb_chunks/kb_index.faiss` 格式与旧数据逐字段一致。**结论：旧 8 篇文档可原样加载，零迁移零丢失。**

**验证链（本地全程跑通后才碰生产）**：
- `npm run build` → dist 41 模块，含 Slice 5/6 前端；
- 本地 `docker build` 仓库根 Dockerfile → 起容器 → 前端 200、`/api/kb/ask`、评测三端点、无 Key 时评测 400、`require_admin` 的 `Authorization: Bearer` 鉴权 401/200 全部符合预期；
- 用 `source/` 约定的交付包**再本地 build 一次**，并把**服务器真实旧数据**拉到本地挂进容器 → `/api/admin/kb/docs` 返回 stats `{total:8, approved:8, chunks:111}`，8 篇标题中文正常、分块数逐篇吻合，`/api/admin/kb/options` 三种检索策略齐活——**向后兼容坐实**。

**生产部署（带回滚保障，一条脚本原子执行）**：
1. 上传 `project.tar.gz`（含 `source/`+新 Dockerfile+compose，**不含 .env、不含 data/**）；
2. 备份：`cp -a source source.bak-<ts>`、`tar czf data.bak-<ts>.tar.gz data`、`docker tag ...:latest ...:rollback-<ts>`（旧镜像留着随时回滚）；
3. `rm -rf source && tar xzf project.tar.gz` 覆盖新代码（含 rag/），`.env` 与 `data/` 均不受影响；
4. `docker compose up -d --build` 重建重启。

**上线后功能复验（真机）**：新容器 Up、镜像 459MB（比旧 392MB 大是因新增 rank_bm25/jieba + rag 包）、回滚镜像在；对外 `http://47.115.223.159:8804/` HTTP 200，未登录访问后台评测端点 401。`/api/kb/ask "什么是数字孪生"` → `intent=knowledge`、`retrieval=hybrid`（**BM25+向量混合检索真跑通**）、返回 3 条资料 + 基于 KB 原文的实质回答；`"你好"` → `intent=smalltalk` 人设话术；无素材问题 → 诚实"知识库暂无"拒答；评测 `status`/`results`/`analytics` 全 200。**评测（Slice 6）未在服务器主动触发**——按 SPEC「手动重跑才花额度」，留给老板在后台点「重跑评测」再产生真实四指标数据。

**遗留 / 已知点**：
- 服务器 `SECRET_KEY` 仍是模板值 `change-me-in-production`、管理员仍 `admin/admin123`——上线前就该改，本次按老板"先部署"未擅改，**建议尽快改**（改了要重启容器，token 会失效需重登）；
- 旧数据无 `kb_raw.json`：这 8 篇只能原样重嵌，不能换分块策略重建；要换策略得重新采集/上传（这是历史数据固有限制，非本次引入）；
- Flask 仍是开发服务器直跑（compose 里 `python app.py`），这台机器沿用已久，非本切片范畴，若要更稳可换 gunicorn。

**至此：6 个切片的 KB RAG 全功能（重构 + 混合检索 + 逐文档分块重建 + 问答看板 + 意图路由多轮对话 + 离线评测）已一次性上线阿里云，旧库数据完整保留、混合检索与问答在生产环境验证通过。**

---

## 二十、两件安全小事 + PRD 生成器 MVP（方向由老板微信对话决定）

**先做的两件安全小事**（上线遗留项）：把服务器 `.env` 的 `SECRET_KEY` 换成随机 64 位十六进制、`ADMIN_PASSWORD` 换成强随机口令；只改这两行、保住 `DASHSCOPE_API_KEY`、`.env` 先备份（`.env.bak-<ts>`）、`docker compose up -d` 重建生效。验证：旧密码登录 401、新密码 200、改 secret 后旧 token 一并失效（401）、后台接口正常。

**方向调整**：本来按原 SPEC 下一步该做 Slice 7（US-33 真实问答抽样裁判）。但老板在微信里把真实目的讲清楚了——不是把 RAG 做精，而是**"用 AI 帮智能制造行业客户做智能体平台转型、促成合作"**，他最兴奋的功能是"输入公司+业务介绍 → AI 直接产出面向该客户的《AI 智能体平台功能需求 PRD》"，且要**引导模式**（客户不懂先给草稿+澄清问题）和**规范化模式**（把客户原始需求整理成规范 PRD）两种。据此我停下来先跟老板方向对齐（写了 `PRD_GENERATOR_SPEC.md`），确认后再动手，**没有**照原计划去做低价值的 Slice 7。

**这个切片做了什么（PRD 生成器 MVP）**：
- 后端 `rag/prd.py`：`clean_input`（校验+截断）、`build_system_prompt(mode)`（角色=智能制造数字化转型顾问+AI 智能体平台产品专家，强约束 11 段 PRD 骨架，按模式切换引导/规范化指令）、`format_kb_context`（知识库命中拼"行业参考"）、`build_prd_messages`、`generate_prd`（先 `store.search` 做行业接地→组提示词→`chat`）。
- `rag/config.py` 新增 PRD_* 常量（模型/top_k/温度/各字段长度上限）。
- `app.py` 新增 `POST /api/admin/prd/generate`：`@require_admin` + 限流 6 次/分 + 无 Key 400 + 校验失败 400 + LLM 失败 502。
- 前端 `src/AdminPRD.jsx`：后台新增"PRD 生成"页签。表单（公司/行业/业务/模式二选一/规范化时贴原始需求）+ loading（LLM 约 15–40s）+ 结果区。**自带一个轻量 Markdown 渲染器**（标题/粗体/行内码/有序无序列表/表格/分隔线），不引第三方库；支持复制全文、下载 `.md`；顶部显示是否接地、命中数、模式、模型、参考来源。
- `style.css` 加 `.prd-*` 一套样式，沿用现有暗色主题变量。

**设计取舍**：
- **复用而非新起**：直接用现有 `rag.llm.chat` + `KnowledgeStore.search`，零新依赖，与已上线的 RAG 栈同构。
- **行业接地但可降级**：生成前检索知识库注入"行业参考与案例"，呼应老板"know-how 专家"诉求；空库/检索异常自动降级为不接地，不阻断生成（现在知识库还比较空，等老板补进行业报告/论文后产出会更专业）。
- **两模式一套骨架**：引导/规范化共用 11 段 PRD 模板，只在系统提示词里切换指令 + 规范化模式多传"客户原始需求"，维护面小。
- **放后台不上公开**：MVP 先做成团队内部售前工具（复用管理员鉴权、控额度）；公开获客落地页（免登录+限次+留资）留作后续增强。
- **输出必须人工复核**：提示词与文档信息里都写明"AI 生成需人工复核"，不假装 PRD 可直接交付。

**验证**：单测 `tests/test_prd.py` 43/43 绿；全量回归 7 文件 118 项全绿；`npm run build` 42 模块通过；端点冒烟 `smoke_prd.py` 13/13 绿（假 chat+假 search，覆盖 401/200/grounded/normalize 校验/无 Key 400/chat 异常 502）。

**本切片未上生产**（等老板在本地看过方向对不对再决定何时上线，与既定"先本地验证再上线"一致）。

**下一切片候选（开工前先对齐）**：
- 把 PRD 生成器**上阿里云**（本切片代码 + 新端点 + 前端）；
- **界面整体美化**（老板嫌"看起来简单"，用 beautiful-pages 规范重做门户/知识库/问答/后台观感）；
- **案例库**（老板提到"包括我们的一些案例"，做可维护的案例展示，并喂给 PRD 生成器当参考）；
- 原 SPEC 的 Slice 7（抽样裁判）——优先级已低于上面几项。

---

## 二十一、PRD 生成器上线阿里云（含一处读超时踩坑修复）

**上线动作**：老板点头"先上线 PRD 生成器"后，按既定 `source/` 打包约定部署——本地重建前端 dist（42 模块，确认已含 PRD 页签与 `.prd-*` 样式）→ 组 `project.tar.gz`（`Dockerfile`(source 风格)+`docker-compose.yml`+`source/`(app.py/kb.py/rag 含 prd.py/dist)，**不含** `.env`/`data`）→ paramiko 上传（md5 双端一致 `d9b9b75…`）→ 备份（`cp -a source source.bak-<ts>`、`tar czf data.bak-<ts>.tar.gz data`、`docker tag …:rollback-<ts>`）→ `rm -rf source; tar xzf` 解包 → `docker compose up -d --build` 重建镜像并滚动重启。`.env` 里上一切片改好的 `SECRET_KEY`/`ADMIN_PASSWORD`/`DASHSCOPE_API_KEY` 原样保留、未被动到。

**踩到一个坑（真机验证才发现，单测/冒烟都测不出）**：接口连通性、鉴权、KB 8 篇向后兼容全绿，但"用真实 Key 跑一次真实生成"时连续两次 HTTP 500，报 `dashscope… Read timed out (read timeout=60)`。定位：`rag/embedding._dashscope` 默认读超时 60s，而 KB 问答返回短、60s 够用；PRD 要一次生成整份 11 段中文长文（实测约 6900 字），非流式要等全文吐完才返回，60s 顶不住。**这是运行时/网络侧才暴露的问题**，本地用假 chat 的单测和冒烟自然全绿——记一笔教训：涉及真实 LLM 长输出的功能，上线前最好真机点一次。

**修法（小、可配、向后兼容）**：`chat()` 增加 `timeout` 参数并透传给 `_dashscope`；`config` 新增 `PRD_TIMEOUT`（env `KB_PRD_TIMEOUT` 可覆盖，默认 120）；`generate_prd` 用 `PRD_TIMEOUT` 调 chat。只影响 PRD 长生成，KB 问答仍走 60s 默认不动。补 1 条"超时透传"单测（PRD 单测 44 全绿，全量回归 99 项绿）。三文件 targeted 同步到服务器 `source/rag/` 后重建镜像、重启，再跑真实生成即通过。

**真机验收（阿里云 47.115.223.159:8804）**：
- 未带 token 调 `/api/admin/prd/generate` → 401；登录 → 32 位 token；
- `/api/admin/kb/docs` → 旧 8 篇照常列出（新代码向后兼容再次确认）；
- **真实接地生成（引导模式）**：`grounded=True`、`hits=4`、`model=qwen-plus`、正文 6900 字、恰好 11 个 `##` 段（文档信息→客户背景→转型目标→目标用户→智能体功能清单→平台功能→非功能→私有化技术架构建议→分三期≤20 周路线图→行业参考与案例→待客户确认问题清单），并带"AI 生成需人工复核"字样。
- 回滚网兜底：本轮回滚镜像 `ai-manufacturing-zone-app:rollback-20260831-<ts>` + `source.bak-*` + `data.bak-*` 均在。

**下一步**：PRD 生成器已在生产可用。接下来按老板优先级推进**界面整体美化**（老板嫌"看起来简单"），并把老板提到的一些案例沉淀进知识库当 PRD 生成的行业参考素材。开工前再跟老板对齐范围。

---

## 二十二、外观配置加「恢复默认」按钮（老板把外观调坏了，一键救急）

**起因**：老板在后台"外观配置"里把画布背景色调成了 `#c8c8df`（浅色），但站点是暗色文字主题，结果整站文字糊成一片、等于"改坏了"。需要给后台加一个"恢复默认"入口，避免以后再改坏没法自救。

**做法（小、单一真源、非破坏）**：
- 后端把内置默认抽成 `DEFAULT_CONFIG`（`{title:智能制造专区, accent:#3b82f6, canvas:#0b0b0f}`），`get_config()` 兜底改用它——以后默认值只有一处。
- 新增 `POST /api/admin/config/reset`（`@require_admin`）：把默认值写回 `config.json` 并返回（是**覆盖写**不是删文件，保持文件合法、无破坏性删除）。
- 前端 `AdminPanel` 加 `resetConfig`：二次确认 → 调 reset → 用返回值刷新表单 → `onChange()` 触发重取 `/api/config` 让 `useEffect` 把 CSS 变量重新落回默认 → 在"外观配置"页签"保存"旁加了 `.btn-ghost`「恢复默认」按钮 + 一句救急提示文案。

**验证**：本地冒烟 `smoke_config_reset.py` 7/7 绿（未授权 401、登录、先写坏配置、reset 返回内置默认、`GET /api/config` 随之变默认）；`npm run build` 42 模块通过。上线走 targeted 同步（`app.py` + 重建的 `dist/`）→ 备份回滚镜像 `rollback-cfgreset-*` → `docker compose up -d --build`。真机验收：未带 token 调 reset 401；reset 前线上 config 是 `canvas:#c8c8df`（就是被调坏的那个），reset 后回到 `#0b0b0f`，**生产外观当场修好**。

**留痕**：老板改坏前的值是 `{title:智能制造专区, accent:#3b82f6, canvas:#c8c8df}`，仅背景色一项偏离默认，已记录，若确有需要可再单独调。

---

## 二十三、日夜间主题切换（默认浅色）+ 外观配置输入校验

**需求**：老板要"右上角一个太阳/月亮按钮，一键切换白天/夜晚"。太阳=整站白底，月亮=当前暗色页；默认进**浅色**（老板拍板"以后主打对外展示，白天档更耐看"）。顺带把上次「外观调坏」的隐患一并堵掉——外观表单加输入校验。

**技术选型（一次定生死，别走岔）**：
- **不用 `prefers-color-scheme`**，直接 CSS 自定义属性 + `<html data-theme="dark">` 属性选择器覆盖。理由：要显式按钮切换，且要**覆盖管理员自定义的 `canvas` 配置**——媒体查询做不到；用 `data-theme` 属性最直观，SSR 也能同套机制。
- **默认浅色**意味着要**重设计一整套浅色调色板**，不能沿用暗色色板倒一倒。走 `beautiful-pages` skill 的"风格 A 明亮白底"规范：`--canvas:#ffffff`、`--surface-1:#f7f7f8`、`--surface-2:#f1f1f3`、`--surface-3:#e7e7ea`、`--ink:#18181b`、`--body:#3f3f46`、`--muted:#71717a`、`--hairline:rgba(0,0,0,.09)`、`--accent:#2563eb`。暗色档保留原来那套值不动，只是搬到 `:root[data-theme="dark"]`。
- **新增四个语义令牌**方便后续复用：`--nav-bg`（导航条半透明背景）、`--panel-fill`（浅/中面板底 3%）、`--panel-fill-2`（hover 面板底 6%）、`--overlay`（模态遮罩）。之前散落在 CSS 里的 `rgba(255,255,255,0.0X)` 白透明"玻璃面板"在浅色下等于**隐形**，全都要 token 化。
- **管理员 `canvas` 配置只在暗色档生效**——浅色档坚持 CSS 默认 `#ffffff`。这样以后老板即便又给 `canvas` 填了个 `#c8c8df`，也只影响他自己后台预览的暗色页，白天档不会糊。`accent` 两档都覆盖。

**改了哪些文件**（一次 commit `2afbf26`）：
- `src/style.css`：把原来一个 `:root` 拆成 `:root`（浅色默认）+ `:root[data-theme="dark"]`（暗色覆盖）；`body` 加 `transition: background-color .25s ease, color .25s ease` 让切换有过渡不硬跳；`.navbar` 背景从写死的 `rgba(11,11,15,.85)` → `var(--nav-bg)`；`.qa-answer-content code` 内联码背景 `rgba(255,255,255,.08)` → `var(--panel-fill-2)`；PRD 表格斑马行 `rgba(255,255,255,.02)` → `var(--panel-fill)`。
- `src/architecture.css`：`.arch-section` 顶部渐变原本写死暗色（`#06080d→#0b0f1a→#0d1117`），改成"浅色渐变 `#fff→#fafafa→#f4f4f5` 做默认 + `:root[data-theme=dark] .arch-section` 覆盖回原暗色"；侧边栏 `#12121a` → `var(--surface-1)`；遮罩 `rgba(0,0,0,.5)` → `var(--overlay)`；一共 15 处 `rgba(255,255,255,0.02~0.12)` 白透明面板/边框（`.arch-org-leaf`、`.arch-pos-tag`、`.arch-dept-header`、`.arch-scenario-box`、`.arch-coord-item`、`.arch-tech-item`（含 hover）、`.arch-dataflow-step`、`.arch-sidebar-close`（含 hover）、`.arch-cap-tag`、`.arch-sidebar-related`、`.arch-sidebar-related-item`（含 hover）、`.arch-metric`、`.arch-flow-step`）全部映射到 `--panel-fill` / `--panel-fill-2` / `--hairline` / `--hairline-strong`；`grep` 复核确认无残留白透明或写死的暗色 hex。
- `src/main.jsx`：
  1. 模块顶层加同步初始化——`localStorage.getItem('mz_theme')` 立刻写到 `document.documentElement` 的 `data-theme` 属性，**在 React 挂载前**执行，避免首帧闪一下"错的主题"（FOUC）。
  2. `App` 组件加 `theme` state（初值从 `<html data-theme>` 读，兜底 `'light'`）；一个 `useEffect` 每次 `theme` 变化时同步属性 + 写 localStorage；`toggleTheme` 切换。
  3. 图标 `ICONS.sun` / `ICONS.moon` 加进现有 SVG 集，导航右侧新增 `.btn.btn-ghost.btn-sm.theme-toggle` 按钮，`aria-label` + `title` 都写了。当前是暗色就显示太阳（点击切浅色），当前是浅色就显示月亮（点击切暗色）。
  4. 原本 `useEffect` 里 `config.canvas` 无脑写 CSS 变量的逻辑，改成**只在 `theme === 'dark'` 时**才 `setProperty('--canvas', config.canvas)`；浅色时反过来 `removeProperty('--canvas')` 让 CSS 默认 `#ffffff` 生效。`config.accent` 两档都覆盖不变。effect 依赖数组加进 `theme`，切档时会自动重跑清理。
  5. `saveConfig`（后台"外观配置"保存）前加校验：`title` 非空；`accent` / `canvas` 若非空必须是 `#rgb` 或 `#rrggbb`，正则 `^#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$`。不合规 `alert` 中文提示 + 阻断请求，防止再出现"提交 `#c8c8df` 洗白整站"。

**踩过的坑**：
- **白色透明在浅色主题下"看不见"**——不是 bug，是设计。原来暗色下 `rgba(255,255,255,0.04)` 是"微微亮一点的浮层"，翻到浅色主题下变成"几乎透明的白"叠在白底上，什么都看不见。**必须 token 化**：把 0.02~0.05 归到 `--panel-fill`（浅色档=`rgba(0,0,0,.035)`），0.06~0.12 归到 `--panel-fill-2`（浅色档=`rgba(0,0,0,.06)`）。这样两套主题下"轻微浮层 / 强浮层"两级都有可视对比。
- **侧边栏关闭按钮 hover 视觉降级**：原本 base 0.06 → hover 0.12，两级都在 `--panel-fill-2` 会没差别。把 hover 改到 `--hairline-strong`（浅色档=`rgba(0,0,0,.16)`、暗色档=`rgba(255,255,255,.14)`）保留对比。
- **默认浅色 = 要重设计浅色调色板**，不是"把暗色倒过来"。文字色不能纯 `#000`（对比过头、显廉价），面板色不能用纯白叠纯白，hairline 用 `rgba(0,0,0,.09)` 而不是纯灰 `#ddd`——参考 beautiful-pages 里 Linear/Vercel/Notion 的做法。

**构建 & 上线**：`npm run build` 42 模块过，产出 `dist/assets/index-ZAZcovoc.css`（58.87 kB / gzip 10.78 kB）、`index-HxQmxCcY.js`（238.76 kB / gzip 82.64 kB）。**只前端改动**（后端 `app.py` 未动），走 targeted 同步：`dist_theme.tgz`（91KB）sftp 上传 `/tmp` → 服务器 `cp -a source/dist source/dist.bak-<ts>`（324K）→ `rm -rf source/dist; tar xzf /tmp/dist_theme.tgz -C source` → `docker compose up -d --build`。镜像重建，容器 `Recreate → Started`，`Up 3 seconds`；首页 HTTP 200 size=652。

**真机验收**：
- 首页引用的资源哈希 `index-ZAZcovoc.css` / `index-HxQmxCcY.js` 与本地构建一致（部署没漏）；
- `curl` 拉线上 CSS grep 到 `data-theme=dark]{--canvas:#0b0b0f;--surface-1:#121218;…}` **和** `data-theme=dark] .arch-section{background:linear-gradient(180deg,#06080d,#0b0f1a 40%,#0d1117)}` 双主题块都在；
- `curl` 拉线上 JS grep 到 `mz_theme` / `theme-toggle` / `data-theme` 三处关键字都在（切换逻辑打包成功）；
- 用户在浏览器目视确认"浅深色切换正常"。

**外观输入校验（同一 commit 顺手做了）**：`AdminPanel.saveConfig` 里 `title` 空 → alert "站点标题不能为空"；`accent` / `canvas` 非 `#rgb` / `#rrggbb` 格式 → alert 明确提示样例值。校验放在 `apiPost` 之前，一次不合规直接阻断，不会把脏值写到 `/data/config.json`。

**下一切片候选（回到对齐过的 Slice B 落位）**：既然老板拍板"案例=已部署的项目、复用现有项目矩阵不新建案例库"，接下来给 8 张能力作品集卡片拟文案（AI CAD Studio、铸形、智工AI、snail-ai、智枢/astron、idc-visual、pascal-editor、databuff-apm），逐条给用户过；过完通过 `POST /api/admin/projects` 落 `projects.json`，前端 `AGENTS_FALLBACK` 自动被覆盖。

## 二十四、WeKnora 轻量集成 W1：LITE sidecar 部署上线 + 论文冒烟（官方镜像不可用 → 源码自建 126MB 镜像）

按 `WEKNORA_INTEGRATION_SPEC.md` 开工切片 W1：把 WeKnora LITE 以 sidecar 形式部署到阿里云 ECS（47.115.223.159），与门户 8804 同机不同端口（**8805 仅绑 127.0.0.1，纯内网**，外部摸不到）。W1 的验收口径：建库、上传一篇真实论文 PDF、解析完成、knowledge-search 能召回。另外老板特意要求 W2 开始前先拿**论文/行业报告**这类高质量文档压一压解析器——所以冒烟文档选了 arXiv 数字孪生×智能制造论文（2311.05748，5MB）。

**先踩一跤：官方 v0.7.2 镜像根本不是 LITE-ready**。拉起 `wechatopenai/weknora-app:v0.7.2` 后一切看似正常（健康检查绿），但一注册就炸：`table tenants has no column named api_principal_config`、`no such table: system_settings`、`Failed to create FTS5 table: no such module: fts5`。根因：标准镜像的 sqlite 迁移只到 v2，二进制却要求 v12 的表结构；且编译没带 `sqlite_fts5` tag，FTS5 全文索引直接没有。标准版靠 redis+postgres 兜着，LITE 玩不转。结论：**按 SPEC 的 fallback 路线走源码自建**。

**自建镜像四连坑**（Dockerfile 折了四轮才绿，每轮都有真实报错兜底）：

1. **router.go 隐式依赖 `docs/` 包**——裁剪打包时把 docs/ 排除了，`go build` 直接 `no required module provides package github.com/Tencent/WeKnora/docs`。docs 目录必须进构建上下文。
2. **sqlite-vec 的 CGO 头文件**——`fatal error: sqlite3.h: No such file or directory`。builder 阶段必须 `apt-get install libsqlite3-dev`（对照上游 docker/Dockerfile.app 确认）。
3. **gojieba 启动 panic**——二进制编译过了，运行时 `panic: Dictionary file does not exist: /go/pkg/mod/github.com/yanyiwu/gojieba@v1.4.7/deps/cppjieba/dict/jieba.dict.utf8`。gojieba 按**编译期模块缓存绝对路径**找 cppjieba 词典，final stage 必须 `COPY --from=builder /go/pkg/mod/github.com/yanyiwu/ /go/pkg/mod/github.com/yanyiwu/`（照抄上游的做法）。
4. **runtime 缺动态库**——CGO 二进制动态链接 libsqlite3，`bookworm-slim` 没有。runtime 装 `libsqlite3-0`，顺手补 `tzdata`（Asia/Shanghai 时区）和 `curl`（compose 健康检查要用）。

最终镜像 **126MB**，构建 3 分钟（go mod download 单独成缓存层，重构建只要 12 秒）。compose 把 app 换成 `weknora-lite:local`，清掉被标准版写坏的 sqlite 库重来，起来后日志全是 LITE 特征：`SQLite retriever engine repository with sqlite-vec`、`Populating contentless FTS5 table with bigrams`、`Lite mode, no Redis`，8805 健康检查 200。

**再来一跤：模型创建的 source 字段是个坑**。bootstrap 脚本按直觉给模型填 `source:"aliyun"`（枚举里明明有 `ModelSourceAliyun`），结果上传论文后 `parse_status` 永远卡 `processing`——docreader 4.5 秒就解析完了（8 页、41366 字符、10 张内嵌图都导出了），但 app 侧 chunk→embedding 管线毫无动静。翻源码 `model.go` 的 `CreateModel`：**只有 `source == "remote"` 才置 active，其余一切值都进 ollama 本地下载分支**，embedding 模型状态停在 downloading，管线永远等不到可用模型。改成 `source:"remote"`（DashScope compatible-mode + interface_type openai 是标准路径）立刻通。

**W1 冒烟全链路通过**，干净库上 16 秒跑完：注册 201 → 登录（tenant=1）→ 建 text-embedding-v4（1024 维）+ qwen-plus 双模型 → 建 KB「智能制造专区」→ 上传论文 → **parse completed** → knowledge-search 200 命中 10 条（top3 相关度 0.504/0.500/0.498，内容确实是论文里数字孪生/智能制造段落）。97 个 chunk 全部向量化入库（SQLite+FTS5+sqlite-vec 三件套齐活），处理完 `enable_status` 自动转 enabled。

**资源占用实测**（对 SPEC 的"百级文档够用"判断是个好印证）：app 容器 224MiB + docreader 180MiB ≈ 400MB 总占用；DB 12MB（含 97 chunks + 向量）；切分质量采样看，标题/作者块完整、正文引用规范、参考文献 DOI 保留，平均 ~425 字/chunk，Simple parser 对学术论文的抽取没有乱码断词。**对论文/行业报告类文档，解析质量可以支撑 W2**。

**过程中的工程坑**（跨任务通用，记一笔）：paramiko `nohup` 后台火启存在竞争——子进程可能在重定向前被会话回收干掉（`setsid` 都救不了），`pgrep/pkill -f` 还会自匹配自己的 `bash -lc` 包装。最终稳定模式：**前台流式 channel**（`open_session` + `recv` 循环 + keepalive(30)），长任务全程握着 channel 流式收输出，彻底告别后台任务黑箱。

**下一步（W2）**：rag/engine.py 网关对接 8805（`WEKNORA_ENABLED` 回退开关）+ AdminKB 管理界面重做 + 既有 8 文档迁移。W1 的冒烟结论已满足老板"先验证论文解析质量"的前置条件。

## 二十五、批次1质量测试：7篇CNKI论文切分+问答实测（切分PASS / 问答PASS / 挖出改写随机性根因）

用户按清单下载了 7 篇核心论文（Edge 下载目录 → 重命名 `01~07_短标题_作者年份.pdf` 共 22.1MB），要求先测这批的切分和问答再继续。测试链路全部走 LITE sidecar API（`POST /knowledge-bases/{kb}/knowledge/file` 上传 → 轮询 `parse_status` → sqlite 直查 `chunks` 表统计 → `POST /sessions` + `POST /knowledge-chat/{sid}` SSE 问答）。

**切分结果（PASS）**：7 篇全部 completed，共 842 块，块均长 475~495 字（上限 512），无碎块无超长块；期刊头/DOI/作者/摘要保留完整，图片以 `resource://` 内嵌。02（王柏村英文综述，Engineering 期刊）400 块解析也正常。**解析器不用调参。**

**问答结果（6 题：3 一次过 + 1 负控正确拒答 + 2 排查后过）**：Q3 数字化转型（上海电气案例全命中）、Q4 知识图谱（3大类15小类）、Q5 智能制造特征（HCPS/四维目标）首测直接满分，答案全部带 `<kb doc chunk_id>` 溯源、零编造；Q6 MES/APS 库内无内容，正确拒答还给了 ISA-95 建议。Q1 五维模型、Q2 工业5.0 首测拒答——但库里明明有原文。

**根因排查（本切片最大收获）**：
- 直查 `/knowledge-search`（不走改写）精准命中 01×6（含「笔者团队前期提出了数字孪生五维模型，包括物理实体、虚拟模型、服务、孪生数据以及它们之间的连接交互」原文）→ 检索层没问题；
- 拉问答 SSE 流看：首测 Q1 的 14 条引用 **100% 来自 W1 的英文冒烟论文**（向量分 0.35~0.44）；
- 什么都不改只重新提问 → Q1/Q2 立即满分。
- 结论：**query_understand（LLM 问题改写）有随机性**，首测偶发把中文问题改写成英文，跨语言向量检索时英文块占优挤掉中文语料。英文冒烟论文是最大噪声源，已删（正确路由是 `DELETE /api/v1/knowledge/{id}`，`/knowledge-bases/{kb}/knowledge/{id}` 是 404）。

**顺手记录的坑**：knowledge-chat SSE 帧是 `event:message` + `data:{json}`，增量在 `response_type:"answer"` 帧的 `content` 字段，`references` 帧的 `knowledge_references` 数组挂在帧顶层（不在 data 里）——按空行分块再 `startswith("data:")` 会漏掉所有帧（块首是 event: 行），必须逐行解析。直查检索是关键词评分（~0.016 量级）、问答管线是向量评分（0.3+ 量级），做评测时两套分不能混比。SFTP 上传中文文件名到 Linux 落盘显示乱码但内容无损，WeKnora 侧 filename 取的是 multipart 里的 UTF-8 名，正常。

**产出**：`批次1切分与问答质量测试报告.md`（项目根）、`batch1_results.json` / `batch1_retest.json`（本地 workspace）。服务器遗留：`uploads/batch1/*.pdf`（保留供重解析）、`batch1_sse_q1~6.txt`、`retest_q1~2.txt`、`.batch1_qa_done` 标记。知识库当前 = 干净的 7 篇批次1语料。

**对 W2 的输入**：① 语料纪律——只进中文目标语料；② engine.py 检索兜底用 `/knowledge-search` 直查（行为确定），问答改写只当增强；③ 高频预置问题可固定检索词绕过改写随机性；④ 文档级 `summary_status=failed` 不影响检索问答，暂不修。


## 二十六、W2 管理侧对接：WeKnora 成为知识库引擎（门户改走转发端点）

按 SPEC 切片 W2 完成「管理侧对接」：后台知识库管理页从操作自建 rag 改为操作 WeKnora，旧链路原样保留作回滚网。

**做了什么**：
- `rag/engine.py`（约 240 行，收口层）：search / chat(SSE) / upload_file / upload_url / list_docs / doc_detail / doc_chunks / delete_doc / reparse / health，全部 WeKnora 调用只准走它；`WEKNORA_ENABLED=false` 一键回退。
- `app.py` 新增转发端点（全部带 @require_admin）：`/api/admin/kb/weknora/{status,docs,upload,docs/<id>,docs/<id> DELETE,search}`；`/api/admin/kb/crawl` 引擎开启时分流到 WeKnora（异步解析）；`/api/admin/kb/options` 增加 `engine` 字段供前端判模式。
- `AdminKB.jsx` 双模式：引擎开=横幅(含 8805 控制台外链)+文件上传+URL采集(无分块下拉)+检索调试(直查 knowledge-search)+文档表(解析状态轮询 5s/分块预览/删除)；引擎关=原界面原样。
- compose：portal 加入外部网络 `weknora-lite_wknet`，env 注入 `WEKNORA_BASE_URL=http://weknora-app:8080` + `WEKNORA_API_KEY` + `WEKNORA_KB_ID`，容器内网直连（8805 不对公网开放）。
- 服务端专用 API Key（scoped）：`POST /api/v1/tenants/1/api-keys`，capabilities=[retrieve,chat,ingest,manage_kbs] 且限定 KB 白名单，最小权限。

**验收（真机全过）**：admin 登录→options.engine.enabled=true→status healthy→7 篇批次1论文在列→上传冒烟 txt（5 秒解析完）→分块预览 2 块→直查检索命中冒烟文档(0.0164)→删除干净→旧 /api/kb/ask 不受影响（W3 才切）→回退开关演练 OFF/ON 都正常。旧 rag 数据已复制归档到 `data/rag_archive_20260905_w2/`（原件暂留，W3 切问答后再清）。

**坑与教训**：
1. WeKnora API Key 请求头是 `X-API-Key: sk-...`，**不是** `Authorization: Bearer`（Bearer 走 JWT，两套并行）——拿 Bearer 测 API key 一直 401，翻中间件源码才发现。
2. 创建 key 的响应里 `api_key` 字段是入库的密文形态（enc:v1:...），真正能用的是 `token` 字段（sk- 开头），且**只在创建响应里出现一次**，列表接口不回显——存错字段只能删了重建。
3. scoped key 报错信息很误导：不传 capabilities 报 "capabilities are required for scoped API keys"，其实传 `full_access: true` 可以免 capabilities；我们选了 scoped + KB 白名单更安全。
4. 前端 `fetchOptions` 的 setOptions 是白名单式合并，新加的 `engine` 字段必须显式透传，否则界面永远停在旧模式（上线前自查发现，重打了 dist）。
5. 文档列表字段是 `file_name`（不是 filename），检索命中是 `knowledge_filename`/`knowledge_title`；分块列表走 `GET /chunks/{knowledge_id}`（SPEC 里写的 /knowledge/{id}/spans 是解析阶段视图，也在，但 chunks 更适合预览）。

**改动文件**：`rag/engine.py`(新)、`app.py`、`src/AdminKB.jsx`、`src/DocPreview.jsx`(状态映射扩展)、`src/style.css`(wk-banner/wk-hit)、`docker-compose.yml`；服务器 `backups/w2/` 留了全量备份（app.py/compose/dist）。

**下一步（W3）**：`/api/kb/ask` 的 knowledge 分支转发 `engine.chat()`（多轮 session_id 由门户保管），前台问答 UI 不变，意图路由回归；W4 切 PRD/评测 + 30 题基线 + 删旧代码。

## 二十七、W3 问答切换：前台知识问答正式走 WeKnora

按 SPEC 切片 W3 完成「问答切换」：`/api/kb/ask` 的 knowledge 意图转发 WeKnora 会话问答，问候/闲聊/超范围仍走原意图链路，前台问答 UI 一行没动。

**做了什么**：
- `app.py`：ask 入口先做意图分类，knowledge 且引擎开启 → `_ask_weknora()`；会话映射（conversation_id → WeKnora session_id）只存内存（TTL 1 小时、上限 300 条、超量淘汰最旧），重启丢失 = 自动新建会话无感；映射的会话失效时自动丢弃重建重试一次。
- `rag/store.py`：加 `log_weknora_ask()` 公开遥测入口（retrieval 固定标 `weknora`，top_score 不记——与旧链路分数不同尺度不可比），看板 by_strategy 能分辨两种引擎的量。
- `rag/engine.py`：`chat()` 修 SSE 答案提取（见坑 1）。
- `src/KnowledgeQA.jsx`：请求体带 `conversation_id`（前台本来就有会话 id，顺手带上）；UI 零改动。
- 回答清洗：WeKnora 回答内嵌 `<kb doc=".." chunk_id=".."/>` 内联引用标记，来源列表已单独展示，正则清掉。

**验收（真机 8 项全过）**：知识问答 6.8s 带 14 条来源；**多轮追问成功**——先问五维模型组成、再问"它是谁提出的？"，正确答出陶飞/北航团队/2019（WeKnora 会话上下文生效）；闲聊→smalltalk 原链路；超范围→offtopic 原链路；知识库没有的 MES/APS 题 → WeKnora 给出"未提供相关内容+邻近主题"的得体回答；看板 by_strategy 出现 weknora 条目；回退演练关引擎→同一问题走旧 hybrid 链路→恢复开启→恢复 WeKnora。

**坑与教训**：
1. **SSE 答案增量的位置**：帧顶层字段是 `response_type`（不是 type），答案增量在 response_type=="answer" 帧的【顶层 content】——而 `frame["data"]` 里只有 event_id。第一次部署按"data 里的 content"取，来源引用全对但答案是空串。教训：拿不准协议形状时，第一件事是 dump 一条真实 SSE 原始流看帧结构（服务器上批次1留下的 batch1_sse_q1.txt 直接救场），别靠记忆猜。
2. WeKnora 的回答会内嵌 `<kb doc chunk_id/>` 引用标记，markdown 渲染会吞掉但不干净，门户侧统一正则清除。
3. 看板聚合的键是 `by_strategy`（不是 by_retrieval）。
4. WeKnora 对知识库没有的问题不是硬拒绝，而是"声明未提供+给邻近主题"——遥测里 refused 只在引用数为 0 时记，所以拒绝率口径和旧链路（检索 0 命中才拒）天然一致。

**改动文件**：`app.py`、`rag/store.py`、`rag/engine.py`、`src/KnowledgeQA.jsx`；服务器 backups/w2/dist_pre_w3 留了切换前 dist。

**下一步（W4，收尾切片）**：PRD 生成器/离线评测的检索底座切到 engine.search（30 题基线对比迁移前后指标），旧 rag 代码标 @deprecated，按 SPEC 回滚表完成收尾。


## 二十八、Slice W4 · 评测/PRD 切换 + 收尾（2026-09-07，WeKnora 集成收官）

按 SPEC 切片 W4 完成最后一层切换：PRD 接地检索与离线评测的被测对象都切到 WeKnora，跑 30 题基线对比新旧链路，旧 rag 代码正式标 @deprecated，旧检索数据物理清理归档。WeKnora LITE 集成四个切片（W1 基建→W2 管理→W3 问答→W4 评测/PRD）全部完成。

**做了什么**：
- `rag/engine.py`：新增 `search_context(query, top_k)`——把 WeKnora 直查结果归一成旧链路 hit 形状 {doc:{title,url}, text, score}，PRD 和评测共用这一个映射函数，调用方代码零改动换底座。
- `rag/prd.py`：`generate_prd` 接地检索分流——引擎开启走 `engine.search_context`（挂了降级不接地，不挡生成），关闭回退 `store.search`；提示词/流程一行没动。
- `rag/evaluate.py`：`run_one_question` 分流——引擎开启且判为 knowledge 意图时，回答走 `engine.chat()`（**每题独立会话**，防跨题串上下文）、上下文走 `engine.search_context()`，并按线上口径记遥测；问候/跑题等非知识意图仍走旧意图人设（与 /api/kb/ask 路由行为一致，对照组题才有意义）。四段裁判提示词与打分逻辑零改动；`strategy_snapshot` 新增 engine 字段（weknora-lite / legacy），前端快照条动态渲染自动显示。
- `rag/eval_questions.json`：题集 18 → **30 题**（q19-q30 新增数字孪生专题，对齐新语料）；27 知识 + 3 对照。12 道新题上传后先跑覆盖预检：knowledge-search 全部命中真实论文（陶飞 2021 / 吴雁 2021 / 李浩 2021），无空转题。
- @deprecated 标记：14 个旧 rag 模块头部插入 DEPRECATED(W4 2026-09) 注释；`store.py` 用「部分退役」措辞——links 管理、遥测、意图人设还在用，只有文档管理/检索/问答退役。
- 旧数据物理清理：`kb_docs.json / kb_chunks.json / kb_index.faiss` mv 进 `data/rag_archive_20260907_w4/`（kb_raw.json 在 W2 已归档所以缺席；links.json / kb_meta.json / 遥测 / 评测历史保留）。是 mv 不是 rm，回滚 = 拷回三件套再重启。

**30 题基线对比（同一题集，旧链路 vs WeKnora，双轮真机）**：

| 指标（overall，只算 knowledge 题） | 旧链路 | WeKnora | 变化 |
|---|---|---|---|
| 忠实度 | 0.889 | 0.519 | -0.37 |
| 答案相关性 | 0.964 | 0.914 | -0.05 |
| 上下文精确率 | 0.024 | 0.419 | **+0.39** |
| 上下文召回率 | 0.007 | 0.444 | **+0.44** |

**怎么解读**：旧链路检索层对这套题接近全盲（精确率/召回≈0，因为旧语料就是 8 篇门户快照，跟题集主题错位），它的高忠实度其实是「不会就拒答」撑起来的。WeKnora 检索层有真实命中（+0.4 量级），但忠实度被拉低——WeKnora chat 对语料没覆盖的题（能耗/标准/KPI/安全）**不拒答，而是用大模型世界知识硬答**，裁判判为编造。分类别看得更直白：数字孪生专题（有语料）10 题里 7 题显著提升、q19/q21/q24/q27 直逼满分 0.988；语料没覆盖的类别显著下降。**结论：引擎方向正确，短板从「检索不出」变成「语料外不拒答」**——后续优化方向明确：门户侧引用数为 0 时直接给拒答话术（不透传 WeKnora 的自由发挥），或收紧 WeKnora 会话提示词。对照组自检正常（旧链路 0.75 / WeKnora 0.44 均值，跑题题 q06/q13 两轮一致）。

**验收对照 SPEC 第八节**：PRD 生成 grounded=true 且 hits=10、来源为 WeKnora 语料（PRD 7024 字）✓；评测 30 题四指标出数、报告带 engine 标注 ✓；清理后冒烟：知识问答 engine=weknora 带 14 来源、smalltalk 原链路 ✓；本地单测 83/83（test_prd 44 + test_rag_eval 24 + test_rag_intents 15）✓。

**坑与教训**：
1. **服务器构建上下文是 source/ 子目录**：rag/ 在 /data/projects/ai-manufacturing-zone/source/rag/，sftp 直传项目根的 rag/ 会静默传错地方（第一次部署备份文件数为 0 就是这么发现的）。
2. **docker compose exec 的 /tmp 和宿主机 /tmp 是两个世界**：脚本 sftp 到宿主机 /tmp 后 exec 报 No such file，必须先 `docker compose cp` 进容器；容器重建后容器侧 /tmp 还会被清空，要重拷。
3. 容器里跑 `python /tmp/xxx.py` 时 sys.path[0] 是 /tmp 不是 /app，import rag 前必须 `sys.path.insert(0, "/app")`。
4. nohup + & 启动的容器内长任务偶发静默死亡（日志都没有）；PRD 冒烟改**前台 exec 直跑**（SSH 读等 7 分钟超时内）一次成功。fire-and-forget 的正确姿势：`> log 2>&1 < /dev/null &`，且 paramiko 别把 stdout 读到 EOF——读到 EOF 会等后台进程退出，直接超时。
5. WeKnora 评测每题 ~33s（SSE 问答+直查+4 次裁判），30 题一轮 16.7 分钟，比旧链路（7.8 分钟）慢一倍——离线评测可接受，线上问答不受影响（W3 实测 6.8s）。

**已知限制 / 后续建议**：
- WeKnora 语料外硬答是忠实度掉分的根因，W3 已有 refused 口径但答案仍透传——建议下一版门户侧对「引用=0 的知识题」直接给拒答话术。
- PRD sources 未按文档去重（同一篇 PDF 多个分块会重复出现），纯展示层小瑕疵。
- 回滚网语义变化：WEKNORA_ENABLED=false 代码链路仍在，但旧语料已归档，完整回滚需先从 rag_archive_20260907_w4 拷回三件套再重启（与 SPEC「归档不删」一致）。

**改动文件**：`rag/engine.py`、`rag/prd.py`、`rag/evaluate.py`、`rag/eval_questions.json`、14 个旧模块 DEPRECATED 头注释、`tests/test_rag_eval.py`（题集断言 18→30）；服务器备份 backups/w4/（18 个被替换文件的改动前版本）+ data/rag_archive_20260907_w4/（旧检索三件套）。

## 二十九、Slice A1 · 曳光弹：第一个正式垂直智能体「售前方案师」上线（2026-09-08）

**背景**：W4 收官后讨论垂直智能体方向，确定分期 A1 曳光弹（激活卡片）→ A2 编排层（planner+注册表框架）→ A3 第二个垂直智能体 → A4 评测驱动自进化（30 题评测当回归安全网，掉分不放行）。A1 的目标一句话：**把首页智能体卡片从"展示"变成"入口"**。

**功能清单（谁要干什么）**：
- 访客在首页「项目矩阵」区看到一张带"已上线"徽标的在线智能体卡片（售前方案师），点"立即体验"直接弹窗用，不用登录后台。
- 访客填写公司/行业/业务介绍，选择引导或规范化模式，生成一份面向该客户的《AI 智能体平台功能需求 PRD》，可复制全文或下载 .md。
- 管理员在后台的 PRD 生成器保持原样，两边共用同一引擎，互不影响。
- 不做的（边界）：不做多智能体编排、不做智能体间通信、注册表暂写死在 app.py（A2 再抽框架）——一个实现不预建抽象。

**实现（垂直切片）**：
- 后端 `app.py`：`GET /api/agents` 公开注册表（AGENT_REGISTRY，一条记录 = id/name/role/emoji/color/desc/caps/status/endpoint，status=live 的会被首页渲染成入口）；`POST /api/agents/prd/run` 公开版 PRD 生成，与 admin 版同一 `kb_prd.generate_prd`，限流从紧：每 IP 每小时 5 次。
- **顺带修了一个真隐患**：原 `rate_limited()` 所有端点共用一个按 IP 计数的字典——知识问答（10 次/分）会把公开 PRD 的 5 次/小时额度吃掉。给 `rate_limited` 加了 `bucket` 参数，公开 PRD 用独立桶 `agent_prd`，旧端点默认桶行为不变。
- 前端 `AgentPRD.jsx`（新）：公开版 PRD 弹窗，复用 AdminPRD 导出的 `MarkdownView`（导出而非复制，避免两份渲染器漂移），无需 admin token；说明文字放大到 14px（面向客户可读性）。
- 前端 `main.jsx`：挂载时拉一次 `/api/agents`（失败静默降级，不影响原有卡片），在项目卡片网格上方渲染"在线智能体"行；`style.css` 加已上线徽标/弹窗样式约 20 行。

**测试结果**：
- 本地：py_compile 通过；test_prd 44/44；vite build 43 modules；自写冒烟 10/10（注册表形状/空入参 400/admin 401/限流 429/桶隔离结构断言，generate_prd 打桩零 LLM 成本）。
- 真机：容器重建后首页 200 且引用新包 index-Bbhljq53.js；`/api/agents` 返回注册表；公开端点空入参 400；admin 版未登录仍 401；**真机真实生成一次：grounded=True，hits=10，prd_len=8013**（知识库接地生效）。浏览器实开页面标题正常。
- 视觉验证兜底：QoderWork 截图通道故障（sharp 依赖缺失）+ SPA 元素树截断，改用等效验证——从服务器拉正在服役的 JS 包确认包含 立即体验/已上线/售前方案师/agent-prd-modal/prd-run 等新字符串，加上注册表端点返回 live 数据，渲染链路成立。

**坑与教训**：
1. **本地冒烟先查 key**：写冒烟脚本时没注意本机配了 DASHSCOPE_API_KEY，合法入参循环直接打了 2-3 次真 LLM 才被杀掉。零成本冒烟必须先打桩 `has_api_key`/`generate_prd`，别赌环境变量。
2. 服务器 source/ 下没有 src/（前端源码从不上服务器，本地构建只传 dist/），sftp 往 source/src/ 传文件直接 ENOENT；部署脚本先探路再上传。
3. 限流字典跨端点共享这种"以前没事"的隐患，会在新端点把限额收紧时变成用户可见 bug——加严限额前先审共享状态。
4. 截图通道坏掉时的真机验证替代方案：拉线上静态资源 grep 关键字符串 + curl 端点链路，比只看 HTTP 200 强得多。

**已知限制**：限流是进程内存态，重启清零；注册表硬编码在 app.py（A2 迁注册表框架）；弹窗在窄屏（<720px）下未做专门适配（modal 自带 overflow 滚动）。

**改动文件**：`app.py`（注册表+公开端点+rate_limited bucket）、`src/AgentPRD.jsx`（新）、`src/main.jsx`、`src/AdminPRD.jsx`（导出 MarkdownView）、`src/style.css`；服务器备份 backups/a1/（app.py + dist）。


---

## §三十 · A2 编排层（注册表框架 + planner）+ 预约演示（邮件通知）

**日期**：2026-09-08　**切片**：A2 + 预约演示　**状态**：已部署真机验证 ✅

**功能清单**：
1. A2 编排层：新建 `agents/` 包（base 统一契约 / registry 注册表 / runtime KB 注入 / prd_advisor 收编），app.py 硬编码注册表迁出，import 即注册。
2. 新端点：`GET /api/agents`（注册表，驱动首页）、`POST /api/agents/dispatch`（planner：triggers 关键词路由，支持 auto_run 代跑）、`POST /api/agents/<id>/run`（通用运行）、`POST /api/agents/prd/run`（A1 兼容别名，返回扁平形状给旧缓存页面）。
3. 预约演示：`POST /api/demo/booking`（限流 3次/h/IP）→ `notify.py` QQ SMTP 465 SSL 真邮件 → 落盘 `data/demo_bookings.json`（留 200 条）；`GET /api/admin/demo/bookings` 后台列表。
4. 前端：离线项目卡「离线」→「待演示」，死链「访问项目」换成「预约演示」按钮 → DemoBooking 弹窗；AgentPRD 改用注册表 endpoint + 新契约解包；AdminPanel 新增「预约演示」页签（AdminBookings）。
5. compose 透传 SMTP_HOST/PORT/USER/PASS/NOTIFY_TO；服务器 Dockerfile 增补 `COPY source/notify.py` 与 `COPY source/agents/`；.env 追加 SMTP_USER/SMTP_PASS（授权码）。

**背景结论（对用户两个疑问的答案）**：
- 项目卡全「离线」是**真实的**：演示容器平时被销毁省磁盘，心跳系统本身健康（last_check 每分钟刷新）。
- 「预约演示功能之前做过、还测过邮件」是**记忆偏差**：全库（代码/DEV_LOG/记忆）无任何 smtp/booking 痕迹，此前只做过 Server酱/Win通知实验；本切片为首次实现。

**测试结果**：test_agents 51/51、test_booking 28/28 全过（邮件打桩，不发真件）；回归 test_prd 44/44、test_rag_unit 11/11；build 45 模块。真机：注册表/triggers 正确，dispatch 命中，400/404 语义正确，新 bundle 上线，**真预约邮件已发出（notified=true，QQ 邮箱 465 SSL 通）**，admin 列表 login-token 后 200，真生成一次（grounded=True hits=10 refs=10 prd_len=7798 confidence=0.6）。

**坑与教训**：
1. **_run_agent 元组返回吞状态码**：辅助函数返回 `(jsonify(...), 400)`，调用方只 `return res` → 400/502 全变 200；dispatch auto_run 更是把 Response 对象塞进 jsonify 直接 500。教训：辅助函数要**把状态码写回 Response 本体**再返回；单测先行这次真的抓到了。
2. **服务器 Dockerfile 与本地是两套**：服务器版在项目根、路径全带 `source/` 前缀（context=项目根）；本地版 context=项目根本身。改 Dockerfile 必须分头维护，不能拿本地的直接覆盖服务器。
3. `curl -w '%{http_code}'` 出现在 Python %-格式串里必炸（`%{` 被当格式符）——W4 踩过，A2 部署脚本又踩，验证命令一律改字符串拼接。
4. **token 公式有"双盐"**：`hash_password(account+password+SECRET_KEY)` 内部再拼一次 SECRET_KEY = sha256(A+P+S+S)。外部验算只拼一次必 401；验 admin 鉴权最稳的姿势是**直接调 login 端点拿 token**。
5. `/api/options` 是 W4 冒烟脚本的幻影路径（app 里从不存在，落 SPA 兜底返回 index.html 还 200）——冒烟命令要对着路由表写，别互相抄。
6. 本机测试顺序陷阱：`register()` 对纯空白 id 原先不报错，残缺类混进注册表让 route_task AttributeError——注册器现在对 id 做 strip+非空强校验。

**已知限制 / 后续建议**：
- 预约邮件同步发送（SMTP 3-8s），极端慢时用户等待变长；量大可改后台线程+前端轮询。
- 预约列表无删除/导出；限流内存态重启清零（沿用现状）。
- dispatch 的 planner 目前是关键词匹配，多智能体并存后的优先级/协同留待 A3。

**改动文件**：`agents/`（新，5 文件）、`notify.py`（新）、`app.py`（agent/booking 端点 + _run_agent 修复）、`Dockerfile`、`docker-compose.yml`、`src/AgentPRD.jsx`、`src/DemoBooking.jsx`（新）、`src/AdminBookings.jsx`（新）、`src/main.jsx`、`src/style.css`、`tests/test_agents.py`（新）、`tests/test_booking.py`（新）；服务器 backups/a2/（app.py、Dockerfile、docker-compose.yml、dist）。

## §三十一 · Slice A3 · 第二个智能体「知识管家」上线（注册表框架横向验证）

**日期**：2026-09-08　**切片**：A3 + 预约弹窗「您」字修订　**状态**：已部署真机验证 ✅

**功能清单**：
1. `agents/kb_assistant.py`（新）：把公开知识问答收编为第二个 live 智能体——`id=kb-assistant`，名称「知识管家」，触发词（知识库/问答/咨询/查询/是什么/介绍一下…），复用与 `/api/kb/ask` 完全相同的问答链路（意图识别 → WeKnora → KB 兜底）。
2. 问答内核下沉共享：`kb_ask_core(question, history, retrieval, conversation_id)` 在 app.py 落地，经 `agents.runtime.kb_ask` 注入点交给智能体（agents 包不 import app，依赖倒置）；`_ask_weknora` 同步重构为返回 dict + 抛 RuntimeError，不再吐 jsonify 元组。
3. 统一契约补 `ui` 字段：`AgentBase.ui = "prd" | "qa"` 进 meta()，前端 main.jsx 按它分流体验弹窗（qa → AgentKB 问答弹窗，其余 → AgentPRD 表单弹窗）——第三个智能体接入前端零改动。
4. 新组件 `src/AgentKB.jsx`：问答体验弹窗（3 个示例问题 chip、Ctrl+Enter 提交、引用来源列表 + 置信度徽章、markdown 渲染回答），样式复用 prd 现成类 + 少量新增 agent-kb-*。
5. 预约演示弹窗与邮件话术全面「你→您」（8 处文案）。

**设计要点**：
- A3 选「知识管家」而非新能力，是为**最小成本验证 A2 框架的可扩展性**：第二个智能体上线，前端未加任何新路由逻辑（只多一个 ui 分流），限流桶天然按 `agent_kb-assistant` 隔离。
- kb_ask_core 校验（空问题/超 500 字 ValueError）在内核层，智能体与老端点共享同一套语义：ValueError→400、RuntimeError→502。
- confidence 策略：有引用 0.7 / 无引用 0.2（问答场景不做 0.6/0.3 的接地二分）。

**测试结果**：test_agents **72/72**（新增 21 项 kb 断言：注册表/live/ui/triggers/route_task 优先级/通用 run 契约/400/503/限流桶/dispatch 路由）、test_booking 28/28 回归通过；build 46 模块。真机：注册表 2 live 且 ui 字段正确，dispatch 双路由各归其位，kb 空问题 400，**真实问题走 WeKnora：engine=weknora refs=16 confidence=0.7 ans_len=540**，prd-advisor 空入参仍 400，新 bundle（index-D13vpLD7.js）上线，您字修订 3 处在 bundle + 1 处在容器 app.py 均已验证。

**坑与教训**：
1. A3 验证脚本自己犯了两处 A2 记过：`怎么称呼您` 是前端文案却拿去 grep 容器 app.py（应查 bundle）；`/api/options` 幻影路径又打了一次（§三十坑 5 明文写着别抄）——对照复检后确认均为脚本误报，部署本身无恙。
2. 部署脚本 `show()` 解包 run() 的 3 元组漏接 1 个 → 重建输出丢失；远端命令实际已执行完，补一个独立状态检查脚本确认，未重复重建。
3. 测试顺序依赖：kb 的 dispatch 断言会给 `agent_dispatch` 桶 +1，必须排在 test_endpoints 的「桶内恰好 4 条」断言**之后**执行。
4. paramiko exec_command 的超时参数只是读超时，长命令（compose build）仍要给足 timeout 并用 tail 收敛输出。

**已知限制 / 后续建议**：
- 知识管家与首页知识问答共享同一问答内核与限流桶体系（agent 桶独立、default 桶不动），无新增外部依赖。
- 触发词「介绍一下」「是什么」偏泛，多智能体继续增多后 planner 需要升级为打分制。

**改动文件**：`agents/kb_assistant.py`（新）、`agents/runtime.py`、`agents/base.py`、`agents/registry.py`、`agents/prd_advisor.py`、`app.py`（kb_ask_core + 注入 + _ask_weknora 重构 + 邮件话术）、`src/AgentKB.jsx`（新）、`src/main.jsx`、`src/style.css`、`src/DemoBooking.jsx`、`tests/test_agents.py`；服务器 backups/a3/（app.py、agents、dist）。

---

## 三十二、演示环境迁移阿里云 + 仓库公开（2026-09-09）

**做了什么**：
1. 演示环境从速桥云容器迁到阿里云 ECS：新地址 http://47.115.223.159:8804 ，还是同一套 Docker Compose 部署，容器配了 unless-stopped 自启动，7×24 常驻在线。
2. GitHub 仓库转公开：https://github.com/TomekChen/ai-manufacturing-zone 。之前是私有仓库，外人打开是 404，现在所有人可访问。
3. 本文件头部"服务器"一行同步改成阿里云地址；顺手把运行时配置 data/config.json 加进 .gitignore，防止以后 git add -A 把本地配置误传上去。

**为什么**：
- 简历求职需要稳定在线的演示地址。速桥云的容器是租用环境，到期回收后环境就没了；阿里云 ECS 是自己的服务器，地址长期不变，简历里三个项目（CAD 建模 / 智能制造专区 / MES 缺陷检测）的在线体验都指向它。
- 项目地址从"整理开源中"换成真实仓库链接之后，面试官点开就能看到代码和这份开发日志，比一句"整理中"有说服力。

**顺带交代**：
- 部署内容没变：还是 Flask 后端 + React 单文件 SPA + JSON 数据文件，只是搬到了新机器；data/ 下的数据文件继续在服务器上持久化。
- 同机三个演示项目内存实测：专区约 46MB、MES 缺陷检测约 308MB、CAD 工作室约 14MB，服务器 15GB 内存余量很大，三个演示长期同时在线没有压力。

**涉及文件**：DEV_LOG.md（本文件）、.gitignore（新增 data/config.json）

## §三十二 · P1 首页包装升级（口号 / 套件 / 演示动线 / 行业场景 / 统一封面）

**日期**：2026-09-11　**切片**：P1 包装升级　**状态**：已部署真机验证 ✅

**背景与调研结论**：
1. 老板反馈两件事：官网项目包装不够好、不好演示；转发 cloudflare-os（Cloudflare 开源的企业 Agent 工作台）说"智能制造行业需要这样一个 agent os 平台，垂直智能制造行业"。
2. cloudflare-os 调研：Agent 对话 + Gadgets 沙箱小应用 + Blueprints + Gatekeepers 人审异步审批 + 实时协同；但深度绑定 Workers/Durable Objects，无 Docker、自托管"COMING SOON"，且与制造无关 → 结论：**自研为体、抄概念不抄代码**。专区本身就是"垂直行业的 Agent OS"雏形，方向被老板的话验证，不换路线。
3. 竞品包装套路（创新奇智/海尔等）提炼 6 条：对仗口号+大脑比喻、套件化命名+版本号、数字化闭环叙事、数据背书（我们用工程指标替代业务数字）、按部门场景导航、发布会式演示动线。P1 全部落进首页。

**功能清单**：
1. 首页 Hero：主口号「让每家制造厂，都有自己的 AI 供应商」+ 副口号（聚焦智能制造全场景）+ 4 项工程指标（2 智能体/150+ 测试/引用可溯/7×24 心跳）。
2. 智能体套件化：卡片加「套件 v1.0」徽标 + 四步闭环流程条（聊需求→出草案→对标知识库→迭代成稿；提问题→检索知识库→附引用作答→不足即明说）。
3. 演示动线区（#tour）：3 步剧本卡（售前方案师→知识管家→缺陷检测系统外链），客户照着点完就懂我们是干什么的。
4. 行业场景区（#scenarios）：研发设计/生产制造/质量检测/供应链/售后服务 筛选片，按场景过滤项目卡，空场景显示"正在整理中，欢迎预约演示"。
5. 管理员味文案下架（"接入的项目""管理员可动态维护项目"），架构图从页首移到场景区之后。
6. 统一品牌封面：ImageGen 生成 6 张 16:9 工业科技插画风封面（裁掉生成水印），7 张项目卡全覆盖 + 新增 scenario 字段（视界→售后服务、NexusHive→生产制造、Pascal×2/Snail AI→研发设计、观测平台/机房→其他）。

**设计要点**：文案配置化（AGENT_FLOWS/SCENARIOS/TOUR_STEPS 常量，改文案不动逻辑）；封面按 id 幂等 patch projects.json，本地 data/projects.json 与服务器同步（2 卡→7 卡）。

**测试结果**：npm build 过（index-Dh96S3_W.js 264KB）；真机 14/14 全过——首页 200、新 bundle 哈希、6 组新文案在 bundle、2 组旧文案已清零、注册表仍 2 智能体、/api/projects 7 卡全带场景+封面、封面 URL 200、dispatch 路由正常（仅路由不触发生成）。

**坑与教训**：
1. **ImageGen 图有「Qoder AI 生成」水印**（右下角）——交付前必须裁掉（PIL 裁底 120px），第三方痕迹红线。
2. 服务器 projects.json 有 **7 张卡**（本地只有 2 张）：本地文件早就落后于线上后台数据，改数据类文件前先拉线上最新版为准。
3. 发现重复卡：pascal editor（b8acd9…）与 Pascal Editor（e28370…）两个 id 指向同一地址 180.127.11.169:21882，本次未删（删数据需确认），待用户拍板。
4. 控制台 print 中文在 GBK 终端显示乱码 ≠ 文件坏了：JSON 用 utf-8 落盘后用重新加载断言复核（7/7 scenario-ok）。

**已知限制 / 后续建议**：
- TOUR_STEPS 第 3 步外链 MES 缺陷检测（8090），若该容器停了动线断尾——后续考虑把三步全收进专区。
- 场景映射是我拍的（视界→售后服务等），老板有异议改 projects.json 的 scenario 字段即可。
- 重复 Pascal 卡待清理；概念吸收（Gatekeepers 人审等）留待 A4+。

**改动文件**：src/main.jsx（Hero/套件/动线/场景/导航）、src/style.css（+90 行）、data/projects.json（scenario+封面，2→7 卡同步线上）；服务器 backups/p1/（projects.json、uploads/、dist/）；新增 6 张 /uploads/cover_*.png。

---

## §三十三 · 上线收尾：清理重复 Pascal 卡（去重 + 去第三方痕迹）（2026-09-22）

**背景**：§三十二留了个尾巴——线上有两张 Pascal Editor 卡指向同一个地址（180.127.11.169:21882），当时说"删数据要确认"就先没动。这次结掉。

**做了什么**：
1. 删掉 `b8acd9e402048983`（旧版"pascal editor"），保留 `e2837043bbc60bf6`（新版"Pascal Editor"）。项目卡从 7 张回到 6 张。
2. 为什么删前者留后者：旧版卡的描述里写着"已部署至**智星云**，点击下方按钮即可进入"——"智星云"是第三方云平台名，属于对外必须抹掉的痕迹；新版是纯技术栈描述，没有第三方品牌。删这一张，**一次同时解决"重复"和"第三方痕迹"两个问题**。
3. 线上数据是真相来源，本地此前已与之同步（都是 7 张），所以本地删完校验通过后直接覆盖线上 `data/`（挂卷，不用重建容器）。

**测试结果**：删后线上 `/api/projects` 返回 6 张，`b8acd9…` 已消失、`e28370…` 在、全库再无"智星云"字样（UTF-8 重读断言复核，非肉眼）。

**坑与教训**：删线上数据前先 `cp` 备份到 `服务器 backups/p0/projects.json`；改 JSON 用脚本 load→filter→dump 而非手改，且当场断言"目标 id 已无 / 保留 id 仍在 / 无残留痕迹"，防 GBK 终端乱码误导。

**涉及文件**：data/projects.json（7→6 卡）；服务器 backups/p0/（projects.json）。

---

## §三十四 · 上线收尾：后台登录口令加固（P2 安全遗留）（2026-09-22）

**背景**：交接队列里挂着"SECRET_KEY 与管理员密码仍是默认值"。动之前先探了服务器 `.env` 现状，**结论和队列描述不符，比想象的好**：
- `SECRET_KEY` 早已是 64 位随机 hex，**不是默认值**——再去轮换只会踢掉现有登录态、零安全收益，所以**保持不动**。
- `ADMIN_PASSWORD` 也早被改成 20 位自定义串、非 `admin123`；真正的问题不是"弱"，而是**老板手里没有一个确定能用的口令**（当初改完没记）。
- `ADMIN_ACCOUNT` 仍是默认 `admin`（用户名可猜，但改掉会增加老板登录记忆负担，本轮先留）。

**做了什么**：只把服务器 `.env` 的 `ADMIN_PASSWORD` 换成一个新生成的 16 位强随机串，交给老板保管；`SECRET_KEY` 及其余键保持原样。改完 `docker compose up -d` 重建容器让新值生效。
- 关键前提（省得下次再猜）：`app.py` 第 325 行登录是 `password == ADMIN_PASSWORD` **明文比对**、token 每次登录现算，库里**不存哈希密码**——所以换口令是纯 `.env` 改动，**不涉及重算任何存储哈希、也不会改坏登录**。
- 新口令不进 git、不进本日志（服务器 `.env` 本就 `.gitignore`）；只以线下方式交给老板。

**测试结果**：首页 200；新口令登录 200 且返回 token；`admin123` 登录 401、错误口令 401（默认值确认已失效）；`/api/agents`、`/api/projects` 均 200 无回归。

**已知限制**：用户名仍为 `admin`；`app.py` 源码里的默认兜底值（`admin123` / `ai-manufacturing-zone-secret`）随公开仓库可见——但服务器 `.env` 已覆盖，仅在"环境变量缺失"时才会回落到默认，非当前风险；如后续要彻底，把兜底改成"未配置即拒绝启动"更稳（留下一轮）。

**涉及文件**：服务器 `.env`（仅 ADMIN_PASSWORD）；服务器 backups/p2/env.bak（改前备份）。代码/数据文件无改动。

---

## §三十五 · A4 · 售前方案会话沉淀：生成即存档、版本回放、只读分享（2026-09-26）

**背景**：老板转发 github.com/Einsia/agent-git（agit）问"这种优质的 AI 能否用在智能制造行业"。调研结论：agit 是给 AI 会话做无损版本控制的 Rust CLI（agent=仓库 / branch=会话 / commit=一轮对话），深度绑定 Claude Code/Cursor，**不能直接接入，但思想正中我们的两个软肋**——①售前方案师此前"填表出一次结果"阅后即焚，老板见完客户找不回当时的方案；②老板要的"行业知识库沉淀 know-how"正需要"会话变资产"这个机制。定调：**自研为体、抄概念不抄代码**（与 cloudflare-os 同一原则），本切片把 agit 的"生成即版本、可回放、可交接"翻译成专区自己的能力。

**功能清单（谁要干什么）**：
1. 访客在首页用售前方案师生成一次方案 → 系统自动把它存为一个**命名会话**（默认公司名），不再"关掉就没"。
2. 客户说"再改改"，访客调参数再生成 → 同一会话自动追加为 v2/v3…，**旧版一字节不动**（可追溯的"账本"）。
3. 弹窗出现**历史版本条**（v1/v2/…），点任意版本号即回放该版全文，回放非最新版有提示。
4. 一键**复制只读分享链接**（`/s/<会话id>`）：发给老板/同事/客户，免登录打开即可看全部版本（最新在前）。
5. 管理后台新增**方案会话**页签：全站沉淀了哪些客户会话、各几版，一键跳分享页。

**设计要点**：
- 服务端 append-only 存储 `data/prd_sessions.json`（仿预约落盘套路，留最近 100 个会话防膨胀）——**首次引入服务端会话态**，但只做存储不上账号体系，无登录架构不变。
- 端点：`POST /api/prd-sessions`（存/追加，独立限流桶 30 次/时）、`GET /api/prd-sessions/<id>`（回放）、`GET /s/<id>`（服务端自渲染只读页，零新增依赖，正文 HTML 转义防注入）、`GET /api/admin/prd-sessions`（token 鉴权摘要列表）。
- 前端存档对用户零感知（生成成功即自动存），分享/回放按钮只在有存档后出现；AgentPRD 单文件内闭环，注册表与文案常量区零改动。
- 旧版永不覆盖 = agit"log 永不动、回放是派生视图"的直接对应。

**测试结果**：新增 test_prd_sessions **31/31**（存/追加/版本号递增/v1 未被覆盖/读取一致/404/空 prd 400/缺标题 400/未知 session_id 重开不炸/429/桶隔离/留尾 100/分享页 200+404+script 转义/admin 401+200+摘要无全文）；回归 test_agents 72/72、test_booking 28/28；build 过（index-BSRm4Twb.js）。真机：容器 Up、首页 200 引用新包、注册表 2 智能体、会话 POST→GET→分享页全链路 200、projects 200、dispatch 空任务 400 语义正确；冒烟测试会话已从生产数据清除。

**坑与教训**：
1. "留尾 100"的测试撞了限流（30 次/时打不满 100 条）——测试限流和留尾要分开验：循环里定期清桶。
2. `docker compose up -d --build` 后接 `sleep && ps` 会撞 exec 读超时（读超时≠执行失败，§三十一记过又遇）——部署与验证永远分两个脚本跑。
3. 服务端渲染分享页时正文必须 `html.escape`（测试里塞 `<script>` 断言转义生效），别信"数据都是我们自己生成的"。

**已知限制 / 后续建议**：
- 会话按"同一弹窗内"延续，关掉弹窗再开是新会话（下一片可做"最近会话恢复"）。
- 分享链接无过期/撤销机制；会话数据无管理端删除入口（误存只能改文件）。
- know-how 入库飞轮（会话→知识库→知识管家引用）是下一片，本切片只完成"攒起来"。
- 未做 agit 的 fork/分支（方向分叉）；触发词路由未动。

**改动文件**：app.py（4 端点+分享页模板）、src/AgentPRD.jsx（自动存档+版本条+分享按钮）、src/AdminSessions.jsx（新）、src/main.jsx（页签）、src/style.css（版本条样式）、tests/test_prd_sessions.py（新，31 断言）；服务器 backups/a4/（app.py+旧 dist）。
## 三十六、R1-R3 代码审计重构（2026-09-26）

**背景**：用户要求对全项目做代码审计——降耦合、抽重复、单一职责、提高内聚。量化盘点后锁定三处最大坏味：readError 在前端复制了 11 份、app.py 1184 行里方案会话 4 端点+分享页模板占了 ~200 行、限流三行样板在函数体里重复 8 处。原则：**公共 API（路由/入参/返回形状）零变化**，纯内部结构改善。

**R1 前端 readError 去重（commit 698daf7）**：
- 新建 `src/api.js`：留最富的 readError 实现（JSON error/message → HTML `<title>` 提取 → 透传文本），加 API_BASE/apiGet/apiPost/apiDelete/apiUpload。
- 11 个组件文件删本地副本改 `import { readError } from './api'`；main.jsx 的请求封装一并迁走。
- 冻结验证：所有函数签名与错误提取行为逐字保持（含 HTML 兜底与 HTTP 状态码文案）。

**R2 方案会话账本拆出 app.py（commit 68ee811）**：
- 新建 `prd_sessions.py`：Blueprint + 依赖注入（同 agents/runtime 模式），init(data_dir, load_json, save_json, rate_limited, require_admin) 注入共享设施；admin 路由在 init() 里动态注册（require_admin 到装配时才可用）。
- app.py 装配区三行接线：import → init → register_blueprint；HTTP 路由与数据形状与拆分前完全一致。
- 模块不 import app，依赖方向单向：app.py → prd_sessions → 注入的设施。

**R3 限流装饰器收敛（commit c50822c）**：
- app.py 新增 `@limiter(limit, window, bucket, message)` 装饰器（bucket 支持 `{view_arg}` 占位），6 处端点函数体内的三行样板换成装饰器：kb/upload、kb/ask、kb/feedback、admin/prd/generate、agents/dispatch、demo/booking。
- **语义保留两处例外**：agent run 两端点保持函数体内手写 rate_limited——先 404（未知智能体）后 429 的顺序语义是设计好的，不消耗未知 agent 的配额；admin/prd/generate 的 @limiter 放在 @require_admin **之下**，保住"先鉴权后限流"（401 先于 429）。

**测试结果**：全量 250 断言绿（test_agents 72 / test_booking 28 / test_prd 44 / test_prd_sessions 31 / rag 系列 75）；build 过（index-3EXUPZhK.js）。关键回归点：test_booking 的 429 用例依赖 demo_booking 桶，装饰器化后仍绿，证明桶机制等价。

**部署**：服务器 Dockerfile 补 `COPY source/prd_sessions.py .`（两套 Dockerfile 的 COPY 清单坑再+1）；备份 source+data 后上传 app.py/prd_sessions.py/dist，`up -d --build` 重建；独立验证脚本 **13/13**（含会话存/追加/v1 保留/分享页转义/401/404-先于-429/feedback 31 次触发 429）。验证脚本曾对 POST 会话用了 dict 形状的 result.prd 吃 500——**是我 payload 形状错了不是应用 bug**（契约里 result.prd 是 Markdown 字符串，前端复制/下载均按字符串用），改脚本后全绿；测试会话已从生产数据清除。

**改动文件**：src/api.js（新）、11 个组件文件、prd_sessions.py（新）、app.py（拆出+装饰器）、Dockerfile；服务器 backups/source.bak-20260926-*.tar.gz + data.bak-20260926-*.tar.gz。

**已知限制 / 后续建议**：
- app.py 仍有 ~1000 行，下一步可按"配置/鉴权/知识库/智能体/杂项"继续拆 Blueprint，但收益递减，先做功能切片。
- SPA 兜底路由会把"不存在的 /api 路径"也回 200 HTML——排障时看状态码会误判，要看响应体（本次验证脚本已按形状断言）。

## 三十七、A4.5 know-how 入库飞轮 + R4 后端拆分收尾 + README（2026-09-27）

**背景**：A4 攒下的方案会话要变成资产（老板的 know-how 沉淀诉求）；用户审代码提出两个质疑——app.py 千行像屎山、根目录文件乱。量化盘点（按域行数：kb 476 行占 45%）后定 R4 方案，用户批准"开拆"。

**A4.5 入库飞轮**：
- `POST /api/admin/prd-sessions/<sid>/ingest`（prd_sessions.py 内，require_admin）：取会话最新版方案，加来源标注（版本数/取哪版/指回分享页 url），`KB.add_text(doc_type="session", status="pending")` 进知识库待审——管理员入库 → 老板在「知识库」页签批准 → 知识管家可引用，**人工把关两道**。
- 幂等：会话落 `ingested={doc_id, ts}` 标记，重复入库 409 带原 doc_id，不产生重复文档。
- 前端 AdminSessions：每行「入库知识库」按钮 → 成功后变「已入库」徽标 + 提示去知识库页签批准；摘要列表加 `ingested` 字段。
- 知识库未装配（init 未传 kb）返回 503，测试打桩 FakeKB 验证调用契约。

**R4 拆分（公共 API 零变化）**：
- 新建 `kb_admin.py`：知识库管理域整体迁出（22 条路由 = 16 admin + 2 公开 stats/links + 3 友链 + eval），Blueprint + 依赖注入同 prd_sessions 模式；admin 路由用 `_ADMIN_ROUTES` 表在 init() 统一挂 require_admin 注册，省掉 15 处装饰器样板。app.py **1057 → 712 行**，路由 47 → 25。
- 消灭 `kb.py` 兼容层：app.py 直接 `from rag.store import KnowledgeStore` 等直连 rag 包，kb.* 引用归零。
- `clean_choice`（原 _clean_choice）与 `ALLOWED_KB_EXTS/MAX_KB_SIZE` 收口 kb_admin.py，app.py 反向 import（方向仍单向：app → kb_admin）。
- 根目录归整：5 个 SPEC + 2 份报告 + start.sh/watchdog.sh（Docker 化前的裸机遗物）→ `docs/archive/`；根目录只剩 DEV_LOG.md + 代码 + 配置。.gitignore 补 data/demo_bookings.json、data/prd_sessions.json（本机测试残留差点入库）。

**README**：按高星项目惯例新写——slogan/功能特性（门户/多智能体/管理后台三块）/技术栈表/项目结构树（含模块约定：依赖单向、init 注入、新域照抄 prd_sessions 模式）/快速开始/测试/Docker 部署/环境变量表/API 概览。

**测试结果**：全量 261 断言绿（test_prd_sessions 31→42，新增入库域 11 断言：503/401/404/200 契约/pending/正文取 v2/来源标注/409 幂等/摘要标记）；build 过（index-D6z4ayeQ.js）。

**改动文件**：kb_admin.py（新）、prd_sessions.py（+ingest）、app.py（拆出）、kb.py（删）、src/AdminSessions.jsx、tests/test_prd_sessions.py、Dockerfile、.gitignore、README.md（新）、docs/archive/（8 文件迁入）。

**坑与教训**：
1. mv/sed 前先核对真实文件名（"批次1"不是"批阅1"、"检索式"不是"检索与"），sed 锚点 `./` 要转义。
2. 本地测试文件 redirect 了路径，但更早轮次的残留（data/demo_bookings.json）还在裸奔——gitignore 覆盖所有运行时数据文件，git add -A 前必看 status。

**已知限制 / 后续建议**：app.py 仍 712 行（配置/鉴权/项目/预约/智能体/SPA），再拆收益递减；A5-MCP 桥（把 agents 暴露为 MCP server）待议。

## 三十八、A4 收尾：管理端会话删除 + 分享链接 30 天过期（2026-09-27）

**背景**：A4 的两个已知限制（会话管理端删除入口、分享链接过期机制）收尾，用户拍板"A4收尾"。

**后端（prd_sessions.py）**：
- `DELETE /api/admin/prd-sessions/<sid>`（init 内 require_admin 注册）：删会话含全部版本，分享页与 API 同时失效，未知会话 404。数据文件 append-only 的例外——删除是管理员的明确动作，不做软删。
- 分享链接过期：`SHARE_TTL_DAYS = 30`，`_is_expired()` 按 `updated`（最后一次版本追加）距今天数判断，解析失败视为未过期（不误伤）。`/s/<sid>` 过期返回 **410 + 过期页**（不含标题与正文，只提示联系售前顾问）；**API 回放不受影响**——过期只让对外链接失效，沉淀数据仍在账本里可回放/可入库。
- 管理摘要列表加 `expired` 布尔标记。

**前端（AdminSessions.jsx）**：每行加「删除」按钮（window.confirm 二次确认，红色 ghost 样式）；版本数列对过期会话显示「分享已过期」offline 徽标。build 出 index-B1uUtCzF.js。

**测试结果**：本地全量 273 断言绿（test_prd_sessions 42→54，新增 12：过期域 5 + 删除域 7——401/404/200/落盘减一/分享页 404/API 404/列表消失）；线上容器内验证 10/10（创建→分享页 200→列表带 expired→401/200 删除→410 过期页不泄正文→API 回放仍 200→验证数据清理）。

**改动文件**：prd_sessions.py、src/AdminSessions.jsx、tests/test_prd_sessions.py（部署仅 prd_sessions.py + dist，Dockerfile COPY 清单无变化）。

**坑与教训**：线上过期测试不走 mock 时间——直接改容器内落盘 updated 为 31 天前再请求，验证完整真实链路（含 _load_json 序列化）。

## 三十九、A5-MCP 桥：智能体暴露为标准 MCP 工具（2026-09-27）

**背景**：A4 全链路闭环后的下一个切片（借鉴 S-PMS 想法 #1）。目标：让 Claude Desktop / Qoder 等 MCP 客户端直接调用门户的售前方案师、知识管家，把平台变成"别家 AI 的供应商"。

**方案选型**：stdio 桥（`mcp_bridge.py`）跑在客户端本机，全部走门户公开 HTTP API——零服务端改动、不加端口、不碰鉴权，限流/校验/错误形状天然与服务端网页体验一致。远程 SSE/Streamable HTTP 留作后续候选（需要考虑鉴权面）。

**实现**：
- `mcp_bridge.py`：FastMCP（`mcp<2`，2.x 把 FastMCP 改名 MCPServer 且 API 大改，钉 1.x）。4 个工具：`list_agents`（GET /api/agents，瘦身 triggers/status）、`ask_knowledge_base`（POST /api/kb/ask，只回 answer/sources/intent）、`generate_prd_proposal`（POST /api/agents/prd-advisor/run，make_result 打平——result 上提 + _confidence/_refs 附加）、`dispatch_task`（POST /api/agents/dispatch 原样）。
- 传输层隔离：`_http(method, path, body)` 唯一 I/O 口，非 2xx/网络错统一收敛 `PortalError`（提取服务端 error 文案）；工具层把 PortalError 转成 `{"error": ...}` 返回而非抛异常（MCP 工具失败对客户端可读）。
- 依赖不入服务端 requirements.txt——桥只跑在客户端本机。

**测试**：tests/test_mcp_bridge.py 19 断言（离线打桩 _http）：入参映射/result 打平/错误收敛/_flatten_agent_run 边界/_http 真实 urllib 错误路径（HTTPError→带状态码、连接错→带门户地址）。**注意**：桥依赖 mcp 包，只能用项目 .venv 跑本文件（其他套件用 Anaconda 解释器）。全量回归照旧绿。

**E2E 实测**：MCP stdio 客户端（mcp 包 ClientSession）拉起桥 → initialize → list_tools 4 个 → call_tool('list_agents') 拿到 prd-advisor + kb-assistant 的 JSON（isError=False）。FastMCP 会把 list 返回拆成每项一个 text 块，客户端按块解析即可。

**坑与教训**：
1. 测试用例间污染：前面的用例 monkeypatch 了 `mcp_bridge._http`，错误映射用例忘了还原，测的是打桩不是真传输层——patch 全局函数的用例要保存/还原原引用（或用 fixture 隔离）。
2. FastMCP 打平 make_result 时 result 可能是非 dict（字符串），先判型再附加元数据，否则 `flat["_confidence"]` 对 str 赋值直接炸——测试抓到。
3. Windows GBK 终端打 emoji/中文必乱码：冒烟脚本统一 `PYTHONIOENCODING=utf-8` 或 ASCII 化输出。

**改动文件**：mcp_bridge.py（新）、tests/test_mcp_bridge.py（新）、README.md（MCP 接入节）、DEV_LOG.md。服务端零改动，无需部署。

## 四十、R5 后端再拆分：app.py 711 → 66 行纯装配区，最大文件 294 行（2026-09-28）

**背景**：用户不想再看到几百行的后端文件。R4 后 app.py 仍有 712 行（配置/鉴权/项目/问答/智能体/预约/SPA 全在一起），kb_admin.py 381 行。按既定 Blueprint+依赖注入模式再拆一轮，HTTP 路由与数据形状零变化。

**拆分结果**（一个文件一个变更理由，全部不 import app）：
- `core.py`（117）：共享基础设施——路径/凭据/DEFAULT_CONFIG/JSON 读写/getters/hash_password/verify_token/require_admin/_ask_limits/rate_limited/limiter。无路由。顺手删了死常量 MAX_UPLOAD_SIZE（定义后从未使用）。
- `portal.py`（213）：门户展示域——外观 config ×3、项目卡 CRUD ×3、探活心跳（check_alive/heartbeat_all/loop，线程启动收进 start_heartbeat() 由装配区显式调用）、probe。
- `qa.py`（195）：门户问答域——公开 kb/upload、WeKnora 会话映射、_ask_weknora、kb_ask_core、ask、feedback。init(kb) 注入知识库；kb_ask_core 仍由装配区注入 agents.runtime。
- `agents_api.py`（121）：智能体门面——admin prd/generate、agents ×4、_run_agent。init(kb)。
- `webapp.py`（101）：站点服务——login、图片上传/uploads、预约 ×2、SPA 静态。**不叫 site.py**（遮蔽标准库）。
- `kb_weknora.py`（107）：自 kb_admin 拆出 WeKnora 引擎转发 6 端点（独立变更理由：引擎对接），init(require_admin) 自挂 admin 注册。
- `app.py`（66）：纯装配区——创建 Flask app 与 KB、agents.runtime 注入（store/kb_ask）、各域 init+注册（一个 for 循环）、`__main__`。拆分前的模块属性通过 import 转出（公共 API 冻结）：`app._ask_limits`（同一对象）、app.hash_password、app.ADMIN_*、app.kb_prd、app.notify 等测试引用点零改动。

**测试兼容性处理**：唯一需要改的测试是 test_booking.py 的 `app.DEMO_BOOKINGS_FILE` → `webapp.DEMO_BOOKINGS_FILE`（patch 目标跟着实现走，断言零变化）。app.kb_prd/app.notify 的打桩是打在共享模块对象上，搬家无碍。

**验证**：全量 292 断言绿（11 套件）；路由总数 53 与拆分前一致；最大文件 kb_admin.py 294 行。文件清单：app 66 / core 117 / portal 213 / qa 195 / agents_api 121 / webapp 101 / kb_admin 294 / kb_weknora 107 / prd_sessions 283 / mcp_bridge 148 / notify 54。

**坑与教训**：Flask Blueprint 的 catch-all `/<path:path>` 与具体路由的匹配优先级由 Werkzeug 按特异性排序，与注册顺序无关——SPA 兜底路由搬进 webapp.py 不影响 /api/* 匹配（292 断言实证）。

**改动文件**：app.py（重写）、core/portal/qa/agents_api/webapp/kb_weknora.py（新）、kb_admin.py（拆出 WeKnora 块）、tests/test_booking.py（patch 目标）、Dockerfile（COPY 清单 +6）、README（项目结构树）。

## 四十一、A6 MCP 远程模式：服务端 /mcp 直出无状态 Streamable HTTP，客户端零安装直连（2026-09-28）

**背景**：A5 的 stdio 桥要客户端本机装 mcp 包 + 配 command，门槛高。A6 把智能体工具直接挂在门户上：任何支持 MCP 远程 URL 的客户端（Claude Desktop / Cursor / Qoder 等）填 `http://47.115.223.159:8804/mcp` 即可用，服务端零新增依赖（手写 JSON-RPC，不引 mcp 包）。

**实现**（mcp_endpoint.py，约 200 行，Blueprint + 装配区注册，同 R5 模式）：
- 无状态 Streamable HTTP：只实现 POST /mcp（GET/DELETE → 405），不要求 Mcp-Session-Id，notifications → 202 空；工具实现直接调内部函数（qa.kb_ask_core、agents.list_agents、agents_api._run_agent），不走 HTTP 回环、不与公开端点共享限流桶。
- 4 个工具与 A5 桥同名同参：list_agents（不限）/ ask_knowledge_base（10 次/分）/ generate_prd_proposal、dispatch_task（各 5 次/时），桶名 `mcp_tool_<name>`。
- 工具执行失败返回 `isError=true` 的 result（业务错误不污染协议层）；协议错误才用 JSON-RPC 错误码（-32700/-32601/-32602）。

**测试**：tests/test_mcp_endpoint.py 22 断言（initialize 协议版本回退、notifications、tools/list、tools/call 四工具、协议错误、限流 429）；全量回归 12 套件 314 断言全绿。

**坑与教训**：
1. initialize 不能无脑回显客户端的 protocolVersion——客户端发 "2099-01-01" 时必须回自己支持的版本（支持集 {2024-11-05, 2025-03-26, 2025-06-18}，不在集内回退 2025-03-26）。
2. Flask 返回值双重元组 500：`_rpc_error(...)` 已返回 (Response, status)，外面再 `, 429` 就成了 ((Response,200),429) → 500。状态码要么在 helper 里给，要么拆开写。
3. 远程 E2E 脚本两次踩自家坑：未知工具按协议应抛 McpError（客户端库转异常），断言要 try/except；工具返回刻意不带 status 字段（list_agents 只出 id/name/role/desc/caps/endpoint），断言别按网页 API 形状猜。

**部署与验证**：备份 data-preA6-20260928222938 → 上传 mcp_endpoint.py + app.py（MD5 两端核对一致）→ 服务器 Dockerfile COPY 清单加 mcp_endpoint.py（这次只动 app.py 那一行，没再踩 R5 双 COPY 行的坑）→ compose up -d --build。线上冒烟：/api/kb/stats 200、POST /mcp initialize 正常、GET /mcp 405。远程 E2E（本机 .venv 标准 MCP 客户端 → 线上 /mcp）8/8：initialize、4 tools、list_agents 实数据、业务错误 isError、未知工具 -32601。

**改动文件**：mcp_endpoint.py（新）、app.py（注册 + 注释）、tests/test_mcp_endpoint.py（新）、Dockerfile（COPY +1）、README（MCP 接入节改为远程/stdio 双方式）、DEV_LOG.md。commit 4d34601。

## 四十二、设计模式审计 + 仓库布局整理：前端迁入 frontend/、portal 探测去重（2026-09-29）

**背景**：用户要求按 design-patterns skill 逐项审计后端是否符合设计模式、不许有屎山；并指出根目录前后端混居"乱"。审计结论：8 项判定全符合（装配区+依赖注入替代单例、Decorator 收敛鉴权/限流、Strategy+Registry 三注册表、AgentBase 模板方法、注册表+planner 路由、kb_ask_core 门面、WeKnora/MCP 适配器、无过度设计），唯一坏味道是 portal.py 两份 ~45 行探测样板。

**改动**：
- portal.py 213→189 行：提取 `_request_probe(url, method, timeout)` 返回 (ok, status, err)，check_alive（5xx 换方法重试）与 probe_url（5xx 立即返回）各自保留策略差异——公共行为不变，差异不上提到 helper。
- 前端迁入 frontend/（git mv 保历史）：index.html/vite.config.js/package.json/src 全进 frontend/；vite outDir 改 `../dist` 保持 Dockerfile COPY dist/ 与服务器部署路径零变化；.dockerignore 改排除 frontend/；README 结构树与构建命令同步。根 node_modules（46MB 旧布局遗留）已删。
- 杂项：mcp_endpoint.py 函数内 import 提顶；rag/registry.py 头部误挂的 DEPRECATED 回退网标记删除（Registry 是活跃基础设施，标记误导审码）。

**验证**：前端 frontend/ 下 npm install + build 成功（产物 ../dist）；Python 全量回归 12 套件 314 断言全绿。commit 3b966f6 已推送。

**坑与教训**：仓库里 package-lock.json / pnpm-workspace.yaml 从未入版本控制（npm 兼容产物），git mv 会报 not under version control——迁移前先 `git ls-files` 分清 tracked/untracked。

**部署已完成（2026-09-29 深夜）**：失联原因= ECS 实例重启（up 1 min，容器 compose 自启策略生效、数据卷无损，非本项目代码问题）。服务器恢复后上传三文件（MD5 两端核对一致）+ compose 重建；冒烟：外网 stats/index 200、/mcp tools/list 正常、容器日志无 error/traceback、远程 MCP E2E 8/8。

## 四十三、知识库开源语料扩充：政策/开源文档批量采集 10 篇进 WeKnora（2026-09-30）

**背景**：老板反馈"知识库可以换成优质开源的知识库"。澄清两层含义：引擎层已是开源 WeKnora（可演示）；语料层原为 7 篇知网论文（版权合规风险 + 学术偏重）。按「可商用合规等级」制定语料清单（政府公文/开源软件文档/CC 内容三梯队），第一批自动采集 10 篇。

**清单与合规**（docs/corpus/urls.json，本地 curl 逐条验活）：国家政策 6 篇（十四五智能制造发展规划、智能制造标准体系指南、新一代 AI 规划、数字中国规划、数字经济规划、工业互联网行动计划，均 gov.cn 公文，著作权法第五条豁免）+ 省级 1（AI+制造专项行动实施意见湖南全文）+ 部委通知 1（中小企业数字化转型城市试点）+ 开源文档 2（WeKnora GitHub、Dify docs，Apache-2.0）。死链淘汰 4 条（含 gov.cn 2016 旧规划 404、nda.gov.cn 不可达、RAGFlow docs 是 JS-SPA 空壳）。国标全文明确不入库（在线阅览≠授权复制）；知网论文维持现状待降级内部参考。

**实现**（docs/corpus/ingest.py）：容器内跑，调 http://127.0.0.1:8804/api/admin/kb/crawl（WEKNORA_ENABLED=true 自动走 WeKnora，正是线上问答实际读的库）；幂等——已提交 URL 记 /app/data/corpus_ingested.json 台账，重跑跳过；每条间隔 3 秒；失败清单落 /tmp/corpus_fail.json。

**结果**：10/10 提交成功，9 条 completed、1 条（GitHub 页）processing 稍后自转；WeKnora 文档 7→17。端到端验证：公开问答「十四五智能制造发展规划的发展目标」→ engine=weknora、17 处引用、答案为规划原文要点。

**坑与教训**：
1. 容器外算 token 必须双拼 SECRET_KEY（hash_password 会再追加一次）——脚本第一版 401 十连败；
2. ssh_upload 后本地再改文件不会自动同步，docker cp 前要重新 upload（第二次 401 的原因）；
3. 台账写盘代码里 `{r["url"] for r in ok}` 的 ok 条目没带 url 键——幂等台账崩在最后一步，手工用 urls.json 补写；
4. Windows Git Bash 里 curl -d 直接带中文会以 GBK 发出，服务端解码后变成"请输入问题"——UTF-8 JSON 落文件用 --data-binary @file。

## 四十四、A7 订单机器人上线 + 首个企业定制方案交付（2026-10-10）

**背景**：老板转来一份制造企业真实需求（金蝶 K3 WISE 12.1 无 API、图纸分散无 PDM、订单靠邮件/网页人工抓取、手工对账 3-5 天、50 间接人员），问平台上有没有匹配案例。盘点 13 张项目卡：知识库问答/智屏/高科 MES/多智能体编排强匹配；订单机器人、对账助手为空白，决定按注册表模式二开订单机器人补上。

**A7 订单机器人**（agents/order_catcher.py，第三个 live 智能体）：粘贴订单原文（邮件/网页询盘/聊天记录）→ LLM 强制 JSON 抽结构化工单（客户/品名/数量/交期/联系方式/备注/缺失字段）。解析失败收敛 RuntimeError(502)、入参校验 ValueError(400)、LLM 异常收敛 502；置信度三档（客户+产品齐=0.8/有缺失 0.6/不全 0.3）。前端新增 AgentOrder.jsx（ui=order 分流，复用 prd-* 样式零新增 CSS）；注册表顺序 prd→kb→order；planner 触发词「订单/抓单/询盘/下单/漏单」。

**测试与部署**：tests/test_order_catcher.py 26 断言（打桩 chat + 桩 has_api_key 解本机无 key 的 503）；全量回归 13 文件 340 断言绿（test_agents/test_mcp_endpoint 两处「预期智能体集合」断言更新为三个，属有意变更）。服务器 compose 重建上线，docker build 超出 SSH 会话时限 → nohup 后台跑。

**PRD 实测交付**：以该企业画像（K3/ISO/50 人）调 /api/admin/prd/generate（引导模式），知识库接地 10 条、qwen-plus，产出 8.6 千字 PRD。AI 编造的占位数据（漏单率 3.7%「据客户访谈」、计划达成率 78%、错误日期）已在交差文档中修正/标注待基线测量；文档落 docs/proposals/。

**浏览器实测抓出三修**（aab2f6d）：① LLM 把无年份交期猜成 2023 → prompt 改为保留原文写法；② AgentOrder 未合并外层 confidence 显示「—」；③ 首页 hero「2 个智能体已上线」写死 → liveAgents.length 动态化。复验：置信度 60%、交期「12月20日」、首页「3 个」。

**坑与教训**：
1. evaluate_script 的 function 参数必须是箭头函数字符串，裸语句报 SyntaxError；
2. trigger 关键词别用「PO」这类短英文串——route_task 是子串匹配，"po" 会命中 "process/report"；
3. docker compose up --build 的 removal 竞态报错（"already in progress"）是瞬态，容器最终 Up 即有效。

## 四十五、A8 订单邮件自动捕获：IMAP 轮询 → 订单机器人抽取 → 管理端账本（2026-10-11）

**背景**：A7 订单机器人只能"粘贴抽取"，客户最痛的是漏单发生在"没人去粘贴"的环节。A8 补上自动化闭环：配置一个企业收件邮箱，平台每 5 分钟 IMAP 轮询新邮件，正文自动送订单机器人抽取，结构化工单进管理端账本等人工确认。灵感来自 OpenMuse（CopilotKit 的个人智能体模板）的 agent computer 模式——学它的持久任务+人工接管理念，不引入它的 TS 栈与云依赖。

**实现**（order_mail.py，Blueprint+依赖注入，同 prd_sessions 模式）：
- 轮询：daemon 线程（同 portal.start_heartbeat 模式）每 300s 巡检，enabled 才真连；UID 增量拉取（`UID last+1:*`），UIDVALIDITY 变化自动重扫全箱，取信用 BODY.PEEK 不改邮箱已读标记；
- 去重：RFC822 Message-ID，缺失退回 from+subject+date 哈希；
- 抽取：直接复用注册表 `get_agent("order-catcher").run()`，order_catcher.py **零改动**——A7 的抽取链（校验→LLM→解析→置信度）原样生效；
- 不丢信：抽取失败记 error 账（含原文摘录）供人工补录，空正文记 skipped；
- 存储：data/order_mail.json（口令只写不回显，接口永不返回 password）、order_captures.json（append-only 留 500 条）、order_mail_status.json（轮询状态与配置写入解耦）；
- 端点（全 admin）：GET/POST /api/admin/order-mail（配置）、/test（试连）、/fetch（手动拉）、/captures（账本）、/captures/:id（确认/忽略流转）；
- 前端：AdminOrderMail.jsx + 管理后台「订单捕获」页签（配置表单+测试连接+立即拉取+账本列表）。

**测试**：tests/test_order_mail.py 38 断言全绿（FakeConn 假 IMAP 服务器 + FlakyAgent 抽取桩，覆盖增量/去重/UIDVALIDITY 重扫/error 账/skipped/口令不回显/状态流转/401-400-404-502-503）；全量回归 14 文件 378 断言绿。

**部署**：备份 data → tar 上传 → nohup compose build → MD5 双端核对（app.py/order_mail.py/dist js 一致）→ 冒烟（home 200、注册表三智能体、order-mail 端点 401 鉴权正常、容器日志干净）。服务器 Dockerfile 单独维护 source/ 前缀（两套目录约定），本地 Dockerfile 同步加 order_mail.py。

**坑与教训**：
1. fetch_once 增量语义依赖"传入配置带 last_uid"——单测若每次传裸 dict(CFG) 就测不到增量路径，必须读回已存配置（读回的才是生产真实路径）；
2. int(b"123") 在 Python 3 可用（bytes 直接转 int），IMAP 返回的 bytes uid 无需 decode；
3. FakeConn 的 uid search 必须模拟真实语义（参数被忽略返回全部 uid 也行，但断言增量时要靠 last_uid 过滤，别把桩写成"自动增量"）。

## 四十六、A9 对账助手智能体（2026-10-13）

**背景**：OpenMuse 分析的优先级清单第三项（前两项 PRD 实测、订单机器人已上线）。财务月末人工逐笔核对银行流水与台账费时易漏，与订单机器人同属"制造企业运营空白"场景。目标：粘贴流水 + 台账 → AI 逐笔比对给出匹配建议 + 差异报告，**只给建议不给结论**——疑似项必须人工确认后才能入账。

**实现**（agents/reconciler.py，同 order_catcher 模式，第四个 live 智能体）：
- 入参：statement 银行流水（必填，别名 text，12000 截断）+ ledger 台账（可选，8000 截断）；无台账则只做流水侧归类（matched/suspected 留空）；
- LLM 强制 JSON 五段输出：matched（匹配对+依据）/ suspected（疑似+原因+人工核对要点）/ unmatched_bank / unmatched_ledger（未达账双边清单）/ suggestions（建议分录，未达项写待处理不编造）；金额一律保留原文写法；
- 置信度按**实际列表长度**计算（0.8 全平账 / 0.6 有匹配但有疑似或未达 / 0.3 无匹配）——不信任 LLM 自报的 summary 计数，首版用 summary 值被测试当场抓出；
- 解析失败收敛 RuntimeError（502）、入参校验 ValueError（400），同 A7 契约；
- 前端 AgentRecon.jsx（ui=recon 新弹窗类型，main.jsx 四路分流），复用 prd-* 样式零新增 CSS；触发词 ["对账","流水核对","核销","未达账","银企"]，注册表顺序 prd → kb → order → recon。

**测试**：tests/test_reconciler.py 29 断言全绿（chat 桩覆盖：全平账 0.8 / 疑似 0.6 / 全未达 0.3 / 坏 JSON / 夹带文字 / 坏类型兜底 / ValueError / RuntimeError）；三个测试文件的注册表精确集合断言同步更新为四智能体；全量回归 15 文件全绿（332 pytest 式断言 + 5 个 pytest 套件）。

**部署**：agents/ 整目录 COPY，两套 Dockerfile 均零改动；备份 data-preA9-20261013110834.tgz → tar（agents/+dist/）上传 → MD5 双端一致 → nohup compose build → 冒烟（home 200、/api/agents 四智能体、空流水 400、外网 200、日志干净）。

**坑与教训**：
1. 触发词是子串匹配，测试文案要含**连续**触发词——"对一下账"不命中"对账"，dispatch 测试两次才通过（A7 的"别用短英文串"教训的中文版）；
2. 置信度这类平台自算的指标不要采信 LLM 返回的计数，一律从结构化列表重算——测试用"列表已清空但 summary 还是旧值"的桩设计正好抓到这点；
3. vite 多次构建会在 dist/assets/ 残留旧 hash 文件（index.html 只引用新的），无功能影响，可在某次部署时顺手清一次。

## 四十七、A10 审批/留痕中间层（2026-10-15）

**背景**：OpenMuse 分析的优先级清单第四项（学 durable tasks 模式，不搬码）。此前智能体产出（订单工单/对账建议）只能看不能用——没有"AI 建议 → 人工批准 → 落库执行"的闭环，ISO 可追溯停留在话术。目标：公开端把智能体产出提交为待审批事项，管理端批准/驳回，全流程 append-only 留痕。

**实现**：
- 后端 approval.py（Blueprint+注入，同 prd_sessions/order_mail 模式）：公开 `POST /api/approvals {agent_id, payload}`（服务端跑 agent.run，产出与原始 payload 一并存档）；管理端 GET 列表（瘦行不含 payload/result/trail，最新在前 cap 200）/ GET 详情 / approve / reject；存储 data/approvals.json，留最近 500 条；
- 留痕设计：trail append-only（submitted → approved/rejected 各一条），已决事项再决策返回 409 已决，**无删除接口**（审计不可变）；驳回必须填理由（400），驳回理由入 trail；每条记录含 confidence、source、decided_at；
- 限流语义修正：公开提交 5 次/小时/IP，且**先校验后限流**——agent 404/不可用不占额度（agents_api 同款手写 rate_limited，不用 limiter 装饰器包全视图）；
- 前端：AgentOrder.jsx / AgentRecon.jsx 结果栏加「提交人工审批」按钮（成功绿字提示编号），管理后台新增「审批留痕」页签 AdminApproval.jsx（列表 + 展开详情：result JSON、trail 时间线、驳回弹窗必填理由）。

**测试**：tests/test_approval.py 33 断言全绿（StubAgent 桩隔离真实 LLM；覆盖提交/404/400/503/agent 异常不落账/瘦列表/详情 trail/批准后 409 不可变/驳回空理由 400/限流 404 不占额度+第 6 次 429/_summarize 单测）；全量回归 16 文件全绿（365 pytest 式断言 + 5 个 pytest 套件）。

**部署**：备份 data-preA10-20261015104508.tgz → tar（approval.py+app.py+dist/）→ MD5 双端一致 → **服务器 Dockerfile 第 9 行显式 COPY 清单补 source/approval.py**（R5 教训重演，这次部署前主动抓住，备份 Dockerfile.preA10）→ 容器重建 → 冒烟（home 200、/api/admin/approvals 401、幽灵 agent 404、空 payload 400、日志干净）。

**浏览器 E2E**（线上真 LLM）：订单机器人抽取真实订单 → 结果置信度 60%、缺 order_no 提示 → 点「提交人工审批」→ 绿字"已提交人工审批（编号 5e881ecd7f613a6f）" → 服务器 data/approvals.json 落库核对：status=pending、trail[0].action=submitted、payload 留档。

**坑与教训**：
1. limiter 装饰器包全视图会让 404/400/503 这类**无效请求也占限流额度**——测试跑到第 6 次请求被 429 误伤才暴露；"先校验后限流"的端点用手写 rate_limited（core.limiter docstring 早写了这条，这次真踩到）；
2. 服务器 Dockerfile 显式 COPY 清单第三次踩中（R5/A8 之后）：新增后端模块必须在两套 Dockerfile 各补一行，部署前核对清单应固定为 SOP；
3. 测试桩隔离要包住**整个**提交调用——只在断言段 stub、提交段走真 agent，会因真实 agent 检查 API key 而 502（StubAgent 上下文管理器把 run 替换 + has_api_key 打桩都收进 with 块）。

## 四十八、小项批：分享页访问统计 + 知网论文降级 + WeKnora 掉线恢复（2026-10-15）

**分享页访问统计**：/s/<sid> 成功打开时计数 +1 并记 last_viewed（404/410 不计），随会话账本持久化；管理端列表回显 share_views/last_viewed，AdminSessions.jsx 加「分享访问」列。tests/test_prd_sessions.py +5 断言（两次访问 +2 / 404 不计不落盘 / 管理端回显），54→59，全量 16 文件 370 绿。

**知网论文降级内部参考**：WeKnora 17 篇文档中 7 篇知网论文（01–07 编号 PDF，版权不属本站）经清单核对后从公开库删除，删除前元数据备份服务器 backups/weknora_docs_pre-cnki-downgrade-20261015.json；公开库剩 10 篇合规语料（政策公文 8 + 开源文档 2）。收录原则固化到 docs/corpus/README.md（公开层/内部参考层/收录三条原则，国标全文不入库）。

**事故：WeKnora 容器掉线**：浏览器验证中发现公开知识问答 502——weknora-app/docreader 两容器未运行（docker ps 无记录，疑似此前某次维护 docker compose down 后未起）。docker compose up -d 拉起，健康后问答恢复 200；两容器 restart 策略固化为 unless-stopped 防复发。教训：门户问答强依赖 WeKnora，其容器不在本项目 compose 管辖内，巡检项应包含 weknora 容器状态（portal 心跳目前只探本项目服务）。

**待人工点验**：管理后台「方案会话」删除按钮（无凭据不做登录自动化）——登录后删一条测试会话，确认列表移除、分享页 404。

## 四十九、A9 增强：对账文件上传解析 + ingest.py 双 bug 修复（2026-10-17）

**文件上传解析**（对账助手从"只能粘贴"到"能吃银行导出文件"）：
- agents/reconciler.py 新增 parse_upload(filename, data)：CSV/TXT 用 stdlib（编码依次试 utf-8-sig/gbk/utf-8/latin-1，覆盖 Excel 导出 BOM 和老网银 GBK），XLSX 用 openpyxl（read_only + data_only 取显示值，收进 requirements.txt）；单元格以制表符连接、空行丢弃，2000 行 / 12000 字符双截断（防止整份年度流水灌给 LLM）；
- agents_api.py 新增公开端点 POST /api/agents/reconciler/upload（multipart），限流 20 次/分/IP 独立桶 recon_upload，解析在 agents 包、本模块只管 HTTP 门面（同 run 端点分工）；
- 前端 AgentRecon.jsx 流水/台账两个输入框各加「📎 上传 CSV/Excel」按钮，解析结果回填文本框（已有内容则追加，可混用粘贴+上传）；
- tests/test_reconciler.py +10 断言（33→39，CSV utf-8-sig/GBK/xlsx/类型拒绝/空文件/HTTP 全链路），全量 16 文件 375 绿。

**坑**：openpyxl 的 Workbook 不支持 with 上下文（和常见的误记相反），用 try/finally close()；只有表头行的 CSV 会把表头当数据行返回——测试改为真空文件验证"没有可读取的数据行"。

**ingest.py 双 bug 修复**：①URLS 打开的路径是字符串字面量（os.path.join 整段被写进引号里），运行即 FileNotFoundError；②账本读取 r["url"] 对缺键记录直接 KeyError——改 .get + isinstance 过滤。此脚本只在采集时容器内手动跑，改动无需部署。

## 五十、A8/A9 增强批收官：邮件附件抽取 + 分享统计图表 + 网页抓单（2026-10-17）

**背景**：老板说"把候选都做了"，一口气清掉 DEV_LOG 记录的全部三项候选增强。

**① 邮件附件抽取**（A8 增强）：order_mail.py 新增 _attachment_text(msg)——IMAP 拉信时附件一并解析：PDF 用 pypdf 抽前 20 页文字层（空白即判定扫描件，标注"OCR 暂不支持"），xlsx/xlsm 用 openpyxl（read_only+data_only），csv/txt 四编码链（utf-8-sig/gbk/utf-8/latin-1），图片/超 5MB/解析失败均给明确 note 不炸轮询；附件文本并入正文喂订单机器人（共享 12000 字符截断）。上限 5 附件 / 5MB 防滥用。tests/test_order_mail.py +9 断言（40→45）。

**② 分享访问统计图表化**（小项②）：prd_sessions.py 新增 GET /api/admin/share-stats——近 30 天按日序列 + Top5 热门方案（删除会话显示"（已删除）"），数据落 data/share_stats.json（by_day/by_sid 双维度）；AdminSessions.jsx 加 SVG 柱状图（14 天窗口、悬停看数、30 天总量、Top3 🔥 榜）。tests/test_prd_sessions.py +6（59→65）。

**③ 网页抓单**（A8 增强③，浏览器 worker 思路）：客户订单只在他们自己的门户网站时，管理端配置网页来源 → 抓取渲染文本 → 复用订单机器人抽取 → 复用捕获账本（source=web）。新模块 web_capture.py（Blueprint+注入，同 order_mail 模式）：抓取双引擎——环境装了 playwright 则真浏览器渲染（JS-SPA 门户可抓），缺省 requests+BeautifulSoup（服务端渲染门户零新增依赖），engine 字段回显；内容未变（sha256 指纹）不重复入账；管理后台新「网页抓单」页签（AdminWebCapture.jsx：来源 CRUD + 立即抓取 + 状态回显）。捕获账本写入抽公共函数 order_mail.append_capture（两个 worker 共用，最近 500 条）。主镜像不装 Playwright（chromium ~400MB，需要 JS-SPA 抓取时按需 pip install playwright && playwright install chromium）。tests/test_web_capture.py 新增 29 断言。

**质量**：全量 17 文件 477 断言绿；前端构建通过。

**坑**：网页抓单测试里注入 wc._data_dir 不够——账本经 order_mail.append_capture 写入，测试须同时把 om._data_dir 重定向到临时目录（依赖注入的模块边界在测试里的体现）。

## 五十一、场景分镜师 + 上架物料流水线（A11，2026-11-11）

**起因**：老板要上架淘宝/京东并做社媒推广，痛点是「客户咨询多，但缺实际案例、效果数据、操作/宣传视频」。对齐后的边界：工作流以**产品**为单位、效果数据靠**自动跑内置样例统计**、视频环节**只出分镜脚本**（录制人工）、成品**只在管理后台出包**。

**场景分镜师（第五个 live 智能体）**：agents/scene_director.py——品牌/行业一句话 → LLM 强制 JSON 分镜脚本（4-8 场景、按镜头飞行叙事顺序、每场景附等距静帧绘制提示词 + 无切剪镜头衔接说明）；超 8 个截断、不足 4 个置信度降 0.5；前端 AgentScenes.jsx（ui=scenes 第五路分流）。24 断言，另把 4 个旧测试里的「四个 live」断言统一改为五个。

**上架物料流水线 listing.py**（Blueprint+注入，四阶段 durable workflow）：
1. health 体检——产品已注册 / 引擎 available() / 样例集齐备；
2. metrics 实测——每产品内置 3 组真实制造场景样例，逐个真跑 agent.run()，统计成功率、平均置信度、输出完整度（非空字段占比）、平均耗时，样例明细只留一行摘要；
3. copy 文案——把实测数字喂给 LLM 出商品标题/一句话卖点/核心功能/操作说明/应用场景/客户画像，提示词明写「卖点必须与实测数据一致，不许编造」；
4. storyboard 分镜——直接复用场景分镜师智能体出宣传视频镜头脚本。
后台 daemon 线程逐阶段写回 data/listings.json（留 100 条），体检或实测不过即整单 failed 且后续阶段标 skipped；文案/分镜失败只记本阶段，不影响整单完成。人工闸门 approve/reject（驳回必填理由、已决 409 不可重复），通过后 GET /api/admin/listings/<id>/export 下载物料包 Markdown（体验地址 + 数据表 + 文案 + 分镜 + 审批留痕 + 「样例实测非客户产线数据」口径免责）。管理后台新「上架物料」页签 AdminListing.jsx：选产品→生成（running 时 1.5 秒自动轮询进度）→详情四段展示→审批→下载 .md。46 断言，全量 19 文件 567 绿（部署前复跑，0 失败）。

**坑**：
1. 打桩要打在**模块属性**上（sd.chat / oc.chat / ls.chat），打在实例属性 ag.chat 上不生效——agent 内部调用的是模块顶层 import 进来的名字；
2. 打桩后耗时统计必然为 0，断言别写「正数」，写「整数且 ≥0」；
3. 硬闸门（体检/实测）与软阶段（文案/分镜）的失败语义必须分开：前者整单 failed + 后续 skipped，后者只记本阶段，否则一个文案抽风就把跑好的实测数据一起废掉。

**部署与线上实测**（2026-11-11，本批与上一批 38597bb 一同上线）：ECS 恢复后按 SOP 备份（Dockerfile + data 整目录 tar）→ 补服务器 Dockerfile 第 9 行 COPY（source/web_capture.py、source/listing.py）→ 校验 source/requirements.txt 与本地字节一致（pypdf / beautifulsoup4 / openpyxl 齐备）→ 打包上传（md5 双端核对）→ `docker compose up -d --build`。线上验证：容器 healthy，`/api/agents` 返回五个 live；上架物料真跑 order-catcher 全流程（体检 3 项通过 → 样例 3/3 成功、成功率 100%、平均置信度 50%、完整度 67%、平均 2946ms → 文案六段 → 分镜 7 镜，全程 43 秒），审批通过后物料包 Markdown 导出正常（含体验地址、数据表、免责口径、审批留痕）；网页抓单登记 example.com 后真抓成功（engine=requests 兜底，镜像未装 Playwright），第二次抓取内容未变化按预期 skipped，测试账本已清理。另：运行时账本（订单捕获/邮箱口令/网页来源/审批/物料）补进 .gitignore，防客户原文入库。

## 五十二、五份上架物料包出齐 + WeKnora 失联三周复盘（2026-11-11）

**做了什么**：按上架流程把五个 live 产品逐个生成物料包（体验地址 + 实测数据表 + 商品文案 + 分镜脚本 + 审批留痕 + 口径免责），成品在 F:\deliverables\上架物料_20261111\。实测口径统一为「每产品 3 组内置样例真跑」，全部 100% 跑通，差异在耗时与置信度：

| 产品 | 平均耗时 | 平均置信度 | 输出完整度 |
| --- | --- | --- | --- |
| 售前方案师 | 97.9 秒 | 30% | 83% |
| 知识库问答 | 10.5 秒 | 70% | 100% |
| 订单机器人 | 2.9 秒 | 50% | 67% |
| 对账助手 | 10.6 秒 | 50% | 76% |
| 场景分镜师 | 39.9 秒 | 80% | 100% |

**顺手抓出一个三周事故**：知识库问答第一轮实测三条样例全红，硬闸门直接把整单打回 failed——报 WeKnora 不可达。查容器：weknora-app / weknora-docreader 已 Exited 三周（10-17 那次 ECS 失联起就没起来过），意味着这段时间公开问答一直在报错而没人知道。根因不是 compose 写错：weknora-lite/docker-compose.yml 里两个服务都写了 `restart: unless-stopped`，但**在跑策略之前创建的旧容器不会被 `up -d` 更新**（Start 只启动、不重建），inspect 出来仍是 `restart=no`。修复用 `docker update --restart unless-stopped` 直接改现有容器（不重建、无停机），已验证 healthy。

**教训（比 DEV_LOG #42 那条更具体）**：
1. 巡检要看**运行时的 restart 策略**（docker inspect），不能只看 compose 文件里写了什么——配置写了不等于生效；
2. 硬闸门这次的价值体现出来了：物料流水线第一次真跑就把下游依赖掉线暴露出来，否则我们会拿着一份「知识库问答成功率 0%」的空白物料包上架，或者更糟——凭上次的旧数据上架；
3. WeKnora 的可用性应进 A11 体检阶段（health 现在只查 agent.available()，available() 只看 API Key，不看引擎是否可达）。下一步可把「依赖服务可达」纳入 health 检查项。

**待办**：知识库问答的物料包要在管理后台重点复核（数据是刚恢复后才跑出来的）；售前方案师 98 秒的耗时要在商品页写成「约 1.5 分钟出一份定制方案」，别让客户以为是秒出。

## 五十三、A12 示例先行：客户点进体验先看到一条真结果（2026-11-11）

**起因**：老板提出「智能体点体验时能不能先看示例，不然客户不知道怎么用、生成出来是什么玩意；不知道底细凭什么付钱」。对齐后定下四条口径：示例来源=**真跑一次存快照**（不许手写）、展示位置=**体验弹窗内「看示例」**、条数=**每产品两条（常规 + 缺字段）**、维护=**管理后台挑选**。

**做了什么（六片）**：
1. 实测留档：listing.py 实测阶段每跑完一组样例，把输入与完整输出按（产品, 样例序号）写进 data/showcase_candidates.json，同序号覆盖不膨胀——候选池是示例的唯一来源。
2. 后台挑选：新增 showcase.py（Blueprint + 注入，跟 approval/listing 同一套路，不 import app），GET/POST /api/admin/showcases 只能从候选池取，标签写死「常规」「缺字段」两格；AdminListing.jsx 在产品实测详情里加挑选区。
3. 公开 API：GET /api/agents/<id>/showcases 只回 label/input/output/confidence/coverage/latency_ms，内部键（样例序号、来源 job）在 _public_view 里剥掉；后台没挑过时回落到出厂种子 data/showcases_seed.json（新环境也不空着）。
4. 弹窗展示：新增 frontend/src/Showcase.jsx（示例选择条 + 一行「本例是内置样例实测输出」说明）。关键取巧：示例快照直接塞进各弹窗原有的 result 状态，产品自己的渲染器（工单表 / 三堆分组 / 镜头列表 / 带出处答案 / Markdown 全文）原样跑，不新写一套展示、不加 CSS。
5. 一键回填：示例下方「用这条试试」把该例输入写回输入框（含切模式），客户看完示例照着再跑一遍。
6. 线上落地：ECS 上跑「上架物料」实测填满候选池（16 条），按内容挑 10 条，导出出厂种子入库。挑选按内容不按序号——知识管家的 1、2 号样例也是拒答，只有 3 号是有出处的实质回答，4 号「查不到就明说」正好当缺字段。

**顺手抓出六个客户可见缺陷**（都是拿真实例照出来的，手写示例照不出来）：
1. 知识问答正文里全是 resource://xxx 图片标记——那是 WeKnora 内部协议浏览器取不到，前台又是纯文本渲染，等于逐行乱码。qa.py 新增 _WK_IMG_RE，只清非 http(s) 的图片，http(s) 原样保留。
2. 引用来源重复刷屏：一篇文档常被切成多段引用，旧口径按段计数，「引用 N 条」虚高。qa.py 抽 build_sources 按标题去重（和旧链路 rag.intents._dedup_sources 同口径），rag/prd.py 的 _extract_sources 按（标题, 链接）去重。修完示例里 8 条引用互不相同。
3. 订单机器人「常规」示例本身缺订单号，工单缺一块却对外宣称常规场景——给 listing.py 的内置样例补上 PO-2026-1105，该条示例实测字段齐全度 86%、置信度 80%（三组样例平均齐全度仍是 67%，因为另两组本来就是故意给的残缺原文，这不属于缺陷）。
4. 示例摘要把 mode=guide/normalize 这种程序开关直接展示给客户看。Showcase.jsx 的 brief 加 SKIP_KEYS，只留业务文字。
5. 缺失字段标签显示的是工单 JSON 的英文键名。AgentOrder.jsx 加 FIELD_CN 翻成中文（后端契约不动，只在出口翻译）。
6. 售前方案师的规范化示例「用这条试试」没回填「客户原始需求」，等于只填了一半。AgentPRD.jsx 补 setRaw。

**坑**：
1. 修数据边界比修展示更划算：图片乱码和来源重复都改在 qa.py / rag/prd.py 出口，线上真实问答一起受益，不只是示例好看。
2. 镜像里的旧 bundle 会骗人：删掉源文件后如果只 up -d 不 --build，旧 index-*.js 还在镜像里，浏览器缓存一刷新就误判「已修好」。每次改前端都要重建 + 核对镜像内 assets 清单。
3. 出厂种子和线上定稿是两个文件：本地与服务器只比 md5 不够，要把线上 showcases.json 的 md5 一起看——本次就是种子落后一轮（还是修乱码前的输出），拿定稿覆盖才对。
4. 候选池、定稿都进 .gitignore，只有出厂种子入库：前两者含实测时序与客户使用痕迹，种子是审过的对外内容。

**红线**：示例内容只能由 listing.py 的 SAMPLES（全虚构公司、全虚构联系方式）真跑派生；接口层禁止读 order_captures / web_sources（那是客户真实原文）。

**质量**：新增 tests/test_qa_answer.py（11 断言，覆盖引用标记清除、非 http 图片清除、http 图片保留、来源去重、空输入边界）；tests/test_prd.py 的接地夹具改成同文档两段命中，断言改成 hits 计段数、sources 去重到 1 条。全量 21 文件 608 断言 0 失败。五个弹窗均在线上真实浏览器逐个点验：示例条渲染、原生结果渲染（工单齐全度 86% / 对账差异三组 / 6 个镜头 / 引用 8 条 / PRD 11 节目录 + 全文 7546 字）、示例态下「提交人工审批」置灰且 title 说明原因、复制/下载/分享在示例态隐藏、回填后字段与模式正确。

**待办**：知识库语料的标题还是裸文件名（t20260108_33888603.html、content_5211996.htm 这类），对外显示不体面，要重采一遍网页 title 元数据；第 52 节提的三件（health 查依赖服务可达、文案出稿前数字校验、7 处过度宣称含并不存在的 Excel 导出）仍待办。


## 五十四、A13 示例改独立弹窗：点「看示例」必须当场看见东西（2026-11-11）

**起因**：老板拿售前方案师的截图提了一句「点了看示例还要滚轮往下才能看到，我一开始以为按钮没用，客户也是差不多的体感」。对齐后三条要求：① 五个体验弹窗的示例全部换成弹窗展示；② 这个弹窗要抽成可复用的基件，不许五个文件各写一份（原话「不允许你写屎山」）；③ 交付文档和微信话术改口径——不要向老板要电商账号，改成提示上架电商要准备什么、注意什么。

**一处技术澄清**：老板说的「打包成 flask 基模板之类的东西」在本项目没有对应落点——前端是 React + Vite 单页应用，Flask 侧只出 JSON API，没有任何模板层。可复用抽象的正确位置是共用 React 组件，功能等价（一处定义、五处复用、样式零新增），下面按这个做。

**做了什么（四片）**：
1. 共用壳：frontend/src/Showcase.jsx 新增两个导出。`DemoModal`（壳）只管遮罩、标题「示例 · 产品名（标签）」、口径说明、实测耗时徽章、children、底部「用这条试试 / 关闭」，外加 ESC 关闭；`DemoSlot` 只做一件事——`demo` 为假时原样返回 children，否则把同一份 children 包进壳。样式全部复用现成的 `.modal-backdrop / .modal / .modal-xl / .agent-prd-modal / .agent-prd-body / .modal-header / .icon-btn / .prd-badge / .modal-actions`，CSS 一行没加。
2. 五个弹窗接入，改法完全一致（各 5 处、净 10 行上下，六文件合计 +132/−60）：import 换成 `{ DemoSlot }`；`showDemo` 不再 `setResult`；结果读取改成渲染层派生 `x = (demo ? demo.output : result) || {}`；结果块外层包 `<DemoSlot>`，显示条件从 `result &&` 换成 `(demo || result) &&`。示例长什么样仍由每个产品自己的渲染器决定，没有第二份 JSX。
3. 纠正 A12 留下的坏味道：原来示例是「塞进 result 状态」，关掉浮层后示例会冒充客户自己跑出来的结果留在正文里；A13 改为按 `demo` 分流读取，客户的数据和示例互不覆盖。售前方案师还有一处更隐蔽的同类问题——它的 `showDemo` 会顺手 `setHistory(null)/setSaved(null)/setViewV(0)`，等于看个示例就把客户本次会话的版本条抹了；现在保留数据，浮层内用 `!demo` 不渲染版本条和「已存档」标记，关掉示例还在。
4. 徽章去重：壳原本也打一枚「置信度 80%」，而产品自己的结果条已经有一枚，同一个弹窗里出现两枚一模一样数字，看起来就是 bug。定下的归属规则是「壳只补示例本身的元信息（真跑耗时），置信度属于结果，归产品自己的结果条」；顺带把对账那处「三堆分组」的旧口径统一成「差异三组」。

**线上验证**（bundle `index-DzjJLMo2.js` → 去重后重建 `index-CFd81r1Z.js`，服务器 assets 清单只剩新 bundle，容器内 `/app/dist/assets` 同步）：五个产品逐个真点。浮层能弹出（`.modal-backdrop` 计数 1→2）、标题正确、内容用产品自己的渲染（订单出工单表带 PO-2026-1105、对账出三组差异 + 建议分录、分镜出 6 个镜头、知识管家出带 8 条不重复来源的答案、方案师出目录 11 节）；「展开全文」在浮层内可用（正文 1282→6740 字）；ESC / 遮罩 / ✕ 三种关闭都生效；浮层里点「用这条试试」会回填输入框并自动关层；客户自己用示例原文跑一遍后，示例浮层打开时正文区整体搬进浮层（DOM 里同一时刻只有一份 `.prd-result`），关掉后回到原位且「提交人工审批」恢复可点，示例态下该按钮置灰并带 title 说明。浏览器 console 无任何报错。

**坑**：
1. 「同一份 JSX 两个去处」用包裹组件解决，而不是把结果区搬进变量再传两处——搬 JSX 动静大、容易漏属性，包裹只动外壳和条件，diff 小且可核对。
2. 浮层是嵌在产品弹窗 DOM 子树里的第二层 fixed 遮罩。能正常按视口定位的前提是父链上没有 transform / filter / contain（否则 fixed 会退化成相对定位）；z-index 与父遮罩同为 200，靠 DOM 靠后绘制在上层。以后若给 `.modal` 加动画，这两条都得重新验。
3. 用 `querySelector('.prd-result')` 从外层遮罩取「正文结果」会先命中浮层里那份，误判成示例盖住了客户数据；要按 `:scope > .modal > .agent-prd-body > .prd-result` 限定层级才数得准。
4. 元信息展示归属要先想清楚再加徽章，壳和正文各打一枚同名徽章比不打更糟。
5. 部署通道：服务器 SFTP 仍坏（`sftp.put` 报 ENOENT，exec 正常），本次把 dist 打成 tgz 再 base64 分块走 exec 落盘，远端 md5 与本地一致后才 `--build`。另有一个 Windows 侧的坑：Git Bash 会把 `/tmp/x` 这类参数自动改写成 `C:/Users/.../Temp/x` 再交给 python，远端路径必须写在脚本里，不能当参数传。

**交付文档口径**：第九节从「需要老板给的东西（含淘宝/京东平台账号）」改成「如果要上架电商，需要准备什么、注意什么」——开门见山写清不需要把账号或口令交给我，收款与店铺主体都在公司手里；要备的是执照/对公账户/发票，最容易卡时间的是域名 ICP 备案（2–4 周）与软著（1–2 个月），要守的三条是不过度宣称、交付物讲清是「网址 + 入口」不是安装包、防无货源抽查。客服话术同步补了「点看示例会当场弹窗，不用往下滚」这一条。第五节由六个问题改为七个（新增本次弹窗化）。

**质量**：后端零改动，全量回归仍是 21 文件 608 断言 0 失败；前端 `npm run build` 通过（56 modules）。六文件改动形状一致性用 grep 机器核对：五个文件都是同一组四处锚点（`DemoSlot` import / 单行 `showDemo` / `(demo || result) && (` / 派生读取），`setResult({...row.output})` 与 `demo && <DemoNote />` 全文残留 0 处。

**待办**：沿用上节三件 + 语料标题重采；新增一件低优先——售前方案师自己的结果条没有置信度徽章（其余四个都有），要不要补齐口径统一，等下次动 PRD 展示时一起定。


## 五十五、A14 案例分区 + 边界 + 数字成对 + 画像转高新制造（2026-11-29）

**起因**：老板两句话起头——「专区上面的案例是不是落后了？我最近部署了好一些智能制造项目进阿里云服务器，你上去看看有哪些项目还没在专区里展示，给加上」，以及「案例目前都是平铺展示，用分类的方式来展示效果会不会好一些……要确保分类是可以维护可删除修改扩充的」，又补一条「专区里面不是有个企业架构图来着？是不是可以参考那个架构图来做分类」。硬约束是「代码务必遵循低耦合原则，类似的东西要抽象出来，不能重复编码」。五个岔路口（停着的项目要不要上架、失效卡怎么处理、分类改造与补案例是否合并成一批、按什么维度分类、案例卡与架构图场景互引本批做不做）逐个问完，全选推荐项：上架并标「可预约演示」、改阿里云真实地址并删失效卡、合并成一批、按价值链环节分、本批做互引。

**做了什么（五片）**：
1. A14a① 分类变成数据而不是前端常量。core.py 里 `DEFAULT_CATEGORIES` 是八类的唯一真源（研发设计 / 生产运行 / 质量管理 / 设备与现场 / 供应与履约 / 营销与客服 / 智能体与平台底座 / 数据与模型，取自架构图的部门与场景归并），`data/categories.json` 缺失就走默认、存在就以文件为准，读取层统一按 order 排序；接口三条：公开 `GET /api/categories`（每个分类带当前挂了几张卡的 count），后台 `POST /api/admin/categories`（按 id 覆盖或追加）、`DELETE /api/admin/categories/<id>`。卡片只挂分类编号，不挂中文名。
2. A14a② 前端新建 frontend/src/Cases.jsx 一个文件收全部案例展示：`groupByCategory` 派生分组、`ProjectCard` 是全项目唯一的一份卡片渲染、`CaseGroups` 负责顶部锚点 chips 与分区标题、`AdminCategories` 是后台维护面板（新增 / 改名 / 改图标 / 改说明 / 排序 / 删除）。三条刻意的取舍：空分类客户看不到（`items.length > 0` 过滤）而管理员照样看得到，不然他不知道往哪儿挂新项目；删除只解绑不删案例；main.jsx 里原来写死的 `SCENARIOS` 常量整块删掉，改分类不用再重新构建发布。
3. A14a③ 线上数据迁移。上服务器逐端口外网 curl 盘点，案例区从 12 张补到 28 张：19 个已部署但没展示的项目补进来，3 张指向已失效机器的卡删掉（视界视频生成、3D 机房、智标），4 张改到阿里云真实地址；12 个运行中可直接进，16 个停着标「待演示」。8091 端口被一个跟项目无关的服务占着，原挂该端口的「智训工作台」先下架。tools/make_case_seed.py 把线上核对过的清单生成出厂种子，服务器数据与仓库种子同源。
4. A14b 「这一步的边界」写进对外展示。agents/base.py 加 `boundary` 字段并随 `meta()` 出到公开 `/api/agents`，五个智能体各写自己那句（方案是需求草案、工单是草稿人工确认后才入 ERP、对账只比对差异不改账、分镜是脚本要人工核对、知识问答缺依据就转人工）。展示端只有 `AgentBoundary` 一份渲染，六个位置共用：四个产品体验弹窗 + 知识问答 + 架构图侧栏的两个分支。tests/test_agents.py 卡住任何一条上线智能体漏写边界（≥20 字且含「人工 / 复核 / 确认 / 转人工 / 核对」）。
5. A14c 示例数字成对。showcase.py 加 `input_scale(payload)`，在对外读取时从输入本身派生（候选池和出厂种子都不用回填，不会出现陈旧副本）：字数一律报，行数只在某个字段本身含换行时才报——否则售前方案师那三个单行字段会被说成「3 行文档」；`SCALE_SKIP={"mode"}` 把程序开关排除在客户输入之外。Showcase.jsx 的壳把「示例输入 …」和「实测耗时 …秒」两枚徽章并排显示。顺带改掉一处过度宣称：售前方案师按钮上原来写「约 15–40 秒」，实测一份方案 86–107 秒，改成「约 1–2 分钟」。
6. A14d 口径转高新制造。首页副口号改成面向电子、半导体、新能源、精密器械，并按研发、生产、质量、供应、经营五个环节讲；统计口径从写死的「150+」换成真实的「600+ 项自动化测试」；主口号「让每家制造厂，都有自己的 AI 供应商」是老板的定位原话，没动。管理后台版与公开版的售前方案表单原本各写一份文案，现收进 AdminPRD.jsx 导出的 `PRD_HINTS`（公开版本来就 import 后台版的 MarkdownView，依赖方向不变，没新增文件），改口径不会再只改到一半。listing.py 的文案提示词把应用场景与客户画像指向高新制造。A14e 收尾时又发现 `frontend/index.html` 的 description 还写着「设备预测性维护、智能质检、生产排程」——这三个能力我们并没有上线，标题里也还留着「AI Agent」这种客户不认的英文，一并换成五个已上线智能体的真实说法。

**线上验证**（镜像重建后容器重启，`/api` 与浏览器双向核对）：`GET /api/categories` 返回 8 组、合计 28 张卡、每组 count 之和等于卡片总数；`GET /api/agents` 五个智能体的 boundary 全部非空；`GET /api/agents/order-catcher/showcases` 两条示例都带出 `input_scale`。浏览器逐个点：首页标题与副口号是高新制造口径、统计位是 600+；案例区锚点 chips 七个（供应与履约空，客户侧自动隐藏）、分区卡片数之和 28；订单 / 对账 / 分镜 / 售前四个产品的「看示例」都弹出独立浮层（`.modal-backdrop` 计数 1→2），标题是「示例 · 产品名（常规）」，徽章成对（订单「示例输入 101 字 + 实测耗时 3.6 秒」、对账「142 字 · 6 行 + 13.1 秒」、分镜「41 字 + 31.6 秒」、售前「37 字 + 106.6 秒」），浮层里有「示例为内置样例实测结果，非客户产线数据」和「用这条试试」，ESC 关闭后回到产品弹窗且输入框被回填。后台侧真跑了一轮分类维护：把「数据与模型」改名后公开接口立刻是新标题、28 张卡一张不少；删掉该分类后接口剩 7 组、合计 25 张，剩下 3 张卡没被删（卡片上的分类编号仍在，只是渲染时归到「未分类」）。验证完删掉服务器上新生成的 `data/categories.json`，回到「代码默认值兜底」的原始状态。

**坑**：
1. 删分类不清卡片上的 `category` 编号——这是特性不是漏洞（重建同编号分类，卡片自动回来），但对外接口 `count` 会跟着少，验收时容易误判成「案例丢了」。核对口径应该是卡片总数，不是某一组的数字。
2. 后台第一次写分类会在 `data/` 落 `categories.json`，此后代码里的默认分类不再起作用，改了也不生效。要么一直用后台维护，要么明确删文件回退，别两边各改一半。
3. `data/projects.json` 既是 git 里的出厂种子，又是 compose 挂载的运行时文件，心跳会回写 `last_check`。本地跑一次 dev 就出现 28 行 diff，这类改动不入库（提交时显式列功能文件，不用 `git add -A`）。
4. 镜像构建缓存被清过，重建要重新拉基础镜像，实测十几分钟才完成。远端执行通道有超时上限，命令超时返回空不等于没跑成——必须先查构建进程还在不在、镜像时间有没有变，再决定要不要重跑，不能直接补发一次。
5. `dist/` 是 COPY 进镜像的，改 `index.html` 的标题与描述不会改变 JS/CSS 的哈希文件名，所以只需要重传那一个文件并核对 md5，不必重新构建 bundle。
6. 示例浮层是嵌在产品弹窗子树里的第二层遮罩，用 `.modal.modal-xl` 从外层取节点会先命中产品弹窗，读到的徽章是正文区的而不是浮层的。要按 `.modal-backdrop` 的最后一个，或先判标题以「示例 ·」开头。

**质量**：全量回归 22 文件 660 条断言 0 失败（新增 tests/test_categories.py 30 条、test_showcase.py 由 35 增至 42 条、test_agents.py 增边界断言）；前端构建通过（58 modules，bundle `index-CFBAtD_m.js` / `index-Bp7Ymxh0.css`）；上传前后 16 个文件逐个 md5 比对一致才构建镜像；部署前服务器备份在 `backups/A14e-20261129-231952/`（四个数据文件 + source 打包）。低耦合这件事是机器核对的：分组与卡片渲染只在 Cases.jsx 一份，边界条只在 Showcase.jsx 一份，表单提示只在 PRD_HINTS 一份，`grep` 查不到第二份同名实现。

**交付文档**：`F:\deliverables\交付说明_20261129\智能制造专区_交付说明_20261129.docx` 重出一版（旧 11 月 11 日两版保留，以这版为准）。改动是：新增第五节写这一批改了什么、原第五节改称「上一批」；对外口径由四条扩到七条（新增「每个产品说清这一步的边界」「示例数字成对报」「客户画像统一高新制造」）；验收清单从七条变九条（加「案例分组」「后台改分类前台立即生效」两条实操）；下一步建议由四件变五件（新增「确认 8091 端口归属，好把智训工作台放回案例区」）；客服话术补上边界、数字成对、案例分组三段说法。

**待办**：沿用上节三件（语料标题重采、体检纳入依赖服务可达性、文案出稿前加数字校验）+ 8091 端口归属确认 + 兑换码模块；两件新发现——售前方案师示例浮层里露出「模型：qwen-plus」这种底层模型名，要不要对客户显示待定；首页滚动动画的 6 张静帧仍未生成。


## 五十六、A15 案例详情弹窗：把速桥云详情页的说明搬进专区（2026-11-30）

**起因**：老板三句话。第一句是质疑——「我看了一下案例，怎么又变成都是编的了？不应该是展示阿里云上面的案例吗」；第二句拍板上一节留的岔路口——「先不显示底层模型名」；第三句是新需求，给了速桥云智能体平台的页面和登录票：「那些案例卡都可以模仿一下。你点击对应的项目进去，然后进详情页配置，详情页都有各种说明、功能描述、操作等，我希望专区也可以点击之后有个弹窗，即使不能演示，客户也可以通过弹窗了解项目。咱们一起对齐需求，继续保证代码低耦合度」。中途断电，用户说「你继续」，于是按推荐默认值往下推，不再逐条等确认。

**先回答质疑这件事**：案例卡的链接和数据不是编的，A14a③ 那批就是逐端口外网 curl 盘点出来的阿里云真实项目；老板觉得「像编的」是因为卡片只有一句话简介，客户点不进去又看不出细节，观感等同于自说自话。所以本批的真正解法不是改文案，而是给每张卡补一份能自证的详情。顺带把 8091 端口的归属查实了：那是 `/opt/douban-proxy/proxy.py`（豆瓣读书代理，跟制造无关），不是我们自己的服务，所以「智训工作台」不能放回 8091，这个端口要留给老板决定去留。

**对齐后的默认值（断电后按推荐推进）**：卡片新增「查看详情」入口，原有的「访问项目 →」保留不动；详情内容从速桥云详情页导入而不是重写；配图带票下载后搬到我们自己的 `data/uploads/case/<slug>/`，不热链平台；导入前做一遍清洗（口令、模型名、第三方痕迹、异机地址）；后台可视化编辑表单留下一批。

**做了什么（五片）**：

1. A15① 导入脚本 `docs/case_import/import_case_details.py`。`MAP` 是「卡片名 → 平台 agentId + 我们自己的 slug」23 条，是唯一一份对应关系；`CLEAN` 25 条按类别（模型名 / 模型服务地址 / 网关凭据名 / 演示口令 / 旧机器地址 / 地址归一）顺序作用在每段对外正文上；`TIDY` 四条只收拾替换留下的括号与空格毛边；`OVERRIDE` 一处整句改写。图片走 `image_urls()` 生成候选列表逐个试下载，`FORBID` 是残留门禁——命中即视为不干净，末尾统计必须归零才落盘。票只从环境变量 `SQ_TICKET` 进，绝不写进文件、日志或 commit。产出 23 份详情、`data/case_details_seed.json`（121750 字节）、`data/uploads/case/` 共 110 个文件 29MB（新下载 78 张，其余复用已搬过的）。
2. A15② 新域 `case_detail.py`，和 showcase / approval / listing 同一套 Blueprint + 依赖注入写法：`init(data_dir, load_json, save_json, require_admin)`，模块级 `_data_dir` 等槽位，路由在 init 内用 `_require_admin(fn)` 注册。业务模块不 import app，也不互相 import，portal.py 一行没改。对外三条：`GET /api/cases/<pid>/detail`（单份，只回 `PUBLIC_KEYS` 五个字段，`source` 这种平台内部信息不出网）、`GET /api/case-details`（公开索引，只列「有内容」的 id，供卡片决定要不要显示按钮）、后台两条读改。两级数据沿用例：只读种子 `case_details_seed.json` 入库，后台改动写 `case_details.json`（gitignore），读时运行时优先、回落种子；改到和种子一模一样就把运行时记录删掉，不占位。
3. A15③ 前端 `frontend/src/CaseDetailModal.jsx` 一个新文件：遮罩、ESC、关闭、结构全部复用现成的 `.modal-backdrop / .modal modal-xl agent-prd-modal / .agent-prd-body / .prd-badge / .modal-actions`，CSS 新增 0 行；内部只有 `Section` / `Block` 两个小组件，核心功能、操作说明、应用场景三块共用同一份渲染。`Cases.jsx` 只给 `ProjectCard` 加一个可选 `onDetail`（有详情才渲染按钮，按钮组用一个 flex 容器并排放），`main.jsx` 只多两个 state（`detailIds` 来自公开索引、`caseDetailFor` 控制弹窗），弹窗底部「预约演示」直接回接已有的 `setBookingFor`，不新开一条预约路径。
4. A15④ 不显示底层模型名：`AgentPRD.jsx` 删掉示例浮层里那枚 `prd-badge muted 模型：{view.model}`，后台 `AdminPRD.jsx` 保留（自己人看）。接口仍返回 model 字段，只是公开页不渲染。
5. A15⑤ 装配与打包：`app.py` 装配区加一行 `case_detail.init(...)` 并把模块并入 register 元组；`Dockerfile` 的 COPY 清单加 `case_detail.py`；`.gitignore` 加 `data/case_details.json`（运行时改动不入库，出厂种子入库）。

**线上验证**（部署前先备份 `backups/data-a15-20261130-165753`（14M）与 `Dockerfile-a15-*` / `app.py-a15-*`；种子、图片、代码、dist 分别落位，两次 compose build/up）：`GET /api/case-details` 返回 23 个 id；`GET /api/cases/<id>/detail` 200 且键正好是那五个公开键；`/uploads/case/zhixie-sim/7f0ecc…png` 200、image/png、167386 字节。公网浏览器点验：案例区 28 张卡、23 张有「查看详情」按钮、其中 15 张服务未常驻仍能点开；随机开一张离线卡（Pascal Editor），弹窗标题正确、7 张图全部来自 `47.115.223.159:8804`、加载失败 0 张、离线提示语显示为「以下为交付时的操作路径；该服务当前未常驻，演示时由我们现场打开」、底部按钮是「预约演示 / 关闭」。整页网络监听断言外部域名请求为空（`suqiaoai` / `dashscope` / `180.127` 一个都没有）、失败请求为空。模型名这条用产物核对：线上 bundle 与本地构建 md5 逐字节一致（`7e7de706007d48a67b35f03d85909e78`，`index-DUMKSN6Z.js`），全文 `模型：` 只出现 1 次且锚点在后台 `AdminPRD.jsx:230`，公开发布页那份 0 次。

**坑**：
1. 平台图片有两种域名（带票的 `agents.suqiaoai.com/api/file/...` 网关和 `suqiaoai.oss-cn-guangzhou.aliyuncs.com` 直读），还存在 `api/file/store/store/<id>.png` 这种畸形拼接。别猜，直接生成 store / files / OSS 三个候选 URL 依次试，拿到第一个非错误响应为止。
2. 没带票请求图片返回的是 200 + 129 字节 JSON 错误体，光看状态码会把错误体当图片存下来。校验要看 content-type 和字节数。
3. 口令清洗最难的是正则本身写错：字符类少写一个 `+`，`单词@数字` 这种口令只吃掉 1 个字符，剩下半截留在正文里，反而造出更难看的新残留。真正的口径是「账号名保留、口令换成『口令见交付说明』」，所以 `用户名|账号` 那类要用 `\1 admin（口令见交付说明）` 回填标签。
4. 清洗后残留扫描要把图片直链先剔掉再扫，否则平台域名的图片 URL 会被误判成 suqiaoai 残留（dry 模式还没搬图，命中必然非零）。
5. 文案里出现过 `http://47.115.223.159:10001` 这类和卡片不一致的端口，客户照文案点就是打不开。加一条「地址归一」：所有 47.115.223.159 直链统一替换成该卡片自己的 url。
6. 整句改写（`OVERRIDE`）必须作用在清洗后的文本上，而且要写成人话而不是留占位符——机械替换在「（账号 admin（口令见交付说明）已自动预填…）」这种地方必然留下括号嵌套，读起来像 bug。
7. 停服务案例的操作说明写着打不开的地址，这不是删文案能解决的：弹窗按卡片 `alive` 状态切换提示语，客户看到的是「演示时由我们现场打开」，而不是一个死链。
8. 清洗门禁的正则里不能写具体口令字面量（那本身就是凭据入库）。改成只按分隔符形态匹配——标签后跟 `:` `/` `／` 再接 4 位以上可见串，加一条邮箱后接斜杠——并在已生成的种子上复测：新旧两版命中都是 0。
9. `set_detail` 判断「改回出厂值」时要和 `public_view(seed)` 比，直接和种子原始记录比永远不等——种子里多带一个 `source` 字段，结果是运行时记录永远释放不掉。
10. 服务器上的 Dockerfile 和仓库里那份不同（路径带 `source/` 前缀），新增模块要在那边单独插一行，两边清单各自维护。

**质量**：全量回归 23 文件 679 条断言 0 失败（新增 `tests/test_case_detail.py` 19 条，覆盖种子回落、`source` 不出网、图片相对路径、空壳与未知 id 返回 404、索引只列有内容、后台覆盖优先、改回种子即释放运行时记录、空详情/缺 id/类型错 400、后台需登录、后台列表结构）；前端 `npm run build` 通过。低耦合这条是机器核对的：详情域只有 `case_detail.py` 一份，弹窗只有 `CaseDetailModal.jsx` 一份，卡片渲染仍是 `Cases.jsx` 里那一份 `ProjectCard`，`grep` 查不到第二份同名实现；`case_detail.py` 里 import 只有标准库和 flask。

**待办**：本批新增——后台可视化编辑详情的表单（现在只能改文件或重跑导入脚本）、平台上另外 9 份有详情页但本机未跑的项目（Rebucca、万象、智标AI、蜂鸟物联网、TvT.js、云枢工业网关、3D机房、SmartCall 等）要不要补进案例区、深澜能源（既停着又没有详情页）怎么处置、8091 端口去留（已查明是豆瓣代理）；沿用上节三件（语料裸文件名重采、体检纳入依赖服务可达性、文案出稿前数字校验）+ 兑换码模块 + 首页滚动动画的 6 张静帧。


## 五十七、A16 补 9 份详情 + 手写稿通道：项目不在本机也能讲清楚（2026-11-30）

**起因**：老板对上一节待办逐条回复了四句。①「补进案例区」——平台上那 9 份有详情页但本机没跑的项目要进来；②「你告诉我是哪个端口对应的项目，在速桥云智能体平台上是否有对应的项目」；③「豆瓣代理是干嘛的？为什么会影响到智训工作台？」；④「什么意思我没懂」——指上一节结尾那句「后台可视化编辑详情的表单留下一批」。另外用选项拍板两件事：这 9 个项目**先只挂「查看详情」，不给访问链接**；深澜能源（8836，停着、平台上也没有详情页）**起回服务 + 按真实界面实测写详情**。

**回答②（端口 → 项目 → 平台有没有）**：本机能 curl 到的端口在 A14a③ 已逐端口盘过并写进卡片；这 9 个是反过来的情况——只在速桥云智能体平台有页面（agentId 373/471/553/568/569/570/571/573/579 那批），阿里云这台机器上并没有对应服务常驻，所以给不了访问地址。导入脚本里的 `MAP` 就是这张对应表的唯一副本：卡片名 →（平台 agentId，我们自己的图片目录 slug），现在 32 条。

**回答③（豆瓣代理）**：8091 上跑的是 `/opt/douban-proxy/proxy.py`（2727 字节，一个代理豆瓣读书接口的第三方小工具），不是我们的项目。冲突点在端口：智训工作台的卡片当年也登记在 8091，一台机器同一个端口不可能两个服务同时监听，所以智训要么换端口、要么等豆瓣代理停掉才能回去——去留留给老板决定，本节没动它。

**回答④（后台编辑）**：意思是现在改案例详情只有两条路——重跑导入脚本，或直接改服务器上的 `data/case_details.json`；老板看到的「后台可视化编辑表单」是尚未做的那一块，所以这句话当时表述得像已经能用了，这里更正：本期仍然只能靠脚本和文件。

**做了什么**：

1. A16① 起回深澜能源（8836），逐页实测界面：前端容器 `zhurong-ems-frontend` 在 8836，公网 curl 200；页面菜单、看板、报警台账、回路下钻都截了图，文案按实测看到的模块写，没看到的模块不写。
2. A16② 给导入脚本开了一条**手写稿通道**：`docs/case_import/authored/<slug>.json`（形状 `{"case","_note","detail"}`），跑完平台导入后自动并入，同键覆盖平台稿，`source` 记为 `{"authored": 文件名}`。为什么要这条通道：平台那份详情是模板批量生成的（核心功能全是「帮助企业快速实现业务目标」那种句式、没配图、没操作说明），客户点开只会觉得是编的；而深澜这种平台压根没记录的项目，只能人手写。配图作者自己放进 `data/uploads/case/<slug>/`，正文写 `{CARD_URL}` 占位由脚本换成卡片地址，走的是同一套清洗和残留门禁——手写稿出现口令、模型名、平台图片直链一样算残留，不落盘。深澜那份就是第一个用户。
3. A16③ `MAP` 从 23 条扩到 32 条（补进那 9 个项目），9 张新卡片按拍板只给「查看详情」、`url` 留空；卡片没地址时正文里的 `{CARD_URL}` 统一换成「演示地址（现场提供）」，避免出现「浏览器访问  进入系统」这种地址被抹空的断句。种子最终 32 键。
4. A16④ 方盒沙箱（3200）单独处置：容器起了（公网 3200 也是 200），但那是一份静态控制台原型，页面自己标着「模拟开启」，按「不承诺没有的功能」的口径不能当已交付案例宣传。于是新加了 `SKIP` 名单——平台有这份稿但**不入种子**，卡片只留名字不给链接也不给详情按钮，`SKIP` 里写清理由，免得下次顺手又搬回来。要不要按「已交付原型」重写一份手写稿再上架，等老板拍板。
5. A16⑤ 前端补上操作说明里的图片渲染：平台稿的操作说明是纯文本逐行渲染的，但里面夹着排过版的 markdown 内联图 `![](/uploads/…)`，原样显示等于给客户看源码。`CaseDetailModal.jsx` 加一个 `RichText`（按 `![...](/...)` 切分，文字段和图按原顺序交替输出），只此一个组件，没有新增 CSS。
6. A16⑥ 导入脚本的图片搬运补了三种漏网形状 + 一个离线自愈入口。新识别「编辑器只存的裸文件键」（`store/d3ed….jpg`）和正文内联的 `![](https://…)`；早期落盘的 URL 编码文件名（`1119-%E5%91%8A.png`）统一换回真名并把磁盘上的旧文件改名；`--authored-only` 从此兼作「不联网修数据」——票过期也能把种子里残留的直链洗成合规引用。三个作用器（清洗、搬图、改名）共用一个 `walk_node(node, fn)` 递归叶子函数，避免三份重复的递归代码。

**线上验证**（先备份 `backups/data-a16-20261130-201048`、`seed-a16b-*`、`seed-a16c-*`、`source/dist.bak-a16b-*`、`import_case_details-a16b-*.py`；`data/uploads/case` 整包 36MB 上传解压；种子覆盖上线后 md5 双端一致 `80204cca3c3bfd5156db4c4def336ee9`；`docker compose up -d --build`）：

- `GET /api/case-details` 返回 32 个 id（37 张卡里 32 张亮「查看详情」，5 张没详情，其中方盒按 SKIP 有意留空）；
- `GET /api/cases/ee1e16a860ed4c97/detail`（TvT.js）200，`coverImage` 为 null，正文里 `suqiaoai` 与 `store/` 命中 0，13 个 `/uploads/` 引用在服务器磁盘上全部存在；
- 出厂种子 174 个图片引用逐张 HTTP 200（本地与服务器都是 174 个文件、31 个 slug 目录、无 `%XX` 编码名残留）；
- 无头浏览器点验 4 个弹窗（蜂鸟、深澜、智能观测、TvT.js）：标题正确、图片 8/13/7/13 张、**加载失败 0 张**、markdown 原始语法残留 false、操作说明 448/575/379/307 字、失败请求为空；
- 线上 bundle 为 `index-CuWmO5Um.js`（`index.html` 引用一致），公网 8804/8836/3200 均 200。

**坑**：
1. **图没上传就等于挂图**。第一次上线只传了深澜那 9 张，另外 8 个新 slug 共 55 张没同步，客户点开就是碎图标。`data/uploads/` 不入 git，换机器部署必须整包重传——这条要写进部署清单，不能只靠脚本幂等。
2. **URL 编码的文件名必然 404**。`/uploads/<path:filename>` 走 `send_from_directory`，请求路径会先被解码再去找文件；磁盘上存的是 `%E5%91%8A` 字面量，浏览器发的是中文，永远对不上。落盘一律用解码后的真名，历史数据用 `walk_names` 把 JSON 和磁盘一起改名。
3. **平台图片有三种形状而不是一种**：带票的 `api/file/...` 网关、OSS 直读域，以及详情编辑器只存的裸键 `store/xxx.jpg`；正文里还有内联排版的 `![](https://…)`。只按「整个字段是一个 URL」搬，就会漏掉内联那几张，而清洗门禁恰好也看不见它们——因为整段值不是 URL。识别统一收在 `ref_path()`，认不出的形状一律计残留，宁可拦下来。
4. **取不到就丢弃，不要留挂图**。匿名请求返回 200 + 129 字节 JSON 错误体，光看状态码会把错误体当图片存下来。TvT.js 那张封面（裸键 `store/d3ed….jpg`）无票时四个候选地址全取不到，`localize_url` 现在返回 None、计入「搬运失败」并打印上下文，落盘继续，下次带票重跑自动补回——单张图不该卡住 32 条数据，但客户侧绝不能有碎图。
5. **误判差点让我白删数据**。排查时说「服务器一张平台案例图都没有」，其实是在 `source/` 目录下跑了相对路径 `ls data/uploads/case/apm`；宿主机上 24 个旧 slug 目录好好的。绝对路径复查才发现真相。远程排查一律写绝对路径。
6. **验证脚本定位卡片不能靠 DOM 层级**。第一版用 `closest('div').parentElement.innerText` 找卡片，结果 4 张全报「卡片不可点」；改成 `[...document.querySelectorAll('.agent-card')].find(c => c.innerText.includes(名字))` 再点其中「查看详情」才对得上。

**质量**：全量回归 24 文件 722 条断言 0 失败（新增 `tests/test_case_import.py` 43 条：平台稿清洗与搬运、`SKIP`/空详情/卡片缺失三条分支、手写稿按卡片名并入并覆盖平台稿、未知字段丢弃、`{CARD_URL}` 兜底话术、本地相对路径不触发下载、离线搬运裸键与内联图与编码文件名、以及出厂种子的两条总账——所有图片引用都已是本地路径且 174 张全部在磁盘上）。README 的测试规模同步为 24 文件 722 条。

**待办**：本节新增——方盒沙箱要不要按「已交付原型」口径重写手写稿再上架、3200 现在是公网可直接访问的未完成原型（要么加访问口令要么下掉）、4 张仍无详情的卡（AI CAD 工作台、布料检测硬件演示、DataLink、Jev 大模型推理）可用 authored 通道补写、后台可视化编辑详情的表单；沿用上节——8091 去留与智训工作台换端口、语料裸文件名重采、体检纳入依赖服务可达性、文案出稿前数字校验、兑换码模块、首页滚动动画 6 张静帧。

## 五十八、A17 方盒按交付原型上架 + 4 张卡补齐 + 8091 换主：数字全部来自当天实测（2026-11-30）

**起因**：老板对上一节待办三条拍板。①「1 按已交付原型」——方盒沙箱（3200）不再留空，按「已交付原型」口径重写手写稿再上架；②「2 去掉豆瓣读书代理，不知道是干嘛的」——8091 上的第三方小工具停掉，端口让给智训工作台；③「3 4张卡要补」——AI CAD 工作台、布料检测演示、数联 DataLink、昇腾 Jev 那 4 张没「查看详情」的卡，用 authored 通道补写。

**做了什么**：

1. A17① 停豆瓣代理、8091 换主。`systemctl disable --now douban-proxy`（`/opt/douban-proxy/proxy.py`，2727 字节，跟本项目无关），`autogluon-studio` 容器接上 8091，`docker ps` 显示 healthy。**这条有副作用要交代**：那台代理原本是 NAS 侧 MoonTV 海报墙取豆瓣元数据用的，停用后 NAS 新刮削的条目可能取不到海报；恢复是 `systemctl enable --now douban-proxy`，但要先给它换端口，否则又和智训抢 8091。
2. A17② 方盒沙箱从 `SKIP` 名单移出，按「已交付原型」重写 `authored/fanghe.json`。逐页实测 3200 后只取概览/沙箱/API 密钥三页配图：另外「模板」「可观测性」「使用文档」三页带着 `registry.cube.dev`、`job-mock-*`、`cube-edge-0x`、`CubeAPI` 这类上游痕迹，所以配图不用、操作说明也不指引客户去点，改在概览页的「模板流水线」里讲模板与 GPU 档位。
3. A17③ 补齐 4 张卡（AI CAD 工作台、布料 AI 视觉检测、数联 DataLink、昇腾 Jev 决策模型适配），加上方盒和智训，手写稿从 1 份变成 7 份。每份都是当天无头浏览器实测取数字，`_note` 里写清证据出处与截图口径。
4. AI CAD 修掉两处对外硬伤（记在上一节与本节之间）：模型密钥此前是占位符，界面直接报 401 并把供应商型号字样带给客户；建模提示词没讲清倒角用法，模型惯写错的关键字导致构建必失败。界面右下角的模型标识统一改为「云端大模型」。
5. 智训工作台去第三方痕迹：服务器 `/data/projects/autogluon-studio/app.py` 四处替换（侧栏脚注、页面脚注、帮助文档候选模型清单、训练 spinner），原先写死的 LightGBM / XGBoost / CatBoost 换成实测真正跑的那几族；改动脚本幂等，`.bak-20261130225019` / `.bak-20261130225037` 可回滚。保留代码里的 `from autogluon.tabular import …` 与文件头出处说明——那是来源记录，不是客户看得见的字样。

**取证数字**（客户自己打开页面就能复现，不是编的）：

- 智训工作台：内置示例「客户流失」300 行 × 6 列 → 点「🚀 开始自动训练」→ 10 秒完成、一次尝试 8 个候选、模型编号 20261130-150255，排行榜 accuracy 榜首 0.85、末位 0.5667；「在线预测」跑同一批 300 行，结果件 300 行 × 8 列（原 6 列后追加「预测_是否流失」「置信度」），判出 是 188 / 否 112，置信度最高 1.0000、最低 0.5033、均值 0.8702，≥0.9 的 152 行。**诚实口径已写进正文**：这批预测输入就是刚才训练用的同一份示例，所以「与表内标签一致 286/300」只用于说明置信度分层的趋势，模型准确率一律引用排行榜的验证集 accuracy。
- 布料检测演示：破洞 1 处 97%、污渍 2 处 83%/80%、划痕 1 处 97%、正常布判合格（一等品）未检出缺陷——四组数字逐张换样重跑照抄页面。
- AI CAD：圆柱给出 X/Y/Z 20.0/20.0/50.0 mm、三角面数 248、顶点数 744、网格数 1，并出 `output.step` + GLB 两个下载件；「M6 六角螺栓，螺杆直径 6mm，长度 30mm，端部倒角 1mm」约 1 分钟落盘 29.9 KB STEP。
- 昇腾 Jev：无缓存 P50 228 → 85 ms（约 2.7×）、vLLM-Ascend 0.18.0 + CANN 8.5.1、接口 `/v1/systemone`；体验页演示版 confidence 0.9427 与真机对照 83.1 ms / 85.1 ms 并排，文案明确「CPU 演示逻辑 + 真实昇腾结果对照、不占用昇腾卡」，不把演示说成真机推理。

**线上验证**（先备份 `backups/case_details_seed.20261130231410.json`；智训卡片先以线上最新 `projects.json` 为底追加再回传，不覆盖后台改动）：

- `data/projects.json` 38 张卡（新增智训工作台，`url` 指向 8091），`GET /api/projects` 实测 38 条；
- `GET /api/case-details` 从 37 个 id 变 **38 个**，智训 `dbbae0bde39b07d7` 在列，之前 5 张（方盒 `32ef710c…`、AI CAD `769944d7…`、布料 `b449086c…`、DataLink `87335df1…`、昇腾 `8ce2cb81…`）全部有详情；
- 出厂种子 38 键，md5 双端一致 `b1e4cf4e7379ae8991b25482afe08b9c`（207101 字节）；`data/uploads/case/zhixun/` 三张图双端 md5 一致且逐张 HTTP 200；189 个图片引用全部在磁盘；
- 线上种子禁词扫描（模型名、平台名、内网地址、第三方框架名、豆瓣/moonTV）命中 **0**；
- 无头浏览器严格点验 7 个详情弹窗（智训、方盒、AI CAD、布料、DataLink、昇腾、深澜）：图片引用 9/10/4/13/7/7/13 张，fetch 全 200，滚动触发懒加载并等解码后 `naturalWidth` 全部非 0，**broken 列表 7 个弹窗全为空**；
- 8091 / 3200 / 8804 公网均 200，`autogluon-studio` healthy，`douban-proxy` disabled + inactive。

**坑**：

1. **`ssh_upload` 传目录会把内容平铺进父目录**。`local_path=<目录>` 配 `remote_path=<父目录>/` 时文件直接落在父目录根上，`case/fanghe/` 变 `case/`。要么远端路径写全 slug 目录，要么传完立刻 `mkdir + mv` 收拾。
2. **懒加载 + 检查过早 = 误报碎图**。详情弹窗图片是 `loading="lazy"`，第一版点验脚本一打开就量 `naturalWidth`，报了 5 张「碎图」全是假警。正确做法三步：先 `fetch` 拿状态码和字节数、再滚到底触发加载、最后等几秒读解码尺寸。
3. **`ssh_exec` 超时不等于远端命令停了**。跑 `docker compose up -d --build` 撞工具 60 秒超时返回 -1，远端构建其实还在继续，于是和后来 `nohup` 起的构建并发跑了两份。长命令一律 detach 到日志再轮询，别靠超时判断成败。
4. **改了宿主机文件不等于镜像里有**。第一次重建只带上前 2 处去痕迹改动（COPY 层快照早于第 3、4 处替换），验收要看容器内 `grep -c 'LightGBM' /app/app.py` 得 0，只看宿主机文件会误报成功。
5. **Streamlit 的页面切换不是按钮**。三个页面是 radio `<label>`，用 `button, [role=button]` 找永远 MISS；要 `label.click()` 再点内部 `input`。`st.dataframe` 是 canvas 网格，`table tr` 恒 0 行，不能用来判断数据加载完成，排行榜数字只能从截图读。
6. **取证用的文件名也会进配图给客户看**。第一遍下载件叫 `zx_sample_churn.csv`，截图里就摆着这个内部名；换成 `客户流失示例.csv` 重跑一遍才敢用。同理 AI CAD 的 hero 是整页长图（1440×2176），弹窗里会被拉成巨高缩略图，所以只截 1440×900 视口。
7. **调试 dump 别当图片传**。puppeteer 顺手落的 `01-model.json`（页面文本）跟着目录一起传上了服务器，本地远端各删一次才发现——上传前先列目录。

**质量**：全量回归 24 文件 **758** 条断言 0 失败（`tests/test_case_import.py` 73→79：手写稿从 5 份涨到 7 份后，逐份断言核心功能与场景齐备、操作说明成段、配图文件在磁盘、正文无内部字样；出厂种子的两条总账改为 189 张图全部在盘）。方盒那条「出厂种子里没有方盒沙箱详情」的断言按新口径改成「出厂种子里的方盒详情来自手写稿」（断言 `source == {"authored": "fanghe.json"}`），而不是删掉——这条断言本来就是防止有人顺手把平台模板稿搬回来的门禁。README 的测试规模同步为 24 文件 758 条。

**待办**：本节新增——豆瓣代理停用对 NAS 侧 MoonTV 海报的实际影响待确认（要恢复就先给它换端口）、3200 仍是公网可直接访问的未完成原型（加访问口令或下掉）、AI CAD 界面技能下拉仍显示 `(build123d)` 这个库名（属可见 UI 标签，本轮只改了模型标识）、方盒另外三页的上游痕迹要不要连界面一起改掉再补配图；沿用上节——后台可视化编辑详情的表单、语料裸文件名重采、体检纳入依赖服务可达性、文案出稿前数字校验、兑换码模块、首页滚动动画 6 张静帧。

## 五十九、A18 三件收尾：豆瓣代理搬去 8890、AI CAD 界面去库名、3200 查明是纯模拟前端（2026-12-01）

**起因**：老板对上节待办三条给了指令。①「3200 是什么原型？」——要事实依据，好决定是加访问口令还是下掉；②「豆瓣代理你换一个空闲端口，我去加规则」——服务器侧迁走，安全组由老板放行；③「AI CAD 的就按你的建议来」——把技能下拉里的库名标签去掉。

**做了什么**：

1. A17 遗留①：豆瓣读书代理从 8091 迁到 **8890**，并把端口从代码里提出来改成环境变量。`/opt/douban-proxy/proxy.py` 加 `PORT = int(os.environ.get("DOUBAN_PROXY_PORT", "8890"))`（2727→2887 字节，原文件与 unit 都留了 `.bak-20261201111305`），`douban-proxy.service` 加一行 `Environment=DOUBAN_PROXY_PORT=8890`——下次再换端口不必动代码。8091 交还给智训工作台，`ss` 确认 8091 由 docker-proxy 持有、8890 由 python3 持有，两个服务不再抢端口。
2. A17 遗留③：AI CAD 工作台的界面文案去库名，一共 8 处。服务端 `SKILL_LABELS` 里 4 个标签去掉括号库名（`STEP 参数化建模`、`2D DXF 工程图`、`标准件库`、`AGV底盘参数化建模`）、构建阶段进度文案从「正在调用 build123d 构建三维模型」改成「正在构建三维模型」、前端 `GenerateWorkspace.jsx` 那条兜底 label 与已构建产物 `dist/assets/index-DDv5Zdn7.js` 各 1 处、`skills/agv/SKILL.md` 的 description 去掉 `(CadQuery)`。改动脚本幂等（`backups/debrand_skill_labels_20261201.py`），4 个被改文件 + compose 全部有 `.bak-20261201111758`。
3. 顺手还掉一笔技术债：A17 为了不发版给 `generate_cad.py` 挂的只读热补丁挂载，这次重建镜像后删掉了（`docker cp` 出来的镜像内文件与宿主机文件 `diff` 完全一致，行为不变）。所有 `.bak` 与构建日志归位到 `/data/projects/ai-cad-studio/backups/`（1.2M），不再散在源码树和 `dist/assets/` 里被当作产物。
4. A17 遗留②：3200 的实质查清了——`fanghe-sandbox` 容器是 `nginx:alpine` 裸挂一个 1.6M 的 Vite 构建产物目录，**没有任何后端**；目录里有 `mockServiceWorker.js`（9120 字节），产物里命中 `VITE_USE_MOCK`，也就是说页面所有「创建沙箱 / 申请 GPU / 实例列表」的响应都是浏览器内假造的，页面右上角也常驻「模拟开启」标记。登录是前端硬编码的演示账号 `admin`/`admin`，这行文案明写在产物和 `downloads/DEPLOY.md` 里。而 `/downloads/fanghe-sandbox-console-src.zip`（197285 字节、117 个文件）公网直接 200 可下载，包里带着 `SPDX-License-Identifier: Apache-2.0` 和 `cube*` 上游命名。
5. 关键点：**这个原型和专区没有耦合**。方盒卡片 `url` 是空的，客户只能「查看详情 + 预约演示」，`data/projects.json` 与出厂种子里没有任何指向 3200 的引用（全量 grep 唯一的「3200」命中是某个 UUID 的中间 4 位）。3200 只是上节写手写稿时的截图取证来源，取证已完成、配图已落到 8804 的 `data/uploads/case/fanghe/`。

**取证数字**：

- 代理端到端：经 8890 抓 `movie.douban.com/top250` 得 60615 字节；从榜单里取第一个海报 `p2936346968.webp` 得 **200 image/webp 20358 字节**；SSRF 拦截仍生效——`url=http://127.0.0.1:8804/` 得 **403**。首测三种拼接形状全 502 是我凭空造了个不存在的 photo ID，返回体写明 `HTTP Error 404`，不是代理坏了。
- AI CAD 真实生成回归（因为标签会被拼进系统提示词，改文案等于改提示词）：提示词「建一个圆柱，直径 20mm，高 50mm，顶部倒角 2mm」→ 87 个流式事件（status 4 / token 82 / done 1），`done.result.ok = true`，首轮构建失败后自动修正 1 次成功，落盘 `cad_20261201_112905_r1/output.step` + GLB；模型仍写对 `chamfer(top_edge, length=2.0)` 的两参数签名，说明去掉标签里的库名没把建模依据一起弄丢（依据来自提示词里那段 build123d 0.11 API 速查和技能正文）。
- 无头浏览器（1600×950 干净视角）：点开技能选择器，12 项文案全部无库名；首屏连续采样 40×60ms，`(build123d)` 闪现 **0 次**；`/_generate/config` 回 `model: 云端大模型`。
- 线上端口：8804 / 8091 / 8800 / 3200 全 200；`douban-proxy` enabled + active 且监听 8890。

**待老板动作**：安全组放行 **TCP 8890 入方向**（本机侧现在打 `http://47.115.223.159:8890/dp?url=...` 是超时，对照 8804 是 200，说明只差规则）。放行后 NAS 侧 MoonTV 的图片代理前缀要同步从 `http://47.115.223.159:8091/dp?url=` 改成 `http://47.115.223.159:8890/dp?url=`。8091 的消费方不在本机——全盘 grep 只有 `autogluon-studio/docker-compose.yml` 命中，属噪声。

**明确没动、要老板定的**：① AI CAD「添加模型」对话框里的 `PROVIDER_PRESETS` 列了百炼/DeepSeek/OpenAI/Moonshot/智谱/Ollama 和 `qwen3.8-max-preview`、`gpt-4o` 这类型号示例，这是 BYO-Key 功能本身要的东西，收了就不能自带密钥，先只报告；② 生成出来的 Python 代码正文必然有 `from build123d import *`（那是真正执行的建模引擎），除非换引擎，否则代码面板去不掉；③ 技能说明里保留的生态兼容表述：`step.parts` 标准件平台、`Bambu Lab` 打印机、`SolidWorks` 导入、`MoveIt2` 规划、`GLSL SDF`。3200 的处置我的建议是**停掉容器**（目录留在 `/data/projects/fanghe-sandbox`，要看随时 `docker compose up -d` 起），比加口令干净：反正它没有真实后端，客户拿到的演示也全是假数据，而源码包和 `admin/admin` 一直挂在公网上是净风险。

**坑**：

1. **改界面标签等于改提示词**。`SKILL_LABELS` 的 label 不只用于下拉展示，还被 `_BASE_ROLE` 拼进「你加载了『{label}』技能」这句系统提示。所以「只是改个文案」也必须跑一次真实生成回归，不能只看界面。
2. **备份文件放错地方会被算进产物**。一开始把 `index-DDv5Zdn7.js.bak-*` 丢在 `dist/assets/` 里，统计产物里 `build123d` 命中数直接从 1 变 2，差点误判没改干净。项目根和 `dist/` 都是镜像构建上下文（这项目**没有 `.dockerignore`），备份一律先挪进 `backups/`。
3. **构建没结束就 `up -d` 会起在旧镜像**。第一次 `up -d` 撞上构建还在 `exporting layers`，容器用的仍是上一个 tag；等日志出现 `naming to docker.io/library/... done` 且构建进程退出后再 `up -d`，`docker inspect` 的 IMAGE 才变成 `49ebd22ea0de`。判断依据要用镜像 ID，不能用「容器刚重启」。
4. **`cd X && nohup … &` 会把 `cd` 一起送进后台子 shell**。后面前台的 `tail build-debrand.log` 因而在 home 目录报文件不存在。远端命令里的路径一律写绝对路径。
5. **首次构建失败不算回归破坏**。流式事件里 `stage=retry`「正在自动修正代码（第 1/2 次）」是这个产品既有的修正回路，最终 `ok: true` 出件即算通过。
6. **AI CAD 的源码目录不是 git 仓**，`/data/projects/ai-cad-studio` 上的改动只能靠 `.bak` 回滚。以后再动它，先考虑纳入版本控制。

**质量**：专区本仓零代码改动（本轮动的是服务器上两个外部项目），758 条断言基线不变；`data/case_details_seed.json` 未动，md5 仍是 `b1e4cf4e7379ae8991b25482afe08b9c`，无需重传种子与配图。

**待办**：本节新增——3200 建议停容器（等老板拍板）、AI CAD「添加模型」里的供应商与型号示例要不要一并收、`app/skills/*/SKILL.md` 正文里的上游名是否清理、方盒另外三页的上游痕迹；沿用上节——方盒其余页面重做配图、后台可视化编辑详情的表单、语料裸文件名重采、体检纳入依赖服务可达性、兑换码模块、首页滚动动画 6 张静帧。
