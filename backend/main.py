"""
中国象棋游戏 - FastAPI 后端服务
"""
import os
import sys
import uuid
import logging
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.game.board import Board
from backend.game.constants import RED, BLACK
from backend.game.move_generator import pos_to_algebraic, algebraic_to_pos, is_move_legal
from backend.ai.search import AISearch
from backend.ai.uci_adapter import UCIEngine
from backend.models.game_state import GameSession

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 初始化 FastAPI
app = FastAPI(
    title="中国象棋",
    description="中国象棋网页游戏，支持 AI 对战、悔棋、AI 推荐走法",
    version="1.0.0",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 全局 AI 引擎（所有会话共享）
ai_search = AISearch(max_depth=4, time_limit=2.0)

# 尝试加载 Pikafish 引擎
uci_engine = None
engines_dir = Path(__file__).parent.parent / "engines"
if engines_dir.exists():
    # 查找 Pikafish 可执行文件
    for f in engines_dir.iterdir():
        if f.is_file() and f.suffix == '.exe' and 'pikafish' in f.name.lower():
            nnue_files = list(engines_dir.glob("*.nnue"))
            nnue_path = str(nnue_files[0]) if nnue_files else None
            uci_engine = UCIEngine(str(f), nnue_path)
            if uci_engine.is_available():
                logger.info(f"Pikafish engine loaded: {f.name}")
            else:
                logger.warning(f"Pikafish engine found but failed to initialize: {f.name}")
            break

if uci_engine is None or not uci_engine.is_available():
    logger.info("Using built-in Alpha-Beta AI engine")

# 游戏会话存储
sessions = {}

# ============ 请求模型 ============

class MoveRequest(BaseModel):
    game_id: str
    from_pos: str  # e.g. "a0"
    to_pos: str    # e.g. "a1"

class GameRequest(BaseModel):
    game_id: str

class NewGameRequest(BaseModel):
    player_color: str = "red"  # "red" or "black"

# ============ API 端点 ============

@app.post("/api/game/new")
async def new_game(request: NewGameRequest = None):
    """创建新游戏"""
    game_id = uuid.uuid4().hex[:8]
    player_color = RED if (request and request.player_color == "red") else RED

    session = GameSession(game_id, ai_search, uci_engine)
    session.player_color = player_color
    session.ai_color = BLACK if player_color == RED else RED
    sessions[game_id] = session

    state = session.get_state()
    board_state = session.get_board_state()

    return {
        **state,
        **board_state,
    }


@app.post("/api/game/move")
async def make_move(request: MoveRequest):
    """玩家走子"""
    session = sessions.get(request.game_id)
    if not session:
        raise HTTPException(status_code=404, detail="游戏不存在")

    try:
        from_pos = algebraic_to_pos(request.from_pos)
        to_pos = algebraic_to_pos(request.to_pos)
    except (ValueError, IndexError):
        raise HTTPException(status_code=400, detail="无效的坐标格式")

    success, result = session.make_move(from_pos, to_pos)
    if not success:
        raise HTTPException(status_code=400, detail=result.get('error', '走子失败'))

    return result


@app.post("/api/game/undo")
async def undo_move(request: GameRequest):
    """悔棋"""
    session = sessions.get(request.game_id)
    if not session:
        raise HTTPException(status_code=404, detail="游戏不存在")

    success, result = session.undo_move()
    if not success:
        raise HTTPException(status_code=400, detail=result.get('error', '悔棋失败'))

    return result


@app.post("/api/game/ai-move")
async def ai_move(request: GameRequest):
    """AI 走一步"""
    session = sessions.get(request.game_id)
    if not session:
        raise HTTPException(status_code=404, detail="游戏不存在")

    success, result = session.get_ai_move()
    if not success:
        raise HTTPException(status_code=400, detail=result.get('error', 'AI走子失败'))

    return result


@app.post("/api/game/recommend")
async def get_recommendation(request: GameRequest):
    """获取 AI 推荐走法"""
    session = sessions.get(request.game_id)
    if not session:
        raise HTTPException(status_code=404, detail="游戏不存在")

    success, result = session.get_recommendation()
    if not success:
        raise HTTPException(status_code=400, detail=result.get('error', '无法获取推荐'))

    return result


@app.get("/api/game/state")
async def get_state(game_id: str):
    """获取游戏状态"""
    session = sessions.get(game_id)
    if not session:
        raise HTTPException(status_code=404, detail="游戏不存在")

    state = session.get_state()
    board_state = session.get_board_state()
    return {**state, **board_state}


@app.get("/api/health")
async def health_check():
    """健康检查"""
    return {
        "status": "ok",
        "uci_engine_available": uci_engine.is_available() if uci_engine else False,
        "ai_engine": "Pikafish NNUE" if (uci_engine and uci_engine.is_available()) else "Alpha-Beta",
    }


# ============ 静态文件服务 ============

frontend_dir = Path(__file__).parent.parent / "frontend"
if frontend_dir.exists():
    app.mount("/", StaticFiles(directory=str(frontend_dir), html=True), name="frontend")


# ============ 启动入口 ============

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
