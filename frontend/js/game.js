/**
 * 游戏逻辑模块 - 前端游戏状态管理
 */

class GameController {
    constructor(boardRenderer) {
        this.board = boardRenderer;
        this.gameId = null;
        this.currentPlayer = 0;  // 0=RED
        this.playerColor = 0;
        this.selectedPos = null;
        this.moveHistory = [];
        this.isProcessing = false;
        this.gameOver = false;
        this.legalMoves = [];
    }

    /** 初始化新游戏 */
    async startNewGame() {
        try {
            this.isProcessing = true;
            this.setButtonsEnabled(false);

            const data = await API.newGame('red');
            this.gameId = data.game_id;
            this.currentPlayer = data.current_player;
            this.playerColor = data.player_color;
            this.gameOver = data.game_over;
            this.moveHistory = [];
            this.selectedPos = null;
            this.legalMoves = [];

            // 更新棋盘
            this.board.setPieces(data.pieces || []);
            this.board.setCurrentPlayer(this.currentPlayer);
            this.board.clearSelection();
            this.board.setLegalMoves([]);
            this.board.clearRecommendationMoves();
            this.board.setLastMove(null, null, null, null);
            this.board.setInCheck(data.in_check || false);

            // 更新 UI
            this._updateUI(data);

            // 如果 AI 先手（玩家选黑），触发 AI
            if (this.currentPlayer !== this.playerColor) {
                await this._triggerAI();
            }

            this.isProcessing = false;
            this.setButtonsEnabled(true);
            return data;
        } catch (error) {
            this.isProcessing = false;
            this.setButtonsEnabled(true);
            this._showToast(error.message, 'error');
            throw error;
        }
    }

    /** 处理棋盘点击 */
    async handleCellClick(row, col) {
        if (this.isProcessing || this.gameOver) return;
        if (this.currentPlayer !== this.playerColor) {
            this._showToast('请等待 AI 走子', 'error');
            return;
        }

        const piece = this.board._getPieceAt(row, col);

        if (this.selectedPos) {
            // 已选中棋子，尝试移动到目标位置
            const fromRow = this.selectedPos.row;
            const fromCol = this.selectedPos.col;

            // 检查是否是合法走法
            const isLegal = this.legalMoves.some(
                m => m.to_row === row && m.to_col === col
            );

            if (isLegal) {
                await this._makeMove(fromRow, fromCol, row, col);
            } else if (piece && piece.color === this.currentPlayer) {
                // 点击了己方另一个棋子，切换选中
                this._selectPiece(row, col);
            } else {
                // 点击了无效位置
                this._clearSelection();
            }
        } else {
            // 没有选中棋子，尝试选中
            if (piece && piece.color === this.currentPlayer) {
                this._selectPiece(row, col);
            }
        }
    }

    /** 选中棋子 */
    async _selectPiece(row, col) {
        this.selectedPos = { row, col };
        this.board.setSelected(row, col);

        // 获取合法走法
        try {
            const state = await API.getState(this.gameId);
            // 筛选以该位置为起点的合法走法
            const moves = (state.legal_moves || []).filter(
                m => m.from_row === row && m.from_col === col
            );
            this.legalMoves = moves;
            this.board.setLegalMoves(moves);
        } catch (error) {
            console.error('获取合法走法失败:', error);
            this.board.setLegalMoves([]);
        }
    }

    /** 清除选中 */
    _clearSelection() {
        this.selectedPos = null;
        this.legalMoves = [];
        this.board.clearSelection();
        this.board.setLegalMoves([]);
    }

