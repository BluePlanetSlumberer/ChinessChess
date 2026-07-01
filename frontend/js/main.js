/**
 * 主入口 - 初始化中国象棋游戏
 */

(function () {
    'use strict';

    let gameController;
    let boardRenderer;

    /** 初始化 */
    async function init() {
        // 创建棋盘渲染器
        boardRenderer = new BoardRenderer('chess-board');

        // 创建游戏控制器
        gameController = new GameController(boardRenderer);

        // 设置棋盘点击回调
        boardRenderer.setOnCellClick((row, col) => {
            gameController.handleCellClick(row, col);
        });

        // 绑定按钮事件
        bindButtons();

        // 检查引擎状态
        await checkEngine();

        // 开始新游戏
        await gameController.startNewGame();
    }

    /** 绑定按钮事件 */
    function bindButtons() {
        // 新游戏
        document.getElementById('btn-new-game').addEventListener('click', async () => {
            await gameController.startNewGame();
            document.getElementById('recommend-list').innerHTML =
                '<div class="recommend-placeholder">点击下方按钮获取 AI 推荐</div>';
            boardRenderer.clearRecommendationMoves();
        });

        // 悔棋
        document.getElementById('btn-undo').addEventListener('click', async () => {
            await gameController.undoMove();
        });

        // AI 走一步
        document.getElementById('btn-ai-move').addEventListener('click', async () => {
            if (gameController.isProcessing || gameController.gameOver) return;
            if (gameController.currentPlayer !== gameController.playerColor) {
                gameController._showToast('当前已是 AI 回合', 'error');
                return;
            }
            // 强制让 AI 走（先切换到 AI 的颜色...这需要特殊处理）
            // 实际上，如果玩家想强制 AI 走，可以直接调用 AI
            gameController._showToast('请等待 AI 回合自动走子', 'error');
        });

        // AI 推荐
        document.getElementById('btn-recommend').addEventListener('click', async () => {
            await gameController.getRecommendation();
        });

        // 键盘快捷键
        document.addEventListener('keydown', (e) => {
            switch (e.key.toLowerCase()) {
                case 'n':
                    // Ctrl+N = 新游戏
                    if (e.ctrlKey || e.metaKey) {
                        e.preventDefault();
                        gameController.startNewGame();
                    }
                    break;
                case 'z':
                    // Ctrl+Z = 悔棋
                    if (e.ctrlKey || e.metaKey) {
                        e.preventDefault();
                        gameController.undoMove();
                    }
                    break;
                case 'r':
                    // R = AI 推荐
                    if (!e.ctrlKey && !e.metaKey && !e.altKey) {
                        e.preventDefault();
                        gameController.getRecommendation();
                    }
                    break;
            }
        });
    }

    /** 检查引擎状态 */
    async function checkEngine() {
        try {
            const health = await API.healthCheck();
            const engineEl = document.getElementById('engine-info');
            if (engineEl) {
                const engineType = health.ai_engine || '未知';
                const icon = health.uci_engine_available ? '🧠' : '🔍';
                engineEl.textContent = `${icon} AI 引擎：${engineType}`;
            }
        } catch (error) {
            console.warn('引擎状态检查失败:', error);
            const engineEl = document.getElementById('engine-info');
            if (engineEl) {
                engineEl.textContent = '🔍 AI 引擎：Alpha-Beta（内置）';
            }
        }
    }

    /** 页面加载完成后初始化 */
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})();
