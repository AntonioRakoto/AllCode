"""
Générateur de dataset pour Morpion (Tic-Tac-Toe)
Utilise Minimax avec élagage Alpha-Bêta pour labelliser chaque état.
"""
import pandas as pd
from itertools import product

LIGNES_GAGNANTES = [
    (0,1,2),(3,4,5),(6,7,8),  # lignes
    (0,3,6),(1,4,7),(2,5,8),  # colonnes
    (0,4,8),(2,4,6)            # diagonales
]

def verifier_gagnant(board, joueur):
    return any(board[a]==joueur and board[b]==joueur and board[c]==joueur for a,b,c in LIGNES_GAGNANTES)

def partie_terminee(board):
    return verifier_gagnant(board, 1) or verifier_gagnant(board, -1) or 0 not in board

def minimax(board, is_maximizing, alpha, beta):
    if verifier_gagnant(board, 1):
        return 1
    if verifier_gagnant(board, -1):
        return -1
    if 0 not in board:
        return 0

    if is_maximizing:
        best = -2
        for i in range(9):
            if board[i] == 0:
                board[i] = 1
                score = minimax(board, False, alpha, beta)
                board[i] = 0
                best = max(best, score)
                alpha = max(alpha, score)
                if beta <= alpha:
                    break
        return best
    else:
        best = 2
        for i in range(9):
            if board[i] == 0:
                board[i] = -1
                score = minimax(board, True, alpha, beta)
                board[i] = 0
                best = min(best, score)
                beta = min(beta, score)
                if beta <= alpha:
                    break
        return best

def encoder_features(board):
    features = []
    for v in board:
        features.append(1 if v == 1 else 0)   # ci_x
        features.append(1 if v == -1 else 0)   # ci_o
    return features

def generer_etats():
    visited = set()
    rows = []

    def explorer(board):
        tb = tuple(board)
        if tb in visited:
            return
        visited.add(tb)

        nb_x = board.count(1)
        nb_o = board.count(-1)

        # Tour de X = nb_x == nb_o
        if nb_x == nb_o and not partie_terminee(board):
            # État valide au tour de X, on le labellise
            resultat = minimax(board, True, -2, 2)
            features = encoder_features(board)
            x_wins = 1 if resultat == 1 else 0
            is_draw = 1 if resultat == 0 else 0
            rows.append(features + [x_wins, is_draw])

        # Explorer les coups suivants (si pas terminé)
        if not partie_terminee(board):
            joueur = 1 if nb_x == nb_o else -1
            for i in range(9):
                if board[i] == 0:
                    board[i] = joueur
                    explorer(board)
                    board[i] = 0

    explorer([0]*9)
    return rows

if __name__ == "__main__":
    print("Génération du dataset en cours...")
    rows = generer_etats()

    colonnes = []
    for i in range(9):
        colonnes.extend([f"c{i}_x", f"c{i}_o"])
    colonnes += ["x_wins", "is_draw"]

    df = pd.DataFrame(rows, columns=colonnes)
    df.to_csv("ressources/dataset.csv", index=False)
    print(f"Dataset généré : {len(df)} états sauvegardés dans ressources/dataset.csv")
    print(f"Distribution x_wins: {df['x_wins'].value_counts().to_dict()}")
    print(f"Distribution is_draw: {df['is_draw'].value_counts().to_dict()}")
