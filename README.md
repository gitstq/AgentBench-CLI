<p align="center">
  <a href="#简体中文">简体中文</a> &nbsp;|&nbsp;
  <a href="#繁體中文">繁體中文</a> &nbsp;|&nbsp;
  <a href="#english">English</a>
</p>

---

## 简体中文

<p align="center">
  <img src="https://img.shields.io/badge/version-v1.0.0-blue.svg" alt="version" />
  <img src="https://img.shields.io/badge/python-3.8%2B-green.svg" alt="python" />
  <img src="https://img.shields.io/badge/license-MIT-orange.svg" alt="license" />
  <img src="https://img.shields.io/badge/dependencies-zero-ff69b4.svg" alt="zero deps" />
</p>

<h1 align="center">AgentBench-CLI</h1>

<p align="center">
  <strong>轻量级终端 AI Agent 技能测试与基准评估引擎</strong><br/>
  <em>一行命令，全面评估你的 LLM Agent 能力</em>
</p>

---

### 🎉 项目介绍

**AgentBench-CLI** 是一款专为 AI 开发者打造的轻量级终端工具，用于对大语言模型（LLM）Agent 的核心能力进行系统化测试与基准评估。

**核心价值：**
- 🎯 **快速评估** — 一条命令即可启动全面的能力测试，无需复杂配置
- 📊 **客观量化** — 通过标准化评分体系，将 Agent 能力转化为可量化的数据指标
- 🔍 **多维洞察** — 覆盖代码生成、逻辑推理、工具调用等 10 大核心场景，全面揭示模型能力边界

**解决的痛点：**
- 市面上缺乏轻量级、零依赖的 Agent 评估工具
- 不同 LLM 之间缺乏统一的对比基准
- 开发者难以快速定位模型的短板与优势

**差异化亮点：**
- ⚡ **零外部依赖** — 纯 Python 标准库实现，`pip install` 即用，无任何第三方包
- 📺 **TUI 交互式仪表盘** — ANSI 彩色进度条、实时状态更新，测试过程一目了然
- 🔄 **多 LLM 后端** — 同时支持 OpenAI、Anthropic Claude、智谱 GLM，一套工具评估所有模型
- 📈 **六级评分体系** — S/A/B/C/D/F 精细化评级，直观反映能力水平

---

### ✨ 核心特性

- 🧪 **10 大测试场景，37 个测试用例** — 覆盖代码生成、逻辑推理、工具调用、多轮对话、文本摘要、翻译、数学计算、JSON 处理、指令遵循、安全检测
- 🤖 **多 LLM 后端支持** — 兼容 OpenAI API、Anthropic Claude、智谱 GLM，轻松扩展更多后端
- 📊 **TUI 交互式仪表盘** — ANSI 彩色进度条、实时状态更新，终端内即可掌控全局
- 📝 **多格式报告输出** — 支持 JSON / CSV / Markdown / HTML 四种格式，满足不同分析需求
- ⚡ **零外部依赖** — 纯 Python 标准库实现，安装即用，无环境冲突
- 🔄 **并发测试执行** — 多 Worker 并发，超时控制，自动重试机制，高效稳定
- 📈 **S/A/B/C/D/F 六级评分系统** — 精细化评级，快速定位模型优势与短板
- 🔧 **灵活的 CLI 接口** — 丰富的参数配置，支持场景筛选、自定义 API 地址等

---

### 🚀 快速开始

**环境要求：**
- Python 3.8 或更高版本
- 一个可用的 LLM API Key（OpenAI / Claude / GLM）

**安装方式：**

```bash
# 方式一：通过 pip 直接安装
pip install git+https://github.com/gitstq/AgentBench-CLI.git

# 方式二：克隆仓库后本地安装
git clone https://github.com/gitstq/AgentBench-CLI.git
cd AgentBench-CLI
pip install -e .
```

**运行你的第一次测试：**

```bash
# 使用 OpenAI GPT-4 运行全部测试
agentbench run --model gpt-4 --api-key sk-xxx --provider openai

# 使用 Anthropic Claude 运行全部测试
agentbench run --model claude-3 --api-key sk-xxx --provider claude

# 使用智谱 GLM 运行全部测试
agentbench run --model glm-4 --api-key xxx --provider glm
```

