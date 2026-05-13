import random


def make_move(board, move):
    r1, c1, r2, c2 = move
    new = [row[:] for row in board]
    piece = new[r1][c1]
    new[r2][c2] = piece
    new[r1][c1] = ""
    if piece == "wp" and r2 == 0: new[r2][c2] = "wq"
    if piece == "bp" and r2 == 7: new[r2][c2] = "bq"
    if piece[1] == "k" and abs(c2 - c1) == 2:
        if c2 == 6:
            new[r2][5], new[r2][7] = new[r2][7], ""
        elif c2 == 2:
            new[r2][3], new[r2][0] = new[r2][0], ""
    if piece[1] == "p" and abs(c2 - c1) == 1 and board[r2][c2] == "":
        new[r1][c2] = ""
    return new


def get_moves(board, color, move_log=[], check_castling=True):
    moves = []
    for r in range(8):
        for c in range(8):
            if board[r][c] != "" and board[r][c][0] == color:
                p = board[r][c][1]
                if p == "p":
                    d = -1 if color == "w" else 1
                    if 0 <= r + d < 8 and board[r + d][c] == "":
                        moves.append((r, c, r + d, c))
                        if ((color == "w" and r == 6) or (color == "b" and r == 1)) and board[r + d][c] == "" and \
                                board[r + 2 * d][c] == "":
                            moves.append((r, c, r + 2 * d, c))
                    for dc in [-1, 1]:
                        if 0 <= c + dc < 8 and 0 <= r + d < 8:
                            if board[r + d][c + dc] != "" and board[r + d][c + dc][0] != color:
                                moves.append((r, c, r + d, c + dc))
                            if len(move_log) > 0:
                                last_m, last_p = move_log[-1]
                                if last_p[1] == "p" and abs(last_m[2] - last_m[0]) == 2 and last_m[2] == r and last_m[
                                    3] == c + dc:
                                    moves.append((r, c, r + d, c + dc))
                elif p == "n":
                    for dr, dc in [(2, 1), (2, -1), (-2, 1), (-2, -1), (1, 2), (1, -2), (-1, 2), (-1, -2)]:
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < 8 and 0 <= nc < 8:
                            if board[nr][nc] == "" or board[nr][nc][0] != color:
                                moves.append((r, c, nr, nc))
                elif p in ["r", "b", "q"]:
                    dirs = []
                    if p in ["r", "q"]: dirs += [(1, 0), (-1, 0), (0, 1), (0, -1)]
                    if p in ["b", "q"]: dirs += [(1, 1), (1, -1), (-1, 1), (-1, -1)]
                    for dr, dc in dirs:
                        for i in range(1, 8):
                            nr, nc = r + dr * i, c + dc * i
                            if 0 <= nr < 8 and 0 <= nc < 8:
                                if board[nr][nc] == "":
                                    moves.append((r, c, nr, nc))
                                elif board[nr][nc][0] != color:
                                    moves.append((r, c, nr, nc))
                                    break
                                else:
                                    break
                            else:
                                break
                elif p == "k":
                    for dr in [-1, 0, 1]:
                        for dc in [-1, 0, 1]:
                            if dr == 0 and dc == 0: continue
                            nr, nc = r + dr, c + dc
                            if 0 <= nr < 8 and 0 <= nc < 8:
                                if board[nr][nc] == "" or board[nr][nc][0] != color:
                                    moves.append((r, c, nr, nc))
                    if check_castling and not is_in_check(board, color, move_log):
                        if can_castle(board, color, move_log, "king"): moves.append((r, c, r, 6))
                        if can_castle(board, color, move_log, "queen"): moves.append((r, c, r, 2))
    return moves


def can_castle(board, color, move_log, side):
    r = 7 if color == "w" else 0
    if any(p == color + "k" for _, p in move_log): return False
    opp = "b" if color == "w" else "w"
    if side == "king":
        if any(p == color + "r" and m[1] == 7 for m, p in move_log): return False
        if board[r][5] == "" and board[r][6] == "" and board[r][7] == color + "r":
            return not is_attacked(board, r, 5, opp, move_log) and not is_attacked(board, r, 6, opp, move_log)
    else:
        if any(p == color + "r" and m[1] == 0 for m, p in move_log): return False
        if board[r][1] == "" and board[r][2] == "" and board[r][3] == "" and board[r][0] == color + "r":
            return not is_attacked(board, r, 2, opp, move_log) and not is_attacked(board, r, 3, opp, move_log)
    return False


def is_attacked(board, r, c, opp_color, move_log):
    opp_moves = get_moves(board, opp_color, move_log, False)
    return any(m[2] == r and m[3] == c for m in opp_moves)


def is_in_check(board, color, move_log=[]):
    k = color + "k"
    for r in range(8):
        for c in range(8):
            if board[r][c] == k: return is_attacked(board, r, c, "b" if color == "w" else "w", move_log)
    return False


