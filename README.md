# 🇨🇳 中国象棋 (Chinese Chess)

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.9+-blue?logo=python" alt="Python">
  <img src="https://img.shields.io/badge/FastAPI-0.104+-009688?logo=fastapi" alt="FastAPI">
  <img src="https://img.shields.io/badge/License-MIT-green" alt="License">
  <img src="https://img.shields.io/badge/AI-Alpha--Beta%20%2B%20NNUE-orange" alt="AI Engine">
</p>

一个功能完整的中国象棋网页游戏，支持人机对弈，内置 Alpha-Beta 搜索引擎，并可接入 Pikafish NNUE 神经网络引擎获得职业级棋力。

---

## ✨ 功能特性

### 🎮 完整规则实现
- 全部七种棋子的走法规则（帅/将、仕/士、相/象、馬/马、車/车、炮、兵/卒）
- 将军检测与将死/困毙判定
- 蹩脚马、塞眼象、翻山炮等特殊规则
- 飞将（将帅对面）检测

### 🤖 双引擎 AI 系统
| 引擎 | 说明 | 棋力 |
|------|------|------|
| **内置 Alpha-Beta** | 迭代加深 + 置换表 + MVV-LVA 排序 + 杀手走法启发 | 业余中级 |
| **Pikafish NNUE** | UCI 协议外部引擎，基于 Stockfish 架构的高效神经网络评估 | 职业级 |

- 内置引擎：搜索深度 4 层，2 秒时限，32MB 置换表
- 外部引擎：支持 Pikafish 全平台（Windows/Linux/macOS/Android）

### 🎨 精美交互界面
- 中国风木质棋盘，楚河汉界标识
- Canvas 渲染，流畅动画
- 棋子选中高亮、合法走法提示
- AI 推荐走法可视化
- 走法历史面板

### 🛠️ 实用功能
- ↩️ **悔棋** — 自动回退玩家 + AI 两步
- 💡 **AI 推荐** — 实时分析局面，推荐前 5 个最佳走法
- ⌨️ **键盘快捷键** — `Ctrl+Z` 悔棋 · `R` 推荐走法 · `Ctrl+N` 新游戏
- 📜 **走法历史** — 完整记录每步走法

---

## 🚀 快速开始

### 环境要求

- **Python** 3.9+
- **浏览器** Chrome / Edge / Firefox（推荐最新版）

### 安装与运行

```bash
# 1. 克隆仓库
git clone https://github.com/YOUR_USERNAME/ChinessChess.git
cd ChinessChess

# 2. 安装 Python 依赖
pip install -r backend/requirements.txt

# 3. 启动后端服务
python -m backend.main

# 4. 打开浏览器访问
# http://localhost:8000
```

### （可选）安装 Pikafish 引擎

Pikafish 是基于 Stockfish 架构的中国象棋 NNUE 引擎，棋力远超内置 AI。

```bash
# 1. 从 Pikafish 官方仓库下载引擎和 NNUE 权重
#    引擎: https://github.com/official-pikafish/Pikafish/releases
#    权重: https://github.com/official-pikafish/Networks/releases
#    （项目 engines/ 目录已预置 Windows 版本）

# 2. 确保 engines/ 目录下有以下文件：
engines/
├── pikafish-avx2.exe     # 引擎可执行文件（按 CPU 选择版本）
└── pikafish.nnue          # NNUE 神经网络权重文件

# 3. 重启后端服务，启动日志会显示：
#    "Pikafish engine loaded: pikafish-avx2.exe"
```

> **引擎版本选择**：AVX2 兼容大多数现代 CPU；老旧 CPU 可选 SSE4.1 版本；支持 AVX-512 的 CPU 可选 AVX512 版本获得最佳性能。

---

## 🎯 玩法说明

1. 打开浏览器访问 `http://localhost:8000`
2. 玩家执红先手，**点击己方棋子**选中（棋子会高亮显示）
3. 棋盘上**绿色圆点**标记所有合法目标位置
4. 点击目标位置完成走子
5. AI 会自动回应（黑方）
6. 使用侧边栏按钮进行辅助操作：
   - 🔄 **新游戏** — 重新开始
   - ↩️ **悔棋** — 撤销上一步
   - 💡 **获取 AI 推荐** — 查看当前局面最佳走法

---

## 🏗️ 项目架构

```
ChinessChess/
├── backend/                    # Python 后端
│   ├── main.py                 # FastAPI 入口，路由定义
│   ├── requirements.txt        # Python 依赖
│   ├── game/                   # 游戏核心引擎
│   │   ├── constants.py        # 常量（棋子类型、颜色、方向向量）
│   │   ├── pieces.py           # 七种棋子走法规则
│   │   ├── board.py            # 棋盘表示、FEN 序列化、将军检测
│   │   └── move_generator.py   # 合法走法生成、坐标转换
│   ├── ai/                     # AI 引擎
│   │   ├── search.py           # Alpha-Beta 搜索 + 迭代加深
│   │   ├── evaluate.py         # 基于 PST 的局面评估函数
│   │   ├── transposition.py    # Zobrist 哈希置换表
│   │   └── uci_adapter.py      # UCI 协议适配器（对接 Pikafish）
│   └── models/
│       └── game_state.py       # 游戏会话管理、悔棋栈
├── frontend/                   # Web 前端
│   ├── index.html              # 主页面结构
│   ├── css/style.css           # 中国风样式（木质色调）
│   └── js/
│       ├── main.js             # 入口，事件绑定
│       ├── board.js            # Canvas 棋盘渲染引擎
│       ├── game.js             # 游戏控制器（状态管理）
│       └── api.js              # 后端 API 封装
└── engines/                    # 外部 UCI 引擎
    ├── pikafish.nnue           # NNUE 神经网络权重
    ├── Windows/                # Windows 平台引擎
    ├── Linux/                  # Linux 平台引擎
    ├── MacOS/                  # macOS (Apple Silicon) 引擎
    └── Android/                # Android ARM 引擎
```