就是这么简单！测试完成后，你将看到完整的评分结果和详细报告。

---

### 📖 详细使用指南

#### 进阶用法

**指定测试场景：**

```bash
# 仅运行代码生成和数学计算场景
agentbench run --model gpt-4 --api-key sk-xxx --scenarios code_generation,math
```

**自定义 API 地址（适用于自部署模型）：**

```bash
agentbench run --model my-model --api-key sk-xxx --api-base https://your-api.com/v1 --provider openai
```

**选择报告输出格式：**

```bash
# 输出 HTML 格式报告
agentbench run --model gpt-4 --api-key sk-xxx --output html

# 输出 Markdown 格式报告
agentbench run --model gpt-4 --api-key sk-xxx --output markdown
```

**调整并发与超时参数：**

```bash
# 8 个并发 Worker，每个测试超时 60 秒，最多重试 3 次
agentbench run --model gpt-4 --api-key sk-xxx --workers 8 --timeout 60 --max-retries 3
```

#### 完整参数说明

| 参数 | 简写 | 说明 | 默认值 |
|------|------|------|--------|
| `--model` | `-m` | 模型名称（如 gpt-4、claude-3-opus、glm-4） | 必填 |
| `--api-key` | `-k` | LLM 提供商的 API Key | 必填 |
| `--api-base` | `-b` | 自定义 API 基础 URL | 无 |
| `--provider` | `-p` | LLM 提供商（openai / claude / glm） | `openai` |
| `--scenarios` | `-s` | 逗号分隔的场景列表 | 全部 |
| `--output` | `-o` | 报告格式（json / csv / markdown / html） | `json` |
| `--output-dir` | `-d` | 报告保存目录 | `./reports` |
| `--cases` | `-c` | 每个场景的测试用例数 | `1` |
| `--workers` | `-w` | 最大并发 Worker 数 | `4` |
| `--timeout` | `-t` | 单个测试超时时间（秒） | `120` |
| `--max-retries` | | 失败后最大重试次数 | `2` |
| `--verbose` | `-v` | 启用详细输出 | 关闭 |
| `--no-color` | | 禁用彩色输出 | 关闭 |

#### 其他命令

```bash
# 查看所有可用的测试场景
agentbench list

# 对比两份测试报告
agentbench compare report1.json report2.json

# 启动交互式仪表盘查看报告
agentbench dashboard --report report.json
```

#### 使用场景示例

**场景一：模型选型对比**

```bash
# 测试 GPT-4
agentbench run --model gpt-4 --api-key sk-xxx --provider openai --output json

# 测试 Claude-3
agentbench run --model claude-3 --api-key sk-xxx --provider claude --output json

# 对比结果
agentbench compare reports/agentbench_gpt-4_xxx.json reports/agentbench_claude-3_xxx.json
```

**场景二：CI/CD 集成**

```bash
# 在 CI 中运行测试，输出 JSON 报告供后续分析
agentbench run --model gpt-4 --api-key $OPENAI_KEY --output json --no-color --workers 8
```

**场景三：专注评估代码能力**

```bash
# 仅测试代码生成场景，增加测试用例数量
agentbench run --model gpt-4 --api-key sk-xxx --scenarios code_generation --cases 5
```

---

### 💡 设计思路与迭代规划

**设计理念：**

AgentBench-CLI 的核心设计哲学是 **"轻量但不简陋"** 。我们相信，一个好的评估工具应该：

1. **零门槛上手** — 不需要 Docker、不需要复杂的环境配置，`pip install` 即可使用
2. **标准库优先** — 零外部依赖意味着零版本冲突，在任何 Python 环境中都能稳定运行
3. **终端原生** — TUI 仪表盘让开发者在自己最熟悉的环境中完成评估，无需切换到浏览器
4. **可扩展架构** — 模块化的场景设计和 Provider 抽象，方便社区贡献新的测试场景和 LLM 后端

**技术选型：**