def get_valid_moves(board, color, move_log=[]):
    moves = get_moves(board, color, move_log)
    return [m for m in moves if not is_in_check(make_move(board, m), color, move_log)]


def is_checkmate(board, color, move_log=[]):
    return is_in_check(board, color, move_log) and len(get_valid_moves(board, color, move_log)) == 0


def is_stalemate(board, color, move_log=[]):
    return not is_in_check(board, color, move_log) and len(get_valid_moves(board, color, move_log)) == 0


# =====================================================================
# BỘ NÃO ĐỊNH VỊ (PIECE-SQUARE TABLES)
# Định hướng chiến thuật cho AI: Nên đi đâu và không nên đi đâu
# =====================================================================

PST_PAWN = [
    [0, 0, 0, 0, 0, 0, 0, 0],
    [50, 50, 50, 50, 50, 50, 50, 50],
    [10, 10, 20, 30, 30, 20, 10, 10],
    [5, 5, 10, 25, 25, 10, 5, 5],
    [0, 0, 0, 20, 20, 0, 0, 0],
    [5, -5, -10, 0, 0, -10, -5, 5],
    [5, 10, 10, -20, -20, 10, 10, 5],
    [0, 0, 0, 0, 0, 0, 0, 0]
]

PST_KNIGHT = [
    [-50, -40, -30, -30, -30, -30, -40, -50],
    [-40, -20, 0, 0, 0, 0, -20, -40],
    [-30, 0, 10, 15, 15, 10, 0, -30],
    [-30, 5, 15, 20, 20, 15, 5, -30],
    [-30, 0, 15, 20, 20, 15, 0, -30],
    [-30, 5, 10, 15, 15, 10, 5, -30],
    [-40, -20, 0, 5, 5, 0, -20, -40],
    [-50, -40, -30, -30, -30, -30, -40, -50]
]

PST_BISHOP = [
    [-20, -10, -10, -10, -10, -10, -10, -20],
    [-10, 0, 0, 0, 0, 0, 0, -10],
    [-10, 0, 5, 10, 10, 5, 0, -10],
    [-10, 5, 5, 10, 10, 5, 5, -10],
    [-10, 0, 10, 10, 10, 10, 0, -10],
    [-10, 10, 10, 10, 10, 10, 10, -10],
    [-10, 5, 0, 0, 0, 0, 5, -10],
    [-20, -10, -10, -10, -10, -10, -10, -20]
]

PST_ROOK = [
    [0, 0, 0, 0, 0, 0, 0, 0],
    [5, 10, 10, 10, 10, 10, 10, 5],
    [-5, 0, 0, 0, 0, 0, 0, -5],
    [-5, 0, 0, 0, 0, 0, 0, -5],
    [-5, 0, 0, 0, 0, 0, 0, -5],
    [-5, 0, 0, 0, 0, 0, 0, -5],
    [-5, 0, 0, 0, 0, 0, 0, -5],
    [0, 0, 0, 5, 5, 0, 0, 0]
]

PST_QUEEN = [
    [-20, -10, -10, -5, -5, -10, -10, -20],
    [-10, 0, 0, 0, 0, 0, 0, -10],
    [-10, 0, 5, 5, 5, 5, 0, -10],
    [-5, 0, 5, 5, 5, 5, 0, -5],
    [0, 0, 5, 5, 5, 5, 0, -5],
    [-10, 5, 5, 5, 5, 5, 0, -10],
    [-10, 0, 5, 0, 0, 0, 0, -10],
    [-20, -10, -10, -5, -5, -10, -10, -20]
]

PST_KING = [
    [-30, -40, -40, -50, -50, -40, -40, -30],
    [-30, -40, -40, -50, -50, -40, -40, -30],
    [-30, -40, -40, -50, -50, -40, -40, -30],
    [-30, -40, -40, -50, -50, -40, -40, -30],
    [-20, -30, -30, -40, -40, -30, -30, -20],
    [-10, -20, -20, -20, -20, -20, -20, -10],
    [20, 20, 0, 0, 0, 0, 20, 20],
    [20, 30, 10, 0, 0, 10, 30, 20]  # Thưởng rất lớn nếu Vua nhập thành ở góc dưới
]

PST = {
    'p': PST_PAWN,
    'n': PST_KNIGHT,
    'b': PST_BISHOP,
    'r': PST_ROOK,
    'q': PST_QUEEN,
    'k': PST_KING
}


