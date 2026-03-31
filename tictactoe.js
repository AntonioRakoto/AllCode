class TicTacToe {
    constructor() {
        this.board = Array(9).fill(null);
        this.currentPlayer = 'X';
        this.gameActive = true;
        this.scores = { X: 0, O: 0 };
        this.mode = 'pvp'; // pvp, pve, eve
        this.waitingForAI = false;
        
        this.cells = document.querySelectorAll('.cell');
        this.playerTurnElement = document.getElementById('playerTurn');
        this.resetBtn = document.getElementById('resetBtn');
        this.scoreXElement = document.getElementById('scoreX');
        this.scoreOElement = document.getElementById('scoreO');
        this.winModal = document.getElementById('winModal');
        this.modalMessage = document.getElementById('modalMessage');
        this.modalBtn = document.getElementById('modalBtn');
        this.modeSelect = document.getElementById('modeSelect');
        
        this.init();
    }
    
    init() {
        this.setupEventListeners();
        this.updateUI();
    }
    
    setupEventListeners() {
        this.cells.forEach(cell => {
            cell.addEventListener('click', () => this.handleCellClick(cell));
        });
        
        this.resetBtn.addEventListener('click', () => this.resetGame());
        this.modalBtn.addEventListener('click', () => this.resetGame());
        this.modeSelect.addEventListener('change', (e) => {
            this.mode = e.target.value;
            this.resetGame();
        });
    }
    
    async handleCellClick(cell) {
        const index = parseInt(cell.getAttribute('data-index'));
        
        // Vérifications pour les clics valides
        if (!this.gameActive || this.board[index] !== null || this.waitingForAI) {
            return;
        }
        
        // Mode PVP : les deux joueurs sont humains
        if (this.mode === 'pvp') {
            this.makeMove(index);
        }
        // Mode PVE : le joueur humain joue X, l'IA joue O
        else if (this.mode === 'pve') {
            // Seul le joueur X (humain) peut cliquer
            if (this.currentPlayer === 'X') {
                this.makeMove(index);
                // Après le mouvement du joueur, c'est au tour de l'IA
                if (this.gameActive && this.currentPlayer === 'O') {
                    await this.callAIMove();
                }
            }
        }
        // Mode EVE : les clics sont désactivés, tout est géré par l'IA
        else if (this.mode === 'eve') {
            // Ne rien faire, les mouvements sont automatiques
            return;
        }
    }
    
    makeMove(index) {
        this.board[index] = this.currentPlayer;
        this.updateCellUI(index);
        
        if (this.checkWin()) {
            this.handleWin();
        } else if (this.checkDraw()) {
            this.handleDraw();
        } else {
            this.switchPlayer();
            this.updateUI();
        }
    }
    
    async callAIMove() {
        if (!this.gameActive || this.currentPlayer !== 'O') return;
        
        this.waitingForAI = true;
        this.updateUI();
        
        try {
            // Appel à l'API Python pour que l'IA joue
            const response = await fetch('/api/ai-move', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    board: this.board,
                    current_player: this.currentPlayer
                })
            });
            
            const data = await response.json();
            
            if (data.success && data.move !== undefined) {
                // L'IA a choisi un coup
                this.makeMove(data.move);
            } else {
                console.error('Erreur API:', data.error);
            }
        } catch (error) {
            console.error('Erreur de connexion au backend:', error);
        } finally {
            this.waitingForAI = false;
            
            // En mode EVE, si le jeu continue, continuer à faire jouer les IA
            if (this.gameActive && this.mode === 'eve') {
                setTimeout(() => this.callNextAIMove(), 500);
            }
        }
    }
    
    async callNextAIMove() {
        if (!this.gameActive || this.waitingForAI) return;
        
        this.waitingForAI = true;
        
        try {
            const response = await fetch('/api/ai-move', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    board: this.board,
                    current_player: this.currentPlayer
                })
            });
            
            const data = await response.json();
            
            if (data.success && data.move !== undefined) {
                this.makeMove(data.move);
            }
        } catch (error) {
            console.error('Erreur de connexion au backend:', error);
        } finally {
            this.waitingForAI = false;
            
            // Si le jeu continue en mode EVE, continuer
            if (this.gameActive && this.mode === 'eve') {
                setTimeout(() => this.callNextAIMove(), 500);
            }
        }
    }
    
    updateCellUI(index) {
        const cell = this.cells[index];
        cell.textContent = this.currentPlayer;
        cell.classList.add(this.currentPlayer.toLowerCase());
        cell.classList.add('disabled');
    }
    
    checkWin() {
        const winPatterns = [
            [0, 1, 2], [3, 4, 5], [6, 7, 8],
            [0, 3, 6], [1, 4, 7], [2, 5, 8],
            [0, 4, 8], [2, 4, 6]
        ];
        
        return winPatterns.some(pattern => {
            const [a, b, c] = pattern;
            return this.board[a] && 
                   this.board[a] === this.board[b] && 
                   this.board[a] === this.board[c];
        });
    }
    
    checkDraw() {
        return this.board.every(cell => cell !== null);
    }
    
    handleWin() {
        this.gameActive = false;
        this.scores[this.currentPlayer]++;
        this.updateScores();
        
        const message = `Joueur ${this.currentPlayer} a gagné !`;
        this.showModal(message);
        this.playerTurnElement.textContent = `Joueur ${this.currentPlayer} a gagné !`;
    }
    
    handleDraw() {
        this.gameActive = false;
        this.showModal("Match nul !");
        this.playerTurnElement.textContent = "Match nul !";
    }
    
    switchPlayer() {
        this.currentPlayer = this.currentPlayer === 'X' ? 'O' : 'X';
    }
    
    updateUI() {
        if (this.gameActive) {
            let turnText = '';
            
            if (this.mode === 'pvp') {
                turnText = `Tour du Joueur ${this.currentPlayer}`;
            } else if (this.mode === 'pve') {
                if (this.currentPlayer === 'X') {
                    turnText = 'Tour du Joueur (X)';
                } else {
                    turnText = 'Tour de l\'IA (O)';
                }
            } else if (this.mode === 'eve') {
                turnText = `Tour de l'IA ${this.currentPlayer}`;
            }
            
            if (this.waitingForAI) {
                turnText += ' - IA réfléchit...';
            }
            
            this.playerTurnElement.textContent = turnText;
        }
    }
    
    updateScores() {
        this.scoreXElement.textContent = this.scores.X;
        this.scoreOElement.textContent = this.scores.O;
    }
    
    resetGame() {
        this.board = Array(9).fill(null);
        this.currentPlayer = 'X';
        this.gameActive = true;
        this.waitingForAI = false;
        
        this.cells.forEach(cell => {
            cell.textContent = '';
            cell.classList.remove('x', 'o', 'disabled');
        });
        
        this.updateUI();
        this.hideModal();
        
        // En mode EVE, démarrer automatiquement la partie
        if (this.mode === 'eve') {
            setTimeout(() => this.callNextAIMove(), 500);
        }
    }
    
    showModal(message) {
        this.modalMessage.textContent = message;
        this.winModal.style.display = 'flex';
    }
    
    hideModal() {
        this.winModal.style.display = 'none';
    }
}

// Initialiser le jeu quand la page est chargée
document.addEventListener('DOMContentLoaded', () => {
    new TicTacToe();
});