- **纯 Python 标准库** — `asyncio`、`concurrent.futures`、`argparse`、`json`、`csv`、`html` 等，确保零依赖
- **Provider 抽象层** — 统一的 LLM 调用接口，通过适配器模式支持不同 API 协议
- **场景注册机制** — 每个测试场景独立封装，支持动态发现和按需加载
- **评分引擎** — 基于多维度加权评分，结合通过率和响应质量，输出 S/A/B/C/D/F 等级

**后续计划：**

- [ ] 支持更多 LLM 后端（如 Google Gemini、Mistral、本地 Ollama 等）
- [ ] 增加自定义测试场景支持（用户可编写 YAML/JSON 定义测试用例）
- [ ] 引入历史趋势追踪，可视化模型能力变化
- [ ] 提供预设评估配置（如"代码助手评估包"、"对话能力评估包"）
- [ ] 支持流式输出展示（Streaming）测试过程
- [ ] 开发 Web 版仪表盘，提供更丰富的可视化图表

---

### 📦 安装与部署指南

**系统要求：**

| 项目 | 最低要求 |
|------|----------|
| 操作系统 | Windows / macOS / Linux |
| Python | 3.8+ |
| 网络连接 | 需要访问对应 LLM API 端点 |
| 外部依赖 | 无 |

**安装步骤：**

```bash
# 1. 确认 Python 版本
python --version  # 需要 3.8 或更高

# 2. 安装 AgentBench-CLI
pip install git+https://github.com/gitstq/AgentBench-CLI.git

# 3. 验证安装
agentbench --version
```

**离线安装：**

```bash
# 在有网络的机器上下载源码
git clone https://github.com/gitstq/AgentBench-CLI.git
tar czf agentbench-cli.tar.gz AgentBench-CLI/

# 在目标机器上安装
tar xzf agentbench-cli.tar.gz
cd AgentBench-CLI
pip install -e .
```

**卸载：**

```bash
pip uninstall agentbench-cli
```

---

### 🤝 贡献指南

我们欢迎并鼓励社区贡献！无论是提交 Bug、改进文档还是添加新功能，你的参与都让 AgentBench-CLI 变得更好。

**贡献流程：**

1. **Fork** 本仓库
2. 创建特性分支：`git checkout -b feature/your-feature-name`
3. 提交更改：`git commit -m 'Add some feature'`
4. 推送分支：`git push origin feature/your-feature-name`
5. 提交 **Pull Request**

**贡献方向：**

- 🧪 添加新的测试场景和测试用例
- 🤖 接入新的 LLM 后端
- 📊 优化报告模板和可视化效果
- 📖 完善文档和翻译
- 🐛 修复 Bug 和改进性能

**代码规范：**

- 遵循 PEP 8 编码规范
- 添加适当的类型注解
- 为新功能编写单元测试
- 保持零外部依赖的原则

---

### 📄 开源协议

本项目基于 [MIT License](LICENSE) 开源。

