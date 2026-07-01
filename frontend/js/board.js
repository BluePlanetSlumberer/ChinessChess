/**
 * 棋盘渲染模块 - Canvas 绘制中国象棋棋盘
 */

const PIECE_CHARS = {
    0: { 0: '帅', 1: '将' },  // KING
    1: { 0: '仕', 1: '士' },  // ADVISOR
    2: { 0: '相', 1: '象' },  // ELEPHANT
    3: { 0: '馬', 1: '马' },  // HORSE
    4: { 0: '車', 1: '车' },  // ROOK
    5: { 0: '炮', 1: '炮' },  // CANNON
    6: { 0: '兵', 1: '卒' },  // PAWN
};

class BoardRenderer {
    constructor(canvasId) {
        this.canvas = document.getElementById(canvasId);
        this.ctx = this.canvas.getContext('2d');

        // 布局参数
        this.padding = 35;
        this.cellSize = 58;
        this.pieceRadius = 24;

        // 计算实际尺寸
        this.boardWidth = this.cellSize * 8;
        this.boardHeight = this.cellSize * 9;
        this.canvasWidth = this.boardWidth + this.padding * 2;
        this.canvasHeight = this.boardHeight + this.padding * 2;

        this.canvas.width = this.canvasWidth;
        this.canvas.height = this.canvasHeight;

        // 状态
        this.pieces = [];
        this.selectedPiece = null;
        this.legalMoves = [];
        this.lastMove = null;
        this.recommendationMoves = [];
        this.inCheck = false;
        this.currentPlayer = 0;  // 0=RED

        // 绑定事件
        this._bindEvents();
    }

    /** 棋盘坐标 -> 画布坐标 */
    _toCanvas(row, col) {
        return {
            x: this.padding + col * this.cellSize,
            y: this.padding + row * this.cellSize,
        };
    }

    /** 画布坐标 -> 棋盘坐标 */
    _toBoard(canvasX, canvasY) {
        const col = Math.round((canvasX - this.padding) / this.cellSize);
        const row = Math.round((canvasY - this.padding) / this.cellSize);
        if (col < 0 || col > 8 || row < 0 || row > 9) return null;
        return { row, col };
    }

    /** 获取指定位置的棋子 */
    _getPieceAt(row, col) {
        return this.pieces.find(p => p.row === row && p.col === col) || null;
    }

    /** 设置棋盘数据 */
    setPieces(pieces) {
        this.pieces = pieces;
        this.draw();
    }

    /** 设置选中棋子 */
    setSelected(row, col) {
        this.selectedPiece = { row, col };
        this.draw();
    }

    /** 清除选中 */
    clearSelection() {
        this.selectedPiece = null;
        this.draw();
    }

    /** 设置合法走法标记 */
    setLegalMoves(moves) {
        this.legalMoves = moves;
        this.draw();
    }

    /** 设置最后一步走法 */
    setLastMove(fromRow, fromCol, toRow, toCol) {
        this.lastMove = { fromRow, fromCol, toRow, toCol };
        this.draw();
    }

    /** 设置推荐走法 */
    setRecommendationMoves(moves) {
        this.recommendationMoves = moves;
        this.draw();
    }

    /** 清除推荐走法 */
    clearRecommendationMoves() {
        this.recommendationMoves = [];
        this.draw();
    }

    /** 设置将军状态 */
    setInCheck(inCheck) {
        this.inCheck = inCheck;
        this.draw();
    }

    /** 设置当前玩家 */
    setCurrentPlayer(player) {
        this.currentPlayer = player;
    }

    // ========================
    // 绘制
    // ========================

    draw() {
        const ctx = this.ctx;
        ctx.clearRect(0, 0, this.canvasWidth, this.canvasHeight);

        this._drawBackground();
        this._drawGrid();
        this._drawRiver();
        this._drawPalace();
        this._drawHighlights();
        this._drawPieces();
        this._drawCheckIndicator();
    }

    _drawBackground() {
        const ctx = this.ctx;
        // 木质底色
        ctx.fillStyle = '#f0d9a0';
        ctx.fillRect(0, 0, this.canvasWidth, this.canvasHeight);

        // 纹理效果
        ctx.fillStyle = 'rgba(139, 90, 43, 0.03)';
        for (let i = 0; i < this.canvasWidth; i += 4) {
            for (let j = 0; j < this.canvasHeight; j += 4) {
                if ((i + j) % 8 === 0) {
                    ctx.fillRect(i, j, 2, 2);
                }
            }
        }

        // 边框
        ctx.strokeStyle = '#5c3317';
        ctx.lineWidth = 3;
        const bx = this.padding - 12;
        const by = this.padding - 12;
        const bw = this.boardWidth + 24;
        const bh = this.boardHeight + 24;
        ctx.strokeRect(bx, by, bw, bh);

        // 外边框
        ctx.strokeStyle = '#3d1f0a';
        ctx.lineWidth = 2;
        ctx.strokeRect(bx - 4, by - 4, bw + 8, bh + 8);
    }