    /** 执行走子 */
    async _makeMove(fromRow, fromCol, toRow, toCol) {
        try {
            this.isProcessing = true;
            this.setButtonsEnabled(false);

            const fromPos = `${String.fromCharCode(97 + fromCol)}${fromRow}`;
            const toPos = `${String.fromCharCode(97 + toCol)}${toRow}`;

            const result = await API.makeMove(this.gameId, fromPos, toPos);

            // 清除选中状态
            this._clearSelection();

            // 更新棋盘
            this.board.setLastMove(fromRow, fromCol, toRow, toCol);
            this.board.setInCheck(result.in_check || false);

            // 刷新棋盘状态
            await this._refreshBoard();

            // 添加到走法历史
            this.moveHistory.push({
                fromRow, fromCol, toRow, toCol,
                captured: result.captured,
            });
            this._updateHistoryDisplay();

            // 更新游戏状态
            this.gameOver = result.game_over;
            if (this.gameOver) {
                this._updateUI({ game_over: true, game_result: result.game_result });
                this._showToast(result.game_result, 'success');
                this.isProcessing = false;
                this.setButtonsEnabled(true);
                return;
            }

            // 更新 UI
            this._updateUI(result);

            // 触发 AI 走子
            if (!this.gameOver && this.currentPlayer !== this.playerColor) {
                await this._triggerAI();
            }

            this.isProcessing = false;
            this.setButtonsEnabled(true);
        } catch (error) {
            this.isProcessing = false;
            this.setButtonsEnabled(true);
            this._showToast(error.message, 'error');
        }
    }

    /** 触发 AI 走子 */
    async _triggerAI() {
        try {
            const result = await API.aiMove(this.gameId);

            // 更新棋盘
            this.board.setLastMove(
                result.from_row, result.from_col,
                result.to_row, result.to_col
            );
            this.board.setInCheck(result.in_check || false);

            // 刷新棋盘状态
            await this._refreshBoard();

            // 添加到走法历史
            this.moveHistory.push({
                fromRow: result.from_row,
                fromCol: result.from_col,
                toRow: result.to_row,
                toCol: result.to_col,
                captured: result.captured,
                isAI: true,
            });
            this._updateHistoryDisplay();

            // 更新游戏状态
            this.gameOver = result.game_over;
            this._updateUI(result);

            if (this.gameOver && result.game_result) {
                this._showToast(result.game_result, 'success');
            }

            // 显示 AI 统计
            if (result.ai_stats) {
                const stats = result.ai_stats;
                console.log(`AI 搜索: ${stats.nodes} 节点, ${stats.time}s, ${stats.nps} nps`);
            }
        } catch (error) {
            this._showToast('AI 走子失败: ' + error.message, 'error');
            throw error;
        } finally {
            this.isProcessing = false;
            this.setButtonsEnabled(true);
        }
    }

    /** 悔棋 */
    async undoMove() {
        if (this.isProcessing || this.gameOver && this.moveHistory.length === 0) return;
        if (this.moveHistory.length === 0) {
            this._showToast('没有可以悔棋的步骤', 'error');
            return;
        }

        try {
            this.isProcessing = true;
            this.setButtonsEnabled(false);

            const result = await API.undoMove(this.gameId);

            // 更新状态
            this.currentPlayer = result.current_player;
            this._clearSelection();
            this.board.clearRecommendationMoves();

            // 移除走法历史
            const undone = result.undone_count;
            for (let i = 0; i < undone; i++) {
                this.moveHistory.pop();
            }
            this._updateHistoryDisplay();

            // 刷新棋盘
            await this._refreshBoard();
            this.board.setLastMove(null, null, null, null);

            this._updateUI({ current_player: result.current_player });
            this._showToast(`已悔棋 ${undone} 步`, 'success');
        } catch (error) {
            this._showToast(error.message, 'error');
        } finally {
            this.isProcessing = false;
            this.setButtonsEnabled(true);
        }
    }

    /** 获取 AI 推荐 */
    async getRecommendation() {
        if (this.isProcessing || this.gameOver) return;

        try {
            const result = await API.getRecommendation(this.gameId);
            const recs = result.recommendations || [];

            // 在棋盘上高亮推荐走法
            this.board.setRecommendationMoves(recs);

            // 更新推荐面板
            this._updateRecommendationPanel(recs);

            if (recs.length === 0) {
                this._showToast('没有可推荐的走法', 'error');
            }
        } catch (error) {
            this._showToast(error.message, 'error');
        }
    }

    /** 刷新棋盘状态 */
    async _refreshBoard() {
        try {
            const state = await API.getState(this.gameId);
            this.currentPlayer = state.current_player;
            this.board.setPieces(state.pieces || []);
            this.board.setCurrentPlayer(this.currentPlayer);
            this.board.setInCheck(state.in_check || false);
            this.gameOver = state.game_over;
        } catch (error) {
            console.error('刷新棋盘状态失败:', error);
        }
    }