```
MIT License

Copyright (c) 2024 AgentBench Team

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq/AgentBench-CLI">AgentBench Team</a>
</p>

---
---

## 繁體中文

<p align="center">
  <img src="https://img.shields.io/badge/version-v1.0.0-blue.svg" alt="version" />
  <img src="https://img.shields.io/badge/python-3.8%2B-green.svg" alt="python" />
  <img src="https://img.shields.io/badge/license-MIT-orange.svg" alt="license" />
  <img src="https://img.shields.io/badge/dependencies-zero-ff69b4.svg" alt="zero deps" />
</p>

<h1 align="center">AgentBench-CLI</h1>

<p align="center">
  <strong>輕量級終端 AI Agent 技能測試與基準評估引擎</strong><br/>
  <em>一條命令，全面評估你的 LLM Agent 能力</em>
</p>

---

### 🎉 專案介紹

**AgentBench-CLI** 是一款專為 AI 開發者打造的輕量級終端工具，用於對大型語言模型（LLM）Agent 的核心能力進行系統化測試與基準評估。

**核心價值：**
- 🎯 **快速評估** — 一條命令即可啟動全面的能力測試，無需複雜配置
- 📊 **客觀量化** — 透過標準化評分體系，將 Agent 能力轉化為可量化的資料指標
- 🔍 **多維洞察** — 涵蓋程式碼生成、邏輯推理、工具呼叫等 10 大核心場景，全面揭示模型能力邊界

**解決的痛點：**
- 市面上缺乏輕量級、零依賴的 Agent 評估工具
- 不同 LLM 之間缺乏統一的對比基準
- 開發者難以快速定位模型的短板與優勢

**差異化亮點：**
- ⚡ **零外部依賴** — 純 Python 標準函式庫實作，`pip install` 即用，無任何第三方套件
- 📺 **TUI 互動式儀表板** — ANSI 彩色進度條、即時狀態更新，測試過程一目瞭然
- 🔄 **多 LLM 後端** — 同時支援 OpenAI、Anthropic Claude、智譜 GLM，一套工具評估所有模型
- 📈 **六級評分體系** — S/A/B/C/D/F 精細化評級，直觀反映能力水準

---

### ✨ 核心特性

- 🧪 **10 大測試場景，37 個測試用例** — 涵蓋程式碼生成、邏輯推理、工具呼叫、多輪對話、文本摘要、翻譯、數學計算、JSON 處理、指令遵循、安全檢測
- 🤖 **多 LLM 後端支援** — 相容 OpenAI API、Anthropic Claude、智譜 GLM，輕鬆擴充更多後端
- 📊 **TUI 互動式儀表板** — ANSI 彩色進度條、即時狀態更新，終端內即可掌控全局
- 📝 **多格式報告輸出** — 支援 JSON / CSV / Markdown / HTML 四種格式，滿足不同分析需求
- ⚡ **零外部依賴** — 純 Python 標準函式庫實作，安裝即用，無環境衝突
- 🔄 **並行測試執行** — 多 Worker 並行，逾時控制，自動重試機制，高效穩定
- 📈 **S/A/B/C/D/F 六級評分系統** — 精細化評級，快速定位模型優勢與短板
- 🔧 **靈活的 CLI 介面** — 豐富的參數配置，支援場景篩選、自訂 API 位址等

---

### 🚀 快速開始

**環境要求：**
- Python 3.8 或更高版本
- 一個可用的 LLM API Key（OpenAI / Claude / GLM）

**安裝方式：**

```bash
# 方式一：透過 pip 直接安裝
pip install git+https://github.com/gitstq/AgentBench-CLI.git

# 方式二：複製倉庫後本地安裝
git clone https://github.com/gitstq/AgentBench-CLI.git
cd AgentBench-CLI
pip install -e .
```

**執行你的第一次測試：**

```bash
# 使用 OpenAI GPT-4 執行全部測試
agentbench run --model gpt-4 --api-key sk-xxx --provider openai

# 使用 Anthropic Claude 執行全部測試
agentbench run --model claude-3 --api-key sk-xxx --provider claude

# 使用智譜 GLM 執行全部測試
agentbench run --model glm-4 --api-key xxx --provider glm
```

就是這麼簡單！測試完成後，你將看到完整的評分結果和詳細報告。

---

### 📖 詳細使用指南

#### 進階用法

**指定測試場景：**

```bash
# 僅執行程式碼生成和數學計算場景
agentbench run --model gpt-4 --api-key sk-xxx --scenarios code_generation,math
```

**自訂 API 位址（適用於自部署模型）：**

```bash
agentbench run --model my-model --api-key sk-xxx --api-base https://your-api.com/v1 --provider openai
```

**選擇報告輸出格式：**

```bash
# 輸出 HTML 格式報告
agentbench run --model gpt-4 --api-key sk-xxx --output html

