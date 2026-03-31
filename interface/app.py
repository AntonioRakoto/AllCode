"""
Backend Flask pour le jeu de Morpion avec IA (ML + Hybride)
"""
from flask import Flask, request, jsonify
from flask_cors import CORS
import joblib
import numpy as np
import os

app = Flask(__name__)
CORS(app)

BASE = os.path.dirname(os.path.abspath(__file__))
RESSOURCES = os.path.join(BASE, '..', 'ressources')

model_xwins = joblib.load(os.path.join(RESSOURCES, 'model_xwins.pkl'))
model_draw = joblib.load(os.path.join(RESSOURCES, 'model_draw.pkl'))
scaler = joblib.load(os.path.join(RESSOURCES, 'scaler.pkl'))

LIGNES = [(0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6)]

def gagnant(board, joueur):
    return any(board[a]==joueur and board[b]==joueur and board[c]==joueur for a,b,c in LIGNES)

def termine(board):
    return gagnant(board, 1) or gagnant(board, -1) or 0 not in board

def encoder(board):
    f = []
    for v in board:
        f.append(1 if v == 1 else 0)
        f.append(1 if v == -1 else 0)
    return f

def evaluer_ml(board):
    """Retourne (proba_xwins, proba_draw) pour un état donné"""
    f = np.array(encoder(board)).reshape(1, -1)
    f_scaled = scaler.transform(f)
    p_xw = model_xwins.predict_proba(f_scaled)[0][1]
    p_dr = model_draw.predict_proba(f_scaled)[0][1]
    return p_xw, p_dr

def minimax_hybride(board, profondeur, is_max, alpha, beta):
    if gagnant(board, 1):
        return 1.0
    if gagnant(board, -1):
        return -1.0
    if 0 not in board:
        return 0.0
    if profondeur == 0:
        p_xw, p_dr = evaluer_ml(board)
        return p_xw - (1 - p_xw - p_dr)

    if is_max:
        best = -2.0
        for i in range(9):
            if board[i] == 0:
                board[i] = 1
                s = minimax_hybride(board, profondeur-1, False, alpha, beta)
                board[i] = 0
                best = max(best, s)
                alpha = max(alpha, s)
                if beta <= alpha:
                    break
        return best
    else:
        best = 2.0
        for i in range(9):
            if board[i] == 0:
                board[i] = -1
                s = minimax_hybride(board, profondeur-1, True, alpha, beta)
                board[i] = 0
                best = min(best, s)
                beta = min(beta, s)
                if beta <= alpha:
                    break
        return best

def trouver_coup_ml(board):
    """Mode ML pur : évalue chaque coup possible pour O (joueur -1)"""
    meilleur_coup = -1
    meilleur_score = 2.0  # O veut minimiser

    for i in range(9):
        if board[i] == 0:
            board[i] = -1
            if gagnant(board, -1):
                board[i] = 0
                return i
            p_xw, p_dr = evaluer_ml(board)
            score = p_xw - (1 - p_xw - p_dr)  # Plus c'est bas, mieux c'est pour O
            if score < meilleur_score:
                meilleur_score = score
                meilleur_coup = i
            board[i] = 0
    return meilleur_coup

def trouver_coup_hybride(board):
    """Mode hybride : Minimax profondeur 3 + ML aux feuilles"""
    meilleur_coup = -1
    meilleur_score = 2.0

    for i in range(9):
        if board[i] == 0:
            board[i] = -1
            if gagnant(board, -1):
                board[i] = 0
                return i
            s = minimax_hybride(board, 3, True, -2.0, 2.0)
            if s < meilleur_score:
                meilleur_score = s
                meilleur_coup = i
            board[i] = 0
    return meilleur_coup

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "ok"})

@app.route('/predict', methods=['POST'])
def predict():
    data = request.json
    board = list(data.get('board', [0]*9))
    mode = data.get('mode', 'ml')

    if termine(board):
        return jsonify({"error": "Partie terminée"}), 400

    if mode == 'hybrid':
        coup = trouver_coup_hybride(board)
    else:
        coup = trouver_coup_ml(board)

    return jsonify({"best_move": coup})

if __name__ == '__main__':
    print("Serveur Flask Morpion démarré sur http://localhost:8000")
    app.run(host='0.0.0.0', port=8000, debug=True)