    /** 更新 UI 显示 */
    _updateUI(data) {
        // 当前玩家
        const playerEl = document.getElementById('current-player');
        if (playerEl) {
            const colorName = data.current_player === 0 ? '红方' : '黑方';
            playerEl.textContent = colorName;
            playerEl.style.color = data.current_player === 0 ? '#c0392b' : '#2c3e50';
        }

        // 走子数
        const moveCountEl = document.getElementById('move-count');
        if (moveCountEl) {
            moveCountEl.textContent = this.moveHistory.length;
        }

        // 游戏状态
        const statusEl = document.getElementById('game-status');
        if (statusEl) {
            if (data.game_over) {
                statusEl.textContent = '已结束';
                statusEl.className = 'info-value status-over';
            } else {
                statusEl.textContent = '对局中';
                statusEl.className = 'info-value status-normal';
            }
        }

        // 将军警告
        const checkEl = document.getElementById('check-warning');
        if (checkEl) {
            if (data.in_check) {
                checkEl.classList.remove('hidden');
            } else {
                checkEl.classList.add('hidden');
            }
        }
    }

    /** 更新走法历史面板 */
    _updateHistoryDisplay() {
        const listEl = document.getElementById('history-list');
        if (!listEl) return;

        if (this.moveHistory.length === 0) {
            listEl.innerHTML = '<div class="history-placeholder">等待开局...</div>';
            return;
        }

        let html = '';
        for (let i = 0; i < this.moveHistory.length; i++) {
            const move = this.moveHistory[i];
            const fromPos = `${String.fromCharCode(97 + move.fromCol)}${move.fromRow}`;
            const toPos = `${String.fromCharCode(97 + move.toCol)}${move.toRow}`;
            const label = move.isAI ? '🤖 AI' : '👤 你';

            html += `
                <div class="history-item">
                    <span class="move-num">#${i + 1}</span>
                    <span class="move-desc">${fromPos} → ${toPos}</span>
                    <span>${label}</span>
                </div>
            `;
        }
        listEl.innerHTML = html;
        listEl.scrollTop = listEl.scrollHeight;
    }

    /** 更新 AI 推荐面板 */
    _updateRecommendationPanel(recs) {
        const listEl = document.getElementById('recommend-list');
        if (!listEl) return;

        if (recs.length === 0) {
            listEl.innerHTML = '<div class="recommend-placeholder">暂无推荐</div>';
            return;
        }

        let html = '';
        for (let i = 0; i < recs.length; i++) {
            const rec = recs[i];
            const fromPos = rec.from;
            const toPos = rec.to;
            const score = rec.score;
            const scoreClass = score >= 0 ? 'score-good' : 'score-bad';
            const arrow = score >= 0 ? '▲' : '▼';

            html += `
                <div class="recommend-item" data-from="${fromPos}" data-to="${toPos}">
                    <span class="move-text">${fromPos} → ${toPos}</span>
                    <span class="score-badge ${scoreClass}">${arrow} ${Math.abs(score)}</span>
                </div>
            `;
        }
        listEl.innerHTML = html;

        // 绑定点击事件 - 点击推荐走法高亮到棋盘
        listEl.querySelectorAll('.recommend-item').forEach(item => {
            item.addEventListener('click', () => {
                const from = item.dataset.from;
                const to = item.dataset.to;
                // 单独高亮这个走法
                const fromCol = from.charCodeAt(0) - 97;
                const fromRow = parseInt(from[1]);
                const toCol = to.charCodeAt(0) - 97;
                const toRow = parseInt(to[1]);

                this.board.setRecommendationMoves([{
                    from_row: fromRow, from_col: fromCol,
                    to_row: toRow, to_col: toCol,
                }]);
            });
        });
    }

    /** 设置按钮启用状态 */
    setButtonsEnabled(enabled) {
        const buttons = ['btn-new-game', 'btn-undo', 'btn-ai-move', 'btn-recommend'];
        buttons.forEach(id => {
            const btn = document.getElementById(id);
            if (btn) btn.disabled = !enabled;
        });
    }

    /** 显示 Toast 提示 */
    _showToast(message, type = '') {
        const toast = document.getElementById('toast');
        if (!toast) return;

        toast.textContent = message;
        toast.className = 'toast ' + type + ' show';
        clearTimeout(toast._timeout);
        toast._timeout = setTimeout(() => {
            toast.classList.remove('show');
        }, 2500);
    }
}