# 輸出 Markdown 格式報告
agentbench run --model gpt-4 --api-key sk-xxx --output markdown
```

**調整並行與逾時參數：**

```bash
# 8 個並行 Worker，每個測試逾時 60 秒，最多重試 3 次
agentbench run --model gpt-4 --api-key sk-xxx --workers 8 --timeout 60 --max-retries 3
```

#### 完整參數說明

| 參數 | 簡寫 | 說明 | 預設值 |
|------|------|------|--------|
| `--model` | `-m` | 模型名稱（如 gpt-4、claude-3-opus、glm-4） | 必填 |
| `--api-key` | `-k` | LLM 提供商的 API Key | 必填 |
| `--api-base` | `-b` | 自訂 API 基礎 URL | 無 |
| `--provider` | `-p` | LLM 提供商（openai / claude / glm） | `openai` |
| `--scenarios` | `-s` | 逗號分隔的場景列表 | 全部 |
| `--output` | `-o` | 報告格式（json / csv / markdown / html） | `json` |
| `--output-dir` | `-d` | 報告儲存目錄 | `./reports` |
| `--cases` | `-c` | 每個場景的測試用例數 | `1` |
| `--workers` | `-w` | 最大並行 Worker 數 | `4` |
| `--timeout` | `-t` | 單個測試逾時時間（秒） | `120` |
| `--max-retries` | | 失敗後最大重試次數 | `2` |
| `--verbose` | `-v` | 啟用詳細輸出 | 關閉 |
| `--no-color` | | 停用彩色輸出 | 關閉 |

#### 其他命令

```bash
# 查看所有可用的測試場景
agentbench list

# 對比兩份測試報告
agentbench compare report1.json report2.json

# 啟動互動式儀表板查看報告
agentbench dashboard --report report.json
```

#### 使用場景範例

**場景一：模型選型對比**

```bash
# 測試 GPT-4
agentbench run --model gpt-4 --api-key sk-xxx --provider openai --output json

# 測試 Claude-3
agentbench run --model claude-3 --api-key sk-xxx --provider claude --output json

# 對比結果
agentbench compare reports/agentbench_gpt-4_xxx.json reports/agentbench_claude-3_xxx.json
```

**場景二：CI/CD 整合**

```bash
# 在 CI 中執行測試，輸出 JSON 報告供後續分析
agentbench run --model gpt-4 --api-key $OPENAI_KEY --output json --no-color --workers 8
```

**場景三：專注評估程式碼能力**

```bash
# 僅測試程式碼生成場景，增加測試用例數量
agentbench run --model gpt-4 --api-key sk-xxx --scenarios code_generation --cases 5
```

---

### 💡 設計思路與迭代規劃

**設計理念：**

AgentBench-CLI 的核心設計哲學是 **「輕量但不簡陋」** 。我們相信，一個好的評估工具應該：

1. **零門檻上手** — 不需要 Docker、不需要複雜的環境配置，`pip install` 即可使用
2. **標準函式庫優先** — 零外部依賴意味著零版本衝突，在任何 Python 環境中都能穩定運行
3. **終端原生** — TUI 儀表板讓開發者在自己最熟悉的環境中完成評估，無需切換到瀏覽器
4. **可擴充架構** — 模組化的場景設計和 Provider 抽象，方便社群貢獻新的測試場景和 LLM 後端

**技術選型：**

- **純 Python 標準函式庫** — `asyncio`、`concurrent.futures`、`argparse`、`json`、`csv`、`html` 等，確保零依賴
- **Provider 抽象層** — 統一的 LLM 呼叫介面，透過配接器模式支援不同 API 協議
- **場景註冊機制** — 每個測試場景獨立封裝，支援動態發現和按需載入
- **評分引擎** — 基於多維度加權評分，結合通過率和回應品質，輸出 S/A/B/C/D/F 等級

**後續計畫：**

- [ ] 支援更多 LLM 後端（如 Google Gemini、Mistral、本地 Ollama 等）
- [ ] 增加自訂測試場景支援（使用者可編寫 YAML/JSON 定義測試用例）
- [ ] 引入歷史趨勢追蹤，視覺化模型能力變化
- [ ] 提供預設評估配置（如「程式碼助手評估包」、「對話能力評估包」）
- [ ] 支援串流輸出展示（Streaming）測試過程
- [ ] 開發 Web 版儀表板，提供更豐富的視覺化圖表

---

### 📦 安裝與部署指南

**系統要求：**

| 項目 | 最低要求 |
|------|----------|
| 作業系統 | Windows / macOS / Linux |
| Python | 3.8+ |
| 網路連線 | 需要存取對應 LLM API 端點 |
| 外部依賴 | 無 |

**安裝步驟：**

```bash
# 1. 確認 Python 版本
python --version  # 需要 3.8 或更高

# 2. 安裝 AgentBench-CLI
pip install git+https://github.com/gitstq/AgentBench-CLI.git

