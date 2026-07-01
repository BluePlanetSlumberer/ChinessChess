/**
 * API 通信模块 - 与后端 FastAPI 服务通信
 */

const API_BASE = '';

const API = {
    /**
     * 创建新游戏
     */
    async newGame(playerColor = 'red') {
        const response = await fetch(`${API_BASE}/api/game/new`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ player_color: playerColor }),
        });
        if (!response.ok) {
            const err = await response.json();
            throw new Error(err.detail || '创建游戏失败');
        }
        return response.json();
    },

    /**
     * 玩家走子
     */
    async makeMove(gameId, fromPos, toPos) {
        const response = await fetch(`${API_BASE}/api/game/move`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ game_id: gameId, from_pos: fromPos, to_pos: toPos }),
        });
        if (!response.ok) {
            const err = await response.json();
            throw new Error(err.detail || '走子失败');
        }
        return response.json();
    },

    /**
     * 悔棋
     */
    async undoMove(gameId) {
        const response = await fetch(`${API_BASE}/api/game/undo`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ game_id: gameId }),
        });
        if (!response.ok) {
            const err = await response.json();
            throw new Error(err.detail || '悔棋失败');
        }
        return response.json();
    },

    /**
     * AI 走一步
     */
    async aiMove(gameId) {
        const response = await fetch(`${API_BASE}/api/game/ai-move`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ game_id: gameId }),
        });
        if (!response.ok) {
            const err = await response.json();
            throw new Error(err.detail || 'AI走子失败');
        }
        return response.json();
    },

    /**
     * 获取 AI 推荐走法
     */
    async getRecommendation(gameId) {
        const response = await fetch(`${API_BASE}/api/game/recommend`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ game_id: gameId }),
        });
        if (!response.ok) {
            const err = await response.json();
            throw new Error(err.detail || '获取推荐失败');
        }
        return response.json();
    },

    /**
     * 获取游戏状态
     */
    async getState(gameId) {
        const response = await fetch(`${API_BASE}/api/game/state?game_id=${gameId}`);
        if (!response.ok) {
            const err = await response.json();
            throw new Error(err.detail || '获取状态失败');
        }
        return response.json();
    },

    /**
     * 健康检查
     */
    async healthCheck() {
        const response = await fetch(`${API_BASE}/api/health`);
        return response.json();
    },
};