    _drawGrid() {
        const ctx = this.ctx;
        ctx.strokeStyle = '#4a3728';
        ctx.lineWidth = 1;

        const left = this.padding;
        const right = this.padding + this.boardWidth;
        const top = this.padding;
        const bottom = this.padding + this.boardHeight;

        // 横线（10条）
        for (let row = 0; row <= 9; row++) {
            const y = this.padding + row * this.cellSize;
            ctx.beginPath();
            ctx.moveTo(left, y);
            ctx.lineTo(right, y);
            ctx.stroke();
        }

        // 竖线 - 上下部分分别画（中间有楚河汉界）
        for (let col = 0; col <= 8; col++) {
            const x = this.padding + col * this.cellSize;
            // 上半部分
            if (col === 0 || col === 8) {
                // 边线穿过楚河汉界
                ctx.beginPath();
                ctx.moveTo(x, top);
                ctx.lineTo(x, bottom);
                ctx.stroke();
            } else {
                // 中间线在楚河汉界断开
                ctx.beginPath();
                ctx.moveTo(x, top);
                ctx.lineTo(x, top + 4 * this.cellSize);
                ctx.stroke();

                ctx.beginPath();
                ctx.moveTo(x, top + 5 * this.cellSize);
                ctx.lineTo(x, bottom);
                ctx.stroke();
            }
        }
    }

    _drawRiver() {
        const ctx = this.ctx;
        const left = this.padding;
        const right = this.padding + this.boardWidth;
        const riverTop = this.padding + 4 * this.cellSize;
        const riverBottom = this.padding + 5 * this.cellSize;
        const midY = (riverTop + riverBottom) / 2;

        ctx.font = 'bold 22px "KaiTi", "STKaiti", "楷体", serif';
        ctx.fillStyle = '#4a3728';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';

        // 楚河 (左侧)
        ctx.fillText('楚', left + this.boardWidth * 0.22, midY);
        ctx.fillText('河', left + this.boardWidth * 0.35, midY);

        // 汉界 (右侧)
        ctx.fillText('汉', left + this.boardWidth * 0.65, midY);
        ctx.fillText('界', left + this.boardWidth * 0.78, midY);
    }

    _drawPalace() {
        const ctx = this.ctx;
        ctx.strokeStyle = '#4a3728';
        ctx.lineWidth = 1;

        // 上方九宫（黑方）
        const topPalace = [
            [this.padding + 3 * this.cellSize, this.padding],
            [this.padding + 5 * this.cellSize, this.padding + 2 * this.cellSize],
        ];
        ctx.beginPath();
        ctx.moveTo(topPalace[0][0], topPalace[0][1]);
        ctx.lineTo(topPalace[1][0], topPalace[1][1]);
        ctx.stroke();
        ctx.beginPath();
        ctx.moveTo(topPalace[1][0], topPalace[0][1]);
        ctx.lineTo(topPalace[0][0], topPalace[1][1]);
        ctx.stroke();

        // 下方九宫（红方）
        const bottomPalace = [
            [this.padding + 3 * this.cellSize, this.padding + 7 * this.cellSize],
            [this.padding + 5 * this.cellSize, this.padding + 9 * this.cellSize],
        ];
        ctx.beginPath();
        ctx.moveTo(bottomPalace[0][0], bottomPalace[0][1]);
        ctx.lineTo(bottomPalace[1][0], bottomPalace[1][1]);
        ctx.stroke();
        ctx.beginPath();
        ctx.moveTo(bottomPalace[1][0], bottomPalace[0][1]);
        ctx.lineTo(bottomPalace[0][0], bottomPalace[1][1]);
        ctx.stroke();
    }