# 3. 驗證安裝
agentbench --version
```

**離線安裝：**

```bash
# 在有網路的機器上下載原始碼
git clone https://github.com/gitstq/AgentBench-CLI.git
tar czf agentbench-cli.tar.gz AgentBench-CLI/

# 在目標機器上安裝
tar xzf agentbench-cli.tar.gz
cd AgentBench-CLI
pip install -e .
```

**解除安裝：**

```bash
pip uninstall agentbench-cli
```

---

### 🤝 貢獻指南

我們歡迎並鼓勵社群貢獻！無論是提交 Bug、改進文件還是新增功能，你的參與都讓 AgentBench-CLI 變得更好。

**貢獻流程：**

1. **Fork** 本倉庫
2. 建立特性分支：`git checkout -b feature/your-feature-name`
3. 提交變更：`git commit -m 'Add some feature'`
4. 推送分支：`git push origin feature/your-feature-name`
5. 提交 **Pull Request**

**貢獻方向：**

- 🧪 新增新的測試場景和測試用例
- 🤖 接入新的 LLM 後端
- 📊 優化報告範本和視覺化效果
- 📖 完善文件和翻譯
- 🐛 修復 Bug 和改進效能

**程式碼規範：**

- 遵循 PEP 8 編碼規範
- 新增適當的型別註解
- 為新功能撰寫單元測試
- 保持零外部依賴的原則

---

### 📄 開源協議

本專案基於 [MIT License](LICENSE) 開源。

```
MIT License

Copyright (c) 2024 AgentBench Team

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq/AgentBench-CLI">AgentBench Team</a>
</p>

---
---

## English

<p align="center">
  <img src="https://img.shields.io/badge/version-v1.0.0-blue.svg" alt="version" />
  <img src="https://img.shields.io/badge/python-3.8%2B-green.svg" alt="python" />
  <img src="https://img.shields.io/badge/license-MIT-orange.svg" alt="license" />
  <img src="https://img.shields.io/badge/dependencies-zero-ff69b4.svg" alt="zero deps" />
</p>

<h1 align="center">AgentBench-CLI</h1>

<p align="center">
  <strong>Lightweight Terminal AI Agent Skill Testing & Benchmark Engine</strong><br/>
  <em>One command to comprehensively evaluate your LLM Agent capabilities</em>
</p>

---

### 🎉 About

**AgentBench-CLI** is a lightweight terminal tool designed for AI developers to systematically test and benchmark the core capabilities of Large Language Model (LLM) Agents.

**Core Value:**
- 🎯 **Rapid Assessment** — Launch a comprehensive capability test with a single command, no complex setup required
- 📊 **Objective Quantification** — Transform Agent capabilities into quantifiable metrics through a standardized scoring system
- 🔍 **Multi-dimensional Insights** — Covering 10 core scenarios including code generation, logical reasoning, and tool calling, fully revealing model capability boundaries

**Problems We Solve:**
- Lack of lightweight, zero-dependency Agent evaluation tools on the market
- No unified benchmark for comparing different LLMs
- Difficulty for developers to quickly identify model strengths and weaknesses

**What Makes Us Different:**
- ⚡ **Zero External Dependencies** — Built entirely with Python standard library, ready to use with `pip install`, no third-party packages
- 📺 **TUI Interactive Dashboard** — ANSI colored progress bars, real-time status updates, full visibility into the testing process
- 🔄 **Multi-LLM Backend** — Supports OpenAI, Anthropic Claude, and Zhipu GLM simultaneously, evaluate all models with one tool
- 📈 **Six-Tier Grading System** — S/A/B/C/D/F fine-grained ratings, intuitively reflecting capability levels

---

### ✨ Key Features

