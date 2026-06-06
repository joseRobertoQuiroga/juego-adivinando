let isPlaying = false;
let isLoading = false;
let participantId = null;
let visitorType = null;
let availableLevels = [];

let totalWords = 4;
let currentWordIndex = 1;
let wonWords = 0;
let currentWordLength = 0;

document.addEventListener('DOMContentLoaded', function() {
    const visitorTypeSelect = document.getElementById('visitor-type');
    const visitorName = document.getElementById('visitor-name');
    const subtypeGroup = document.getElementById('subtype-group');
    const subtypeLabel = document.getElementById('subtype-label');
    const subtypeInput = document.getElementById('visitor-subtype');
    const subtypeSelect = document.getElementById('visitor-subtype-select');
    const internoWrapper = document.getElementById('subtype-interno-wrapper');
    const btnRegister = document.getElementById('btn-register');

    const careerSelect = document.getElementById('career-select');
    const levelContainer = document.getElementById('level-buttons');
    let levelButtons = [];
    const btnStart = document.getElementById('btn-start');
    const btnGuess = document.getElementById('btn-guess');
    const guessInput = document.getElementById('guess-input');
    const btnPlayAgain = document.getElementById('btn-play-again');
    const btnRestart = document.getElementById('btn-restart');

    let selectedCareer = null;
    let selectedLevel = null;

    visitorTypeSelect.addEventListener('change', function() {
        const type = this.value;
        subtypeGroup.classList.add('hidden');
        internoWrapper.classList.add('hidden');
        subtypeInput.classList.add('hidden');
        subtypeInput.value = '';

        if (type === 'docente') {
            subtypeLabel.textContent = 'Tipo de docente';
            internoWrapper.classList.remove('hidden');
            subtypeGroup.classList.remove('hidden');
        } else if (type === 'colegial') {
            subtypeLabel.textContent = 'Nombre del colegio';
            subtypeInput.classList.remove('hidden');
            subtypeInput.placeholder = 'Ej: Colegio San Miguel';
            subtypeGroup.classList.remove('hidden');
        } else if (type === 'universitario') {
            subtypeLabel.textContent = 'Nombre de la carrera';
            subtypeInput.classList.remove('hidden');
            subtypeInput.placeholder = 'Ej: Ingeniería Civil';
            subtypeGroup.classList.remove('hidden');
        }

        btnRegister.disabled = !(type && visitorName.value.trim());
    });

    visitorName.addEventListener('input', function() {
        btnRegister.disabled = !(visitorTypeSelect.value && this.value.trim());
    });

    btnRegister.addEventListener('click', registerVisitor);

    function buildLevelButtons() {
        const levels = [
            { key: 'facil', label: 'Fácil' },
            { key: 'medio', label: 'Medio' },
            { key: 'dificil', label: 'Difícil' }
        ];
        levelContainer.innerHTML = '';
        levelButtons = [];
        levels.forEach(({ key, label }) => {
            const btn = document.createElement('button');
            btn.className = 'btn-level';
            btn.dataset.level = key;
            btn.textContent = label;
            btn.disabled = !availableLevels.includes(key);
            btn.addEventListener('click', function() {
                if (this.disabled) return;
                levelButtons.forEach(b => b.classList.remove('selected'));
                this.classList.add('selected');
                selectedLevel = this.dataset.level;
                btnStart.disabled = !(selectedCareer && selectedLevel);
            });
            levelContainer.appendChild(btn);
            levelButtons.push(btn);
        });
    }

    careerSelect.addEventListener('change', function() {
        selectedCareer = this.value;
        selectedLevel = null;
        if (selectedCareer) {
            levelButtons.forEach(btn => {
                btn.disabled = !availableLevels.includes(btn.dataset.level);
                btn.classList.remove('selected');
            });
        } else {
            levelButtons.forEach(btn => {
                btn.disabled = true;
                btn.classList.remove('selected');
            });
        }
        btnStart.disabled = true;
    });

    btnStart.addEventListener('click', function() {
        if (!selectedCareer || !selectedLevel) return;
        startGame(parseInt(selectedCareer), selectedLevel);
    });

    btnGuess.addEventListener('click', submitGuess);
    guessInput.addEventListener('keydown', function(e) {
        if (e.key === 'Enter') submitGuess();
    });

    btnPlayAgain.addEventListener('click', function() {
        switchTo(document.getElementById('setup-screen'));
        buildLevelButtons();
        btnStart.disabled = true;
        careerSelect.value = '';
        selectedCareer = null;
        selectedLevel = null;
    });

    btnRestart.addEventListener('click', function() {
        switchTo(document.getElementById('register-screen'));
        visitorTypeSelect.value = '';
        visitorName.value = '';
        subtypeGroup.classList.add('hidden');
        btnRegister.disabled = true;
    });

    function getVisibleScreen() {
        return document.querySelector('.screen:not(.hidden)');
    }

    function switchTo(to) {
        const from = getVisibleScreen();
        if (from) {
            from.classList.add('screen-exit');
            setTimeout(() => {
                from.classList.add('hidden');
                from.classList.remove('screen-exit');
                if (to) to.classList.remove('hidden');
            }, 300);
        } else if (to) {
            to.classList.remove('hidden');
        }
    }

    async function registerVisitor() {
        if (isLoading) return;
        const type = visitorTypeSelect.value;
        const name = visitorName.value.trim();
        let subtype = '';

        if (type === 'docente') {
            subtype = subtypeSelect.value;
        } else if (type === 'colegial' || type === 'universitario') {
            subtype = subtypeInput.value.trim();
        }

        if (!name || !type) return;

        isLoading = true;
        btnRegister.disabled = true;
        btnRegister.textContent = 'Registrando...';

        try {
            const response = await fetch('/api/register', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ name, visitor_type: type, subtype })
            });

            if (!response.ok) {
                const err = await response.json();
                alert(err.error || 'Error al registrar');
                return;
            }

            const data = await response.json();
            participantId = data.participant_id;
            visitorType = data.visitor_type;
            availableLevels = data.available_levels;

            switchTo(document.getElementById('setup-screen'));

            document.getElementById('player-greeting').textContent =
                `Bienvenido, ${name}!`;

            buildLevelButtons();
        } catch (err) {
            console.error('[Register] Error:', err);
            alert('Error de conexión');
        } finally {
            isLoading = false;
            btnRegister.disabled = false;
            btnRegister.textContent = 'Registrar y Jugar';
        }
    }

    async function startGame(careerId, level) {
        if (isLoading) return;
        isLoading = true;
        btnStart.disabled = true;
        btnStart.textContent = 'Iniciando...';

        try {
            const response = await fetch('/api/start', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ career_id: careerId, level, participant_id: participantId, visitor_type: visitorType })
            });

            if (!response.ok) {
                const err = await response.json();
                showMessage(err.error || 'Error al iniciar el juego', 'error');
                return;
            }

            const data = await response.json();
            setupGame(data);
        } catch (err) {
            console.error('[Game] Error:', err);
            showMessage('Error de conexión', 'error');
        } finally {
            isLoading = false;
            btnStart.disabled = false;
            btnStart.textContent = 'Comenzar partida';
        }
    }

    function setupGame(data) {
        isPlaying = true;
        totalWords = data.total_words;
        currentWordIndex = data.current_word_index;
        wonWords = data.won_words;
        currentWordLength = data.word_length;

        switchTo(document.getElementById('game-screen'));

        document.getElementById('game-info').textContent = `${data.career_name} - ${capitalize(data.level)}`;
        document.getElementById('game-context').textContent = `"${data.context}"`;
        updateProgress();
        updateAttemptsLeft(data.attempts_left);

        document.getElementById('word-result-overlay').classList.add('hidden');
        buildGrid(currentWordLength, true);
        resetInput();
        document.getElementById('btn-play-again').classList.add('hidden');
    }

    function buildGrid(wordLength, animate) {
        const grid = document.getElementById('word-grid');
        grid.innerHTML = '';
        for (let i = 0; i < 5; i++) {
            const row = document.createElement('div');
            row.className = 'grid-row';
            row.id = `row-${i}`;
            for (let j = 0; j < wordLength; j++) {
                const cell = document.createElement('div');
                cell.className = 'grid-cell';
                if (animate) cell.style.animationDelay = `${(i * wordLength + j) * 30}ms`;
                cell.id = `cell-${i}-${j}`;
                row.appendChild(cell);
            }
            grid.appendChild(row);
        }
    }

    function updateProgress() {
        document.getElementById('game-progress').textContent =
            `Palabra ${currentWordIndex} de ${totalWords} | Adivinadas: ${wonWords}`;
    }

    async function submitGuess() {
        if (!isPlaying || isLoading) return;
        const word = guessInput.value.trim().toUpperCase();
        if (word.length !== currentWordLength) {
            showMessage(`La palabra debe tener ${currentWordLength} letras`, 'error');
            guessInput.focus();
            return;
        }

        isLoading = true;
        btnGuess.disabled = true;
        guessInput.disabled = true;

        try {
            const response = await fetch('/api/guess', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ word: word })
            });

            if (!response.ok) {
                const err = await response.json();
                showMessage(err.error || 'Error al enviar intento', 'error');
                return;
            }

            const data = await response.json();

            updateGrid(data.attempts);

            if (data.game_over) {
                isPlaying = false;
                setTimeout(() => showGameOver(data), 1200);
                return;
            }

            if (data.word_complete) {
                isPlaying = false;
                wonWords = data.won_words;
                currentWordIndex = data.current_word_index;
                showWordResult(data);
                return;
            }

            updateAttemptsLeft(data.attempts_left);
            resetInput();
        } catch (err) {
            console.error('[Game] Error:', err);
            showMessage('Error de conexión', 'error');
        } finally {
            isLoading = false;
            btnGuess.disabled = false;
            guessInput.disabled = false;
            if (isPlaying) resetInput();
        }
    }

    function startNextWord(nextWord) {
        document.getElementById('word-result-overlay').classList.add('hidden');
        currentWordLength = nextWord.word_length;
        isPlaying = true;

        buildGrid(currentWordLength, true);
        updateProgress();
        updateAttemptsLeft(nextWord.attempts_left);
        document.getElementById('game-context').textContent = `"${nextWord.context}"`;
        document.getElementById('message').textContent = '';
        document.getElementById('message').className = 'message';
        btnGuess.disabled = false;
        guessInput.disabled = false;
        resetInput();
    }

    function showWordResult(data) {
        const overlay = document.getElementById('word-result-overlay');
        const icon = document.getElementById('word-result-icon');
        const label = document.getElementById('word-result-label');
        const word = document.getElementById('word-result-word');

        if (data.result === 'win') {
            icon.textContent = '🎉';
            label.textContent = '¡Adivinaste!';
            label.className = 'word-result-label win';
            word.textContent = '';
        } else {
            icon.textContent = '😞';
            label.textContent = 'Palabra correcta:';
            label.className = 'word-result-label lose';
            word.textContent = data.word;
        }

        overlay.classList.remove('hidden');
        overlay.classList.remove('fade-out');

        const delay = data.result === 'win' ? 1800 : 2800;
        setTimeout(() => {
            overlay.classList.add('fade-out');
            setTimeout(() => startNextWord(data.next_word), 400);
        }, delay);
    }

    function showGameOver(data) {
        switchTo(document.getElementById('result-screen'));

        const icon = document.getElementById('result-icon');
        const title = document.getElementById('result-title');
        const text = document.getElementById('result-text');

        if (data.total_result === 'win') {
            icon.textContent = '🏆';
            title.textContent = '¡Ganaste!';
            text.textContent = `Completaste ${data.won_words} de ${data.total_words} palabras correctamente.`;
            title.style.color = 'var(--success)';
        } else {
            icon.textContent = '😞';
            title.textContent = 'Perdiste';
            text.textContent = `Solo completaste ${data.won_words} de ${data.total_words} palabras. ¡Sigue intentando!`;
            title.style.color = 'var(--danger)';
        }
    }

    function updateGrid(attempts) {
        attempts.forEach((attempt, rowIdx) => {
            const row = document.getElementById(`row-${rowIdx}`);
            if (!row) return;
            attempt.result.forEach((status, colIdx) => {
                const cell = document.getElementById(`cell-${rowIdx}-${colIdx}`);
                if (!cell) return;
                cell.textContent = attempt.word[colIdx];
                cell.className = `grid-cell ${status} filled`;
            });
        });
    }

    function updateAttemptsLeft(count) {
        document.getElementById('game-attempts').textContent =
            `Intentos restantes: ${count}`;
    }

    function showMessage(text, type) {
        const el = document.getElementById('message');
        el.textContent = text;
        el.className = 'message';
        if (type === 'win') el.classList.add('win');
        else if (type === 'lose') el.classList.add('lose');
        else if (type === 'error') el.style.color = 'var(--danger)';
        else el.style.color = '';
    }

    function resetInput() {
        guessInput.value = '';
        guessInput.maxLength = currentWordLength;
        guessInput.focus();
    }

    function capitalize(str) {
        return str.charAt(0).toUpperCase() + str.slice(1);
    }
});