### 技术架构图

```
┌──────────────────────────────────────────────────┐
│                    Frontend                       │
│  Canvas 棋盘 ← GameController → API 通信层        │
└────────────────────┬─────────────────────────────┘
                     │ HTTP (REST)
┌────────────────────▼─────────────────────────────┐
│                 FastAPI 后端                       │
│  ┌─────────────┐  ┌──────────────┐               │
│  │ GameSession │  │  AI Engine   │               │
│  │  - Board    │  │  - Search    │               │
│  │  - History  │  │  - Evaluate  │               │
│  │  - Undo     │  │  - TT Cache  │               │
│  └─────────────┘  └──────┬───────┘               │
│                          │                        │
│              ┌───────────▼───────────┐            │
│              │   UCI Adapter         │            │
│              │   └─ Pikafish NNUE    │ (可选)     │
│              └───────────────────────┘            │
└──────────────────────────────────────────────────┘
```

---

## 📡 API 接口

| 方法 | 路径 | 请求体 | 说明 |
|------|------|--------|------|
| `POST` | `/api/game/new` | `{player_color}` | 创建新游戏 |
| `POST` | `/api/game/move` | `{game_id, from_pos, to_pos}` | 玩家走子 |
| `POST` | `/api/game/undo` | `{game_id}` | 悔棋 |
| `POST` | `/api/game/ai-move` | `{game_id}` | 触发 AI 走子 |
| `POST` | `/api/game/recommend` | `{game_id}` | 获取 AI 推荐走法 |
| `GET` | `/api/game/state?game_id=xxx` | — | 获取局面完整状态 |
| `GET` | `/api/health` | — | 服务健康检查 |

### 请求示例

```bash
# 创建新游戏（执红）
curl -X POST http://localhost:8000/api/game/new \
  -H "Content-Type: application/json" \
  -d '{"player_color": "red"}'

# 走子（炮二平五）
curl -X POST http://localhost:8000/api/game/move \
  -H "Content-Type: application/json" \
  -d '{"game_id": "abc12345", "from_pos": "b7", "to_pos": "e7"}'

# 获取 AI 推荐
curl -X POST http://localhost:8000/api/game/recommend \
  -H "Content-Type: application/json" \
  -d '{"game_id": "abc12345"}'
```

---

## 🔧 AI 引擎详解

### 内置 Alpha-Beta 引擎

- **搜索算法**：Alpha-Beta 剪枝 + 迭代加深
- **走法排序**：MVV-LVA（最有价值受害者优先）、置换表最佳走法优先、杀手走法启发
- **局面评估**：基于棋子价值 + 位置评分表（PST）
- **缓存系统**：Zobrist 哈希 64 位置换表（32MB）
- **性能**：典型局面约 10K-50K 节点/秒（纯 Python）

### Pikafish NNUE 引擎

Pikafish 是基于 Stockfish 移植的中国象棋 UCI 引擎，使用高效更新的神经网络（NNUE）进行局面评估：

- 搜索速度远快于 Python 实现（C++，百万节点/秒级别）
- NNUE 网络通过自对弈训练（基于 Pika Xiangqi Zero 数据）
- 支持多线程搜索
- 棋力约为内置 AI 的 3-5 倍

---

## 🖥️ 开发指南

### 本地开发

```bash
# 安装依赖
pip install -r backend/requirements.txt

# 启动开发服务器（支持热重载）
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000

# 访问 API 文档
# Swagger UI: http://localhost:8000/docs
# ReDoc:      http://localhost:8000/redoc
```

### 添加新功能

- **新增走法规则**：修改 `backend/game/pieces.py` 中的对应函数
- **调整 AI 强度**：修改 `backend/ai/search.py` 中 `AISearch` 的 `max_depth` 和 `time_limit`
- **自定义评估函数**：修改 `backend/ai/evaluate.py` 调整棋子价值和 PST 表
- **前端样式**：修改 `frontend/css/style.css`，使用 CSS 变量统一调整主题色

---

## 📄 许可证

本项目采用 [MIT License](LICENSE) 开源。

`engines/` 目录中的 Pikafish 引擎及其 NNUE 权重文件遵循 [GNU General Public License v3](engines/Copying.txt)，版权归 Pikafish 项目所有。

---

## 🙏 致谢

- **[Pikafish](https://github.com/official-pikafish/Pikafish)** — 强大的开源 UCI 中国象棋引擎
- **[Stockfish](https://github.com/official-stockfish/Stockfish)** — Pikafish 的架构基础
- **[Pika Xiangqi Zero](https://www.kaggle.com/datasets/pikacat/px0data)** — NNUE 网络训练数据来源

---

<p align="center">
  <sub>Made with ♟️ for Chinese Chess lovers</sub>
</p>