- 🧪 **10 Test Scenarios, 37 Test Cases** — Covering code generation, logical reasoning, tool calling, multi-turn conversation, text summarization, translation, mathematical computation, JSON processing, instruction following, and safety detection
- 🤖 **Multi-LLM Backend Support** — Compatible with OpenAI API, Anthropic Claude, and Zhipu GLM, easily extensible to more backends
- 📊 **TUI Interactive Dashboard** — ANSI colored progress bars with real-time status updates, full control from your terminal
- 📝 **Multi-format Report Output** — Supports JSON / CSV / Markdown / HTML formats to meet diverse analysis needs
- ⚡ **Zero External Dependencies** — Pure Python standard library implementation, install and run, no environment conflicts
- 🔄 **Concurrent Test Execution** — Multi-worker concurrency, timeout control, and automatic retry mechanisms for efficiency and stability
- 📈 **S/A/B/C/D/F Six-Tier Grading System** — Fine-grained ratings to quickly identify model strengths and weaknesses
- 🔧 **Flexible CLI Interface** — Rich parameter configuration, supporting scenario filtering, custom API URLs, and more

---

### 🚀 Quick Start

**Prerequisites:**
- Python 3.8 or later
- An available LLM API Key (OpenAI / Claude / GLM)

**Installation:**

```bash
# Option 1: Install directly via pip
pip install git+https://github.com/gitstq/AgentBench-CLI.git

# Option 2: Clone the repository and install locally
git clone https://github.com/gitstq/AgentBench-CLI.git
cd AgentBench-CLI
pip install -e .
```

**Run Your First Test:**

```bash
# Run all tests with OpenAI GPT-4
agentbench run --model gpt-4 --api-key sk-xxx --provider openai

# Run all tests with Anthropic Claude
agentbench run --model claude-3 --api-key sk-xxx --provider claude

# Run all tests with Zhipu GLM
agentbench run --model glm-4 --api-key xxx --provider glm
```

It's that simple! After the test completes, you'll see the full grading results and a detailed report.

---

### 📖 Detailed Usage Guide

#### Advanced Usage

**Specify Test Scenarios:**

```bash
# Run only code generation and math scenarios
agentbench run --model gpt-4 --api-key sk-xxx --scenarios code_generation,math
```

**Custom API Base URL (for self-hosted models):**

```bash
agentbench run --model my-model --api-key sk-xxx --api-base https://your-api.com/v1 --provider openai
```

**Choose Report Output Format:**

```bash
# Output HTML format report
agentbench run --model gpt-4 --api-key sk-xxx --output html

# Output Markdown format report
agentbench run --model gpt-4 --api-key sk-xxx --output markdown
```

**Adjust Concurrency and Timeout Parameters:**

```bash
# 8 concurrent workers, 60s timeout per test, up to 3 retries
agentbench run --model gpt-4 --api-key sk-xxx --workers 8 --timeout 60 --max-retries 3
```

#### Complete Parameter Reference

| Parameter | Short | Description | Default |
|-----------|-------|-------------|---------|
| `--model` | `-m` | Model name (e.g., gpt-4, claude-3-opus, glm-4) | Required |
| `--api-key` | `-k` | API key for the LLM provider | Required |
| `--api-base` | `-b` | Custom API base URL | None |
| `--provider` | `-p` | LLM provider (openai / claude / glm) | `openai` |
| `--scenarios` | `-s` | Comma-separated list of scenarios | All |
| `--output` | `-o` | Report format (json / csv / markdown / html) | `json` |
| `--output-dir` | `-d` | Directory to save reports | `./reports` |
| `--cases` | `-c` | Number of test cases per scenario | `1` |
| `--workers` | `-w` | Maximum concurrent workers | `4` |
| `--timeout` | `-t` | Timeout per test in seconds | `120` |
| `--max-retries` | | Max retries per test on failure | `2` |
| `--verbose` | `-v` | Enable verbose output | Off |
| `--no-color` | | Disable colored output | Off |

#### Other Commands

```bash
# List all available test scenarios
agentbench list

# Compare two benchmark reports
agentbench compare report1.json report2.json

# Launch interactive dashboard to view a report
agentbench dashboard --report report.json
```

#### Usage Scenarios

**Scenario 1: Model Selection Comparison**

```bash
# Test GPT-4
agentbench run --model gpt-4 --api-key sk-xxx --provider openai --output json

# Test Claude-3
agentbench run --model claude-3 --api-key sk-xxx --provider claude --output json

# Compare results
agentbench compare reports/agentbench_gpt-4_xxx.json reports/agentbench_claude-3_xxx.json
```

