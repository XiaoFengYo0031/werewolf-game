# AI 狼人杀 (AI Werewolf)

> **在线体验**: [https://xiaofengyo0031.github.io/werewolf-game/werewolf.html](https://xiaofengyo0031.github.io/werewolf-game/werewolf.html)

---

## 一、项目简介与产品定位

**AI 狼人杀** 是一款纯前端网页版狼人杀游戏，核心特色在于：玩家本人作为唯一人类参与者，其余 8 名角色全部由 **DeepSeek AI** 实时扮演。

### 产品定位
- **类型**: 单页 Web 应用 (SPA)，零安装、零配置，浏览器打开即玩
- **目标用户**: 狼人杀爱好者、AI 交互体验者、桌游玩家
- **核心卖点**:
  - 所有 AI 角色的发言、思考过程均由 DeepSeek API 实时生成，每次游戏对话不可重复
  - AI 具备角色信息隔离机制——狼人知道队友身份，预言家知道查验结果，平民一无所知，严格模拟真实狼人杀的信息不对称
  - 8 种 AI 性格随机分配（激进派、逻辑派、萌新派等），带来差异化的发言风格和策略倾向

### 游戏规则
- **9 人局**: 3 狼人 + 预言家 + 女巫 + 猎人 + 3 平民
- **狼人胜**: 好人全灭，或狼人数量 ≥ 好人数量
- **好人胜**: 所有狼人被投票出局
- **经典流程**: 身份分配 → 狼人夜 → 预言家夜 → 女巫夜 → 猎人结算 → 白天发言 → 投票放逐

---

## 二、启动方式与环境变量说明

### 方式一：在线访问（推荐）
直接访问部署地址，无需任何配置：
```
https://xiaofengyo0031.github.io/werewolf-game/werewolf.html
```

### 方式二：本地运行
1. 下载 `werewolf.html` 到本地
2. 双击文件，浏览器自动打开
3. 无需服务器、无需安装任何依赖

### 环境变量 / API Key 配置

AI 发言调用 DeepSeek API，需要配置 API Key。首次使用时：

1. 打开游戏页面，点击右侧 **「设置」** 按钮
2. 在 **API Key** 输入框填入你的 Key
3. 状态灯变绿即表示连接成功

| 配置项 | 默认值 | 说明 |
|---|---|---|
| API Key | (空) | 必填，DeepSeek API 访问密钥 |
| API 端点 | `https://tokendance.space/gateway/v1/chat/completions` | DeepSeek API 网关地址 |
| 模型名称 | `deepseek-v4-flash-0731` | DeepSeek 模型 ID |
| 成本控制 | 开启 | 仅第 2 天起调用 AI API（第 1 天用本地模拟降低费用） |

> **安全提示**: API Key 仅保存在浏览器 `localStorage` 中，不会上传到服务器，也不会硬编码在代码里。

---

## 三、核心使用流程与 AI 介入环节说明

### 完整游戏流程

```
开始游戏
    ↓
身份分配（显示玩家身份弹窗）
    ↓
第 1 天 · 夜晚
    ├─ 狼人选择击杀目标（AI 自动决策）
    ├─ 预言家查验身份（AI 自动决策）
    ├─ 女巫救人/毒药（AI 自动决策，人类玩家为女巫时手动操作）
    └─ 猎人标记（如有死亡则触发）
    ↓
第 1 天 · 白天
    ├─ 公布昨夜死亡信息
    ├─ 发言阶段（AI 依次发言，人类玩家轮到时手动输入）
    │     └─ AI 发言前：显示 "🤖 思考中..."（DeepSeek 实时生成内心独白）
    │     └─ AI 发言：显示 "🤖 正在发言..."（DeepSeek 实时生成角色发言）
    └─ 投票放逐（AI 自动投票，人类玩家手动选择）
    ↓
第 N 天 · 重复夜晚/白天循环
    ↓
游戏结束（某一方全灭）
    └─ 身份复盘面板（9 人身份全部揭晓）
```

### AI 介入的具体环节

| 游戏环节 | AI 行为 | 说明 |
|---|---|---|
| **狼人夜决策** | AI 狼人自动选择击杀目标 | 基于怀疑度评分 + 随机性 |
| **预言家查验** | AI 预言家自动选择查验对象 | 优先查验高怀疑度玩家 |
| **女巫操作** | AI 女巫自动判断救/毒 | 基于角色认知和策略 |
| **白天发言** | **DeepSeek API 生成发言内容** | 核心 AI 介入点，见下方详解 |
| **发言思考** | **DeepSeek API 生成内心独白** | 4 步思考：信息整理→玩家分析→策略决策→发言方向 |
| **白天投票** | AI 自动投票 | 基于怀疑度评分系统 |

### AI 发言生成流程（核心机制）

当轮到 AI 角色发言时：

1. **构建 System Prompt**（角色背景设定）
   - 告知 AI 当前身份（狼人/预言家/女巫/猎人/平民）
   - 告知角色规则（如：狼人需伪装，预言家可跳身份）
   - 告知性格特点（攻击性、逻辑性、发言风格）

2. **构建 User Prompt**（当前局势信息）
   - 当前天数、存活玩家列表
   - 昨夜死亡信息（平安夜或某人死亡）
   - 角色专属信息（狼人可见队友、预言家可见查验结果）
   - 历史发言记录（最近 10 条）
   - 怀疑度信息（最怀疑谁、觉得谁是好人）

3. **调用 DeepSeek API**
   ```
   POST https://tokendance.space/gateway/v1/chat/completions
   Authorization: Bearer {API_KEY}
   Body: { model, messages: [system, user], temperature: 0.8, max_tokens: 300 }
   ```

4. **展示与存储**
   - 先展示「思考过程」（内心独白，灰蓝虚线气泡）
   - 再展示「发言内容」（角色发言，普通气泡）
   - 发言存入历史记录，供后续 AI 引用

5. **降级机制**
   - API 调用失败时，自动回退到本地规则引擎生成发言
   - 游戏不会中断，玩家无感知

---

## 四、技术栈清单

| 层级 | 技术/工具 | 说明 |
|---|---|---|
| **前端框架** | 原生 HTML5 + CSS3 + JavaScript (ES6+) | 零依赖，单文件应用 |
| **UI 样式** | CSS Variables + Flex/Grid 布局 | 支持暗黑/白天模式切换 |
| **AI 服务** | DeepSeek API (deepseek-v4-flash-0731) | 通过 tokendance.space 网关访问 |
| **API 调用** | 原生 Fetch API | 前端直连，无需后端服务器 |
| **数据存储** | localStorage | 保存 API Key、用户设置 |
| **部署平台** | GitHub Pages | 静态页面托管，免费且稳定 |
| **开发环境** | Windows + Git Bash + Node.js | 本地调试与语法验证 |

### 文件结构

```
werewolf-game/
├── werewolf.html      # 主文件（单文件应用，包含 HTML/CSS/JS）
├── proxy.py           # 可选：本地 CORS 代理脚本（开发调试用）
├── README.md          # 本文件
└── (截图等资产文件)    # 项目截图、演示图
```

### 核心功能模块（JS 架构）

| 模块 | 函数/区域 | 职责 |
|---|---|---|
| 配置区 | `ROLES`, `ROLE_NAMES`, `PERSONALITIES` | 角色定义、身份名称、AI 性格库 |
| 游戏引擎 | `initGame()`, `createPlayers()`, `beginNight()`, `beginDay()` | 状态管理、流程控制 |
| 渲染层 | `renderPlayers()`, `updatePhaseLabel()`, `setActionBar()` | DOM 更新、UI 反馈 |
| AI 接口 | `deepseekAPIChat()`, `buildSystemPrompt()`, `buildApiUserPrompt()` | DeepSeek API 调用、Prompt 工程 |
| 思考模块 | `deepseekThink()`, `generateDeepSeekThink()` | 内心独白生成（API + 本地降级） |
| 发言模块 | `generateAISpeech()`, `generateAISpeechApi()` | 角色发言生成（API + 本地降级） |
| 投票模块 | `aiVoteDecision()`, `votePhase()`, `resolveVote()` | 投票逻辑、平票处理 |
| 信息隔离 | `buildSpeechContext()` | 控制每个 AI 可见的信息范围 |
| 怀疑度系统 | `updateSuspicionFromSpeech()` | 基于发言动态调整信任评分 |
| 结算系统 | `checkGameOver()`, `endGame()` | 胜负判定、身份复盘 |
| 设置面板 | `toggleSettings()`, `checkApiConnection()` | 配置管理、API 状态检测 |

---

## 五、更新日志

| 版本 | 日期 | 更新内容 |
|---|---|---|
| v1.0 | 2025-08-03 | 初始版本，接入 DeepSeek API，支持 9 人经典局 |

---

## 六、参与贡献

本项目为个人学习项目，欢迎 Fork 和修改。核心扩展方向：
- 接入更多 AI 模型（OpenAI、Anthropic 等）
- 增加 12 人局、狼王局等进阶玩法
- 添加语音合成（TTS）读出 AI 发言
- 支持多人类玩家联机

---

**License**: MIT
