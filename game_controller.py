import logging

from models import Career, Keyword

logger = logging.getLogger(__name__)

MAX_ATTEMPTS = 5
WORDS_PER_GAME = 4
WIN_THRESHOLD = 3

class GameController:
    def __init__(self):
        self.reset()

    def reset(self):
        self.career = None
        self.level = None
        self.words = []
        self.current_word_idx = 0
        self.attempts = []
        self.word_results = []
        self.won_words = 0
        self.is_finished = False
        self.participant_id = None
        self.visitor_type = None

    def start_game(self, career_id, level, participant_id=None, visitor_type=None):
        career = Career.get_by_id(career_id)
        if not career:
            return {'error': 'Carrera no encontrada'}

        keywords = Keyword.get_random_by_career_and_level(career_id, level, count=WORDS_PER_GAME)
        if len(keywords) < WORDS_PER_GAME:
            return {'error': f'Solo hay {len(keywords)} palabras disponibles para {career.name} nivel {level}. Se necesitan al menos {WORDS_PER_GAME}.'}

        self.reset()
        self.career = career
        self.level = level
        self.words = keywords
        self.participant_id = participant_id
        self.visitor_type = visitor_type

        first = self.words[0]
        return {
            'career_name': career.name,
            'level': level,
            'total_words': WORDS_PER_GAME,
            'current_word_index': 1,
            'word_length': len(first.word),
            'context': first.context,
            'attempts_left': MAX_ATTEMPTS,
            'won_words': 0,
        }

    def submit_attempt(self, intent):
        if self.is_finished:
            return {'error': 'El juego ya terminó'}

        if not self.words:
            return {'error': 'No hay partida activa'}

        keyword = self.words[self.current_word_idx]

        if len(intent) != len(keyword.word):
            return {'error': f'La palabra debe tener {len(keyword.word)} letras'}

        validation = keyword.validate_intent(intent)
        if not validation:
            return {'error': 'Error al validar la palabra'}

        self.attempts.append({
            'word': intent.upper(),
            'result': validation['result'],
        })

        is_word_won = validation['is_win']
        is_word_lost = len(self.attempts) >= MAX_ATTEMPTS

        if not is_word_won and not is_word_lost:
            return {
                'attempts': self.attempts,
                'attempts_left': MAX_ATTEMPTS - len(self.attempts),
            }

        if is_word_won:
            self.won_words += 1
            result_label = 'win'
        else:
            result_label = 'lose'

        self.word_results.append(result_label)

        is_last_word = self.current_word_idx >= WORDS_PER_GAME - 1

        if is_last_word:
            self.is_finished = True
            total_won = self.won_words
            total_result = 'win' if total_won >= WIN_THRESHOLD else 'lose'
            logger.info(f"Juego terminado: {total_won}/{WORDS_PER_GAME} palabras adivinadas, resultado: {total_result}")
            return {
                'attempts': self.attempts,
                'word_complete': True,
                'result': result_label,
                'word': keyword.word,
                'game_over': True,
                'won_words': total_won,
                'total_words': WORDS_PER_GAME,
                'total_result': total_result,
            }

        self.current_word_idx += 1
        self.attempts = []
        next_word = self.words[self.current_word_idx]
        logger.info(f"Siguiente palabra ({self.current_word_idx + 1}/{WORDS_PER_GAME}): {next_word.word}")

        return {
            'attempts': self.attempts,
            'word_complete': True,
            'result': result_label,
            'word': keyword.word,
            'current_word_index': self.current_word_idx + 1,
            'total_words': WORDS_PER_GAME,
            'won_words': self.won_words,
            'next_word': {
                'word_length': len(next_word.word),
                'context': next_word.context,
                'attempts_left': MAX_ATTEMPTS,
            },
        }