    _drawHighlights() {
        const ctx = this.ctx;

        // 最后一步走法 - 高亮起始和目标位置
        if (this.lastMove) {
            const from = this._toCanvas(this.lastMove.fromRow, this.lastMove.fromCol);
            const to = this._toCanvas(this.lastMove.toRow, this.lastMove.toCol);

            ctx.fillStyle = 'rgba(255, 215, 0, 0.3)';
            this._fillCell(from.x, from.y);
            this._fillCell(to.x, to.y);
        }

        // 选中棋子高亮
        if (this.selectedPiece) {
            const pos = this._toCanvas(this.selectedPiece.row, this.selectedPiece.col);
            ctx.strokeStyle = '#00b894';
            ctx.lineWidth = 3;
            ctx.beginPath();
            ctx.arc(pos.x, pos.y, this.pieceRadius + 3, 0, Math.PI * 2);
            ctx.stroke();
        }

        // 合法走法指示
        for (const move of this.legalMoves) {
            const to = this._toCanvas(move.to_row, move.to_col);
            const piece = this._getPieceAt(move.to_row, move.to_col);

            if (piece) {
                // 吃子目标 - 红色圆圈
                ctx.strokeStyle = 'rgba(231, 76, 60, 0.7)';
                ctx.lineWidth = 2.5;
                ctx.beginPath();
                ctx.arc(to.x, to.y, this.pieceRadius + 3, 0, Math.PI * 2);
                ctx.stroke();
            } else {
                // 空位 - 绿色圆点
                ctx.fillStyle = 'rgba(0, 184, 148, 0.5)';
                ctx.beginPath();
                ctx.arc(to.x, to.y, 8, 0, Math.PI * 2);
                ctx.fill();
            }
        }

        // AI 推荐走法高亮
        for (const move of this.recommendationMoves) {
            const from = this._toCanvas(move.from_row, move.from_col);
            const to = this._toCanvas(move.to_row, move.to_col);

            // 起始位置蓝色边框
            ctx.strokeStyle = 'rgba(52, 152, 219, 0.7)';
            ctx.lineWidth = 2;
            ctx.setLineDash([5, 3]);
            ctx.beginPath();
            ctx.arc(from.x, from.y, this.pieceRadius + 5, 0, Math.PI * 2);
            ctx.stroke();
            ctx.setLineDash([]);

            // 目标位置蓝色箭头指示
            ctx.fillStyle = 'rgba(52, 152, 219, 0.4)';
            ctx.beginPath();
            ctx.arc(to.x, to.y, 10, 0, Math.PI * 2);
            ctx.fill();
        }
    }

    _fillCell(x, y) {
        const ctx = this.ctx;
        const half = this.cellSize / 2;
        ctx.fillRect(x - half, y - half, this.cellSize, this.cellSize);
    }

    _drawPieces() {
        const ctx = this.ctx;

        for (const piece of this.pieces) {
            const pos = this._toCanvas(piece.row, piece.col);
            this._drawPiece(pos.x, pos.y, piece.color, piece.type);
        }
    }

    _drawPiece(x, y, color, type) {
        const ctx = this.ctx;
        const r = this.pieceRadius;

        // 阴影
        ctx.shadowColor = 'rgba(0, 0, 0, 0.3)';
        ctx.shadowBlur = 4;
        ctx.shadowOffsetX = 2;
        ctx.shadowOffsetY = 2;

        // 棋子底色
        const gradient = ctx.createRadialGradient(x - 3, y - 3, r * 0.1, x, y, r);
        gradient.addColorStop(0, '#fffef5');
        gradient.addColorStop(0.7, '#f5e6c8');
        gradient.addColorStop(1, '#d4b896');

        ctx.beginPath();
        ctx.arc(x, y, r, 0, Math.PI * 2);
        ctx.fillStyle = gradient;
        ctx.fill();

        // 外圈
        ctx.shadowColor = 'transparent';
        ctx.strokeStyle = color === 0 ? '#c0392b' : '#2c3e50';
        ctx.lineWidth = 2.5;
        ctx.stroke();

        // 内圈
        ctx.strokeStyle = color === 0 ? '#e74c3c' : '#34495e';
        ctx.lineWidth = 1;
        ctx.beginPath();
        ctx.arc(x, y, r - 4, 0, Math.PI * 2);
        ctx.stroke();

        // 文字
        const char = PIECE_CHARS[type][color];
        ctx.font = `bold ${r * 1.1}px "KaiTi", "STKaiti", "楷体", "SimSun", serif`;
        ctx.fillStyle = color === 0 ? '#c0392b' : '#2c3e50';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(char, x, y + 1);
    }

    _drawCheckIndicator() {
        if (!this.inCheck) return;

        const ctx = this.ctx;
        // 找到当前玩家帅/将位置
        const kingPiece = this.pieces.find(
            p => p.type === 0 && p.color === this.currentPlayer
        );
        if (!kingPiece) return;

        const pos = this._toCanvas(kingPiece.row, kingPiece.col);
        ctx.strokeStyle = '#e74c3c';
        ctx.lineWidth = 3;
        ctx.setLineDash([4, 4]);
        ctx.beginPath();
        ctx.arc(pos.x, pos.y, this.pieceRadius + 6, 0, Math.PI * 2);
        ctx.stroke();
        ctx.setLineDash([]);
    }

    // ========================
    // 事件处理
    // ========================

    _bindEvents() {
        this.canvas.addEventListener('click', (e) => {
            const rect = this.canvas.getBoundingClientRect();
            const scaleX = this.canvasWidth / rect.width;
            const scaleY = this.canvasHeight / rect.height;
            const x = (e.clientX - rect.left) * scaleX;
            const y = (e.clientY - rect.top) * scaleY;
            const pos = this._toBoard(x, y);
            if (pos && this.onCellClick) {
                this.onCellClick(pos.row, pos.col);
            }
        });
    }

    /** 设置点击回调 */
    setOnCellClick(callback) {
        this.onCellClick = callback;
    }
}