# Hàm đánh giá bàn cờ (Tích hợp AI Heatmap cho MỌI quân cờ)
def evaluate_board(board):
    piece_values = {
        'p': 100, 'n': 320, 'b': 330, 'r': 500, 'q': 900, 'k': 20000
    }
    value = 0

    for r in range(8):
        for c in range(8):
            piece = board[r][c]
            if piece:
                color = piece[0]
                piece_type = piece[1]

                # 1. Điểm cơ bản (Giá trị sinh tồn)
                base_val = piece_values.get(piece_type, 0)

                # 2. Điểm vị trí (Lấy từ bảng PST tương ứng với loại quân)
                row_idx = r if color == 'w' else 7 - r
                pos_val = PST[piece_type][row_idx][c]

                score = base_val + pos_val

                # Trắng muốn tối đa điểm (Max), Đen muốn kéo điểm xuống âm (Min)
                if color == 'w':
                    value += score
                else:
                    value -= score

    return value


# =====================================================================
# THUẬT TOÁN AI ĐÃ TỐI ƯU
# =====================================================================

# 1. Thuật toán Dễ (Random AI) - Ưu tiên ăn quân nếu có thể
def random_ai(board, color, move_log=[]):
    valid_moves = get_valid_moves(board, color, move_log)
    if not valid_moves:
        return None

    # Lọc ra các nước đi có thể ăn quân địch
    captures = [m for m in valid_moves if board[m[2]][m[3]] != ""]

    # Nếu có nước ăn quân, chọn ngẫu nhiên 1 nước ăn quân. Nếu không, đi bừa.
    if captures:
        return random.choice(captures)
    return random.choice(valid_moves)


# Thuật toán cốt lõi: Minimax với cắt tỉa Alpha-Beta
def minimax(board, color, move_log, depth, alpha, beta, maximizing):
    if depth == 0 or is_checkmate(board, color, move_log) or is_stalemate(board, color, move_log):
        return evaluate_board(board), None

    valid_moves = get_valid_moves(board, color, move_log)
    if not valid_moves:
        return evaluate_board(board), None

    best_move = None
    if maximizing:
        max_eval = float('-inf')
        for move in valid_moves:
            new_board = make_move(board, move)
            new_log = move_log + [(move, board[move[0]][move[1]])]
            # Phe tiếp theo sẽ là Minimizing (False)
            eval_score, _ = minimax(new_board, 'b' if color == 'w' else 'w', new_log, depth - 1, alpha, beta, False)
            if eval_score > max_eval:
                max_eval = eval_score
                best_move = move
            alpha = max(alpha, eval_score)
            if beta <= alpha:
                break
        return max_eval, best_move
    else:
        min_eval = float('inf')
        for move in valid_moves:
            new_board = make_move(board, move)
            new_log = move_log + [(move, board[move[0]][move[1]])]
            # Phe tiếp theo sẽ là Maximizing (True)
            eval_score, _ = minimax(new_board, 'b' if color == 'w' else 'w', new_log, depth - 1, alpha, beta, True)
            if eval_score < min_eval:
                min_eval = eval_score
                best_move = move
            beta = min(beta, eval_score)
            if beta <= alpha:
                break
        return min_eval, best_move


# 2. Thuật toán Khó (Minimax AI)
def minimax_ai(board, color, move_log=[], depth=2):
    # SỬA LỖI: Nhận diện đúng phe phái. Trắng = True (Max), Đen = False (Min)
    is_maximizing = True if color == 'w' else False

    _score, move = minimax(board, color, move_log, depth, float('-inf'), float('inf'), is_maximizing)
    return move


# 3. Thuật toán Trung bình (Hybrid AI)
def ai_hybrid(board, color, move_log=[], depth=2, top_n=3):
    valid_moves = get_valid_moves(board, color, move_log)
    if not valid_moves:
        return None

    scored_moves = []
    # SỬA LỖI: Nhận diện đúng phe phái
    is_maximizing = True if color == 'w' else False

    for move in valid_moves:
        new_board = make_move(board, move)
        new_log = move_log + [(move, board[move[0]][move[1]])]

        # Gọi minimax để chấm điểm nước đi. Lưu ý: Phải truyền `not is_maximizing`
        # vì khi thử đi 1 nước, lượt tiếp theo sẽ là của ĐỐI THỦ.
        score, _ = minimax(new_board, 'b' if color == 'w' else 'w', new_log, depth - 1, float('-inf'), float('inf'),
                           not is_maximizing)
        scored_moves.append((score, move))

    # SỬA LỖI: Sắp xếp kết quả cho chuẩn xác
    # - Nếu AI cầm Trắng (is_maximizing = True): Sắp xếp giảm dần (Lấy điểm cao nhất).
    # - Nếu AI cầm Đen (is_maximizing = False): Sắp xếp tăng dần (Lấy điểm âm/thấp nhất).
    scored_moves.sort(key=lambda x: x[0], reverse=is_maximizing)

    # Cắt lấy top N nước tốt nhất
    top_moves = [m for _, m in scored_moves[:top_n]]

    # Chọn bừa 1 trong top N
    return random.choice(top_moves)