**Scenario 2: CI/CD Integration**

```bash
# Run tests in CI pipeline, output JSON report for further analysis
agentbench run --model gpt-4 --api-key $OPENAI_KEY --output json --no-color --workers 8
```

**Scenario 3: Focused Code Capability Assessment**

```bash
# Test only the code generation scenario with more test cases
agentbench run --model gpt-4 --api-key sk-xxx --scenarios code_generation --cases 5
```

---

### 💡 Design Philosophy & Roadmap

**Design Philosophy:**

The core design philosophy of AgentBench-CLI is **"Lightweight but not simplistic"**. We believe a good evaluation tool should:

1. **Zero Barrier to Entry** — No Docker, no complex environment setup, just `pip install` and go
2. **Standard Library First** — Zero external dependencies means zero version conflicts, stable operation in any Python environment
3. **Terminal Native** — The TUI dashboard lets developers complete evaluations in their most familiar environment, no browser switching needed
4. **Extensible Architecture** — Modular scenario design and Provider abstraction make it easy for the community to contribute new test scenarios and LLM backends

**Technical Choices:**

- **Pure Python Standard Library** — `asyncio`, `concurrent.futures`, `argparse`, `json`, `csv`, `html`, etc., ensuring zero dependencies
- **Provider Abstraction Layer** — Unified LLM call interface using the adapter pattern to support different API protocols
- **Scenario Registration Mechanism** — Each test scenario is independently encapsulated, supporting dynamic discovery and on-demand loading
- **Scoring Engine** — Multi-dimensional weighted scoring combining pass rate and response quality, outputting S/A/B/C/D/F grades

**Roadmap:**

- [ ] Support more LLM backends (Google Gemini, Mistral, local Ollama, etc.)
- [ ] Add custom test scenario support (users can write YAML/JSON to define test cases)
- [ ] Introduce historical trend tracking with visualized model capability changes
- [ ] Provide preset evaluation profiles (e.g., "Code Assistant Profile", "Conversation Capability Profile")
- [ ] Support streaming output for the testing process
- [ ] Develop a web-based dashboard with richer visualization charts

---

### 📦 Installation & Deployment Guide

**System Requirements:**

| Item | Minimum Requirement |
|------|-------------------|
| Operating System | Windows / macOS / Linux |
| Python | 3.8+ |
| Network | Access to the corresponding LLM API endpoint |
| External Dependencies | None |

**Installation Steps:**

```bash
# 1. Verify Python version
python --version  # Requires 3.8 or later

# 2. Install AgentBench-CLI
pip install git+https://github.com/gitstq/AgentBench-CLI.git

# 3. Verify installation
agentbench --version
```

**Offline Installation:**

```bash
# Download source code on a machine with internet access
git clone https://github.com/gitstq/AgentBench-CLI.git
tar czf agentbench-cli.tar.gz AgentBench-CLI/

# Install on the target machine
tar xzf agentbench-cli.tar.gz
cd AgentBench-CLI
pip install -e .
```

**Uninstall:**

```bash
pip uninstall agentbench-cli
```

---

### 🤝 Contributing

We welcome and encourage community contributions! Whether it's reporting bugs, improving documentation, or adding new features, your involvement makes AgentBench-CLI better.

**Contribution Workflow:**

1. **Fork** this repository
2. Create a feature branch: `git checkout -b feature/your-feature-name`
3. Commit your changes: `git commit -m 'Add some feature'`
4. Push the branch: `git push origin feature/your-feature-name`
5. Submit a **Pull Request**

**Areas of Contribution:**

- 🧪 Add new test scenarios and test cases
- 🤖 Integrate new LLM backends
- 📊 Improve report templates and visualizations
- 📖 Enhance documentation and translations
- 🐛 Fix bugs and improve performance

**Code Guidelines:**

- Follow PEP 8 coding standards
- Add appropriate type annotations
- Write unit tests for new features
- Maintain the zero external dependency principle

---

### 📄 License

This project is licensed under the [MIT License](LICENSE).

```
MIT License

Copyright (c) 2024 AgentBench Team

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq/AgentBench-CLI">AgentBench Team</a>
</p>
