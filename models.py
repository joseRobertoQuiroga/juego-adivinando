import unicodedata
import logging

from database import get_connection

VISITOR_LEVELS = {
    'docente': ['dificil'],
    'colegial': ['facil', 'medio', 'dificil'],
    'universitario': ['medio', 'dificil'],
    'visitante': ['medio', 'dificil'],
}

logger = logging.getLogger(__name__)

def normalize(text):
    text = text.upper().strip()
    result = []
    for char in text:
        if char == 'Ñ':
            result.append('Ñ')
        else:
            decomposed = unicodedata.normalize('NFKD', char)
            for c in decomposed:
                if unicodedata.category(c) != 'Mn':
                    result.append(c)
    return ''.join(result)

class Career:
    def __init__(self, id=None, name='', description='', **kwargs):
        self.id = id
        self.name = name
        self.description = description

    @staticmethod
    def get_all():
        conn = get_connection()
        rows = conn.execute("SELECT * FROM careers ORDER BY name").fetchall()
        conn.close()
        return [Career(**dict(r)) for r in rows]

    @staticmethod
    def get_by_id(career_id):
        conn = get_connection()
        row = conn.execute("SELECT * FROM careers WHERE id = ?", (career_id,)).fetchone()
        conn.close()
        if row:
            return Career(**dict(row))

    @staticmethod
    def get_by_name(name):
        conn = get_connection()
        row = conn.execute("SELECT * FROM careers WHERE name = ?", (name,)).fetchone()
        conn.close()
        if row:
            return Career(**dict(row))

    def save(self):
        conn = get_connection()
        if self.id:
            conn.execute("UPDATE careers SET name = ?, description = ? WHERE id = ?",
                         (self.name, self.description, self.id))
            logger.info(f"Carrera actualizada: ID={self.id}, nombre={self.name}")
        else:
            cursor = conn.execute("INSERT INTO careers (name, description) VALUES (?, ?)",
                                  (self.name, self.description))
            self.id = cursor.lastrowid
            logger.info(f"Carrera creada: ID={self.id}, nombre={self.name}")
        conn.commit()
        conn.close()

    def delete(self):
        conn = get_connection()
        conn.execute("DELETE FROM careers WHERE id = ?", (self.id,))
        conn.commit()
        conn.close()
        logger.info(f"Carrera eliminada: ID={self.id}, nombre={self.name}")

    @staticmethod
    def count_keywords(career_id):
        conn = get_connection()
        row = conn.execute("SELECT COUNT(*) as total FROM keywords WHERE career_id = ?",
                           (career_id,)).fetchone()
        conn.close()
        return row['total']

class Keyword:
    LEVELS = ['facil', 'medio', 'dificil']

    def __init__(self, id=None, word='', context='', level='facil', career_id=None, **kwargs):
        self.id = id
        self.word = word
        self.context = context
        self.level = level
        self.career_id = career_id

    @staticmethod
    def get_by_career_and_level(career_id, level):
        conn = get_connection()
        row = conn.execute(
            "SELECT * FROM keywords WHERE career_id = ? AND level = ? ORDER BY RANDOM() LIMIT 1",
            (career_id, level)
        ).fetchone()
        conn.close()
        if row:
            logger.info(f"Palabra seleccionada: ID={row['id']}, level={level}")
            return Keyword(**dict(row))

    @staticmethod
    def get_random_by_career_and_level(career_id, level, count=4):
        conn = get_connection()
        rows = conn.execute(
            "SELECT * FROM keywords WHERE career_id = ? AND level = ? ORDER BY RANDOM() LIMIT ?",
            (career_id, level, count)
        ).fetchall()
        conn.close()
        return [Keyword(**dict(r)) for r in rows]

    @staticmethod
    def get_by_career(career_id):
        conn = get_connection()
        rows = conn.execute(
            "SELECT * FROM keywords WHERE career_id = ? ORDER BY level, word",
            (career_id,)
        ).fetchall()
        conn.close()
        return [Keyword(**dict(r)) for r in rows]

    @staticmethod
    def get_by_id(keyword_id):
        conn = get_connection()
        row = conn.execute("SELECT * FROM keywords WHERE id = ?", (keyword_id,)).fetchone()
        conn.close()
        if row:
            return Keyword(**dict(row))

    @staticmethod
    def count_by_career(career_id):
        conn = get_connection()
        rows = conn.execute(
            "SELECT level, COUNT(*) as total FROM keywords WHERE career_id = ? GROUP BY level",
            (career_id,)
        ).fetchall()
        conn.close()
        return {r['level']: r['total'] for r in rows}

    def save(self):
        conn = get_connection()
        if self.id:
            conn.execute(
                "UPDATE keywords SET word = ?, context = ?, level = ?, career_id = ? WHERE id = ?",
                (self.word, self.context, self.level, self.career_id, self.id)
            )
            logger.info(f"Palabra actualizada: ID={self.id}")
        else:
            cursor = conn.execute(
                "INSERT INTO keywords (word, context, level, career_id) VALUES (?, ?, ?, ?)",
                (self.word, self.context, self.level, self.career_id)
            )
            self.id = cursor.lastrowid
            logger.info(f"Palabra creada: ID={self.id}, word={self.word}")
        conn.commit()
        conn.close()

    def delete(self):
        conn = get_connection()
        conn.execute("DELETE FROM keywords WHERE id = ?", (self.id,))
        conn.commit()
        conn.close()
        logger.info(f"Palabra eliminada: ID={self.id}, word={self.word}")

    def validate_intent(self, intent):
        normalized_intent = normalize(intent)
        normalized_word = normalize(self.word)

        logger.info(f"Validando intento: '{intent}' contra palabra clave: '{self.word}'")
        logger.info(f"Normalizado: '{normalized_intent}' contra '{normalized_word}'")

        if len(normalized_intent) != len(normalized_word):
            logger.warning(f"Longitud incorrecta: {len(normalized_intent)} vs {len(normalized_word)}")
            return None

        result = [''] * len(normalized_word)
        word_chars = list(normalized_word)
        intent_chars = list(normalized_intent)

        for i in range(len(word_chars)):
            if intent_chars[i] == word_chars[i]:
                result[i] = 'correct'
                word_chars[i] = None
                intent_chars[i] = None

        for i in range(len(word_chars)):
            if intent_chars[i] is None:
                continue
            if intent_chars[i] in word_chars:
                result[i] = 'exists'
                idx = word_chars.index(intent_chars[i])
                word_chars[idx] = None
            else:
                result[i] = 'wrong'

        is_win = all(r == 'correct' for r in result)
        logger.info(f"Resultado: {result}, ganó: {is_win}")
        return {'result': result, 'is_win': is_win}

class Participant:
    TYPES = ['docente', 'colegial', 'universitario', 'visitante']

    def __init__(self, id=None, name='', visitor_type='visitante', subtype='', **kwargs):
        self.id = id
        self.name = name
        self.visitor_type = visitor_type
        self.subtype = subtype

    @staticmethod
    def get_all():
        conn = get_connection()
        rows = conn.execute("SELECT * FROM participants ORDER BY created_at DESC").fetchall()
        conn.close()
        return [Participant(**dict(r)) for r in rows]

    @staticmethod
    def get_by_id(participant_id):
        conn = get_connection()
        row = conn.execute("SELECT * FROM participants WHERE id = ?", (participant_id,)).fetchone()
        conn.close()
        if row:
            return Participant(**dict(row))

    @staticmethod
    def get_available_levels(visitor_type):
        return VISITOR_LEVELS.get(visitor_type, ['medio', 'dificil'])

    @staticmethod
    def get_type_label(visitor_type):
        labels = {
            'docente': 'Docente',
            'colegial': 'Est. Colegial',
            'universitario': 'Est. Universitario',
            'visitant': 'Visitante',
        }
        return labels.get(visitor_type, visitor_type)

    @staticmethod
    def count_by_type():
        conn = get_connection()
        rows = conn.execute(
            "SELECT visitor_type, COUNT(*) as total FROM participants GROUP BY visitor_type"
        ).fetchall()
        conn.close()
        return {r['visitor_type']: r['total'] for r in rows}

    def save(self):
        conn = get_connection()
        cursor = conn.execute(
            "INSERT INTO participants (name, visitor_type, subtype) VALUES (?, ?, ?)",
            (self.name, self.visitor_type, self.subtype)
        )
        self.id = cursor.lastrowid
        conn.commit()
        conn.close()
        logger.info(f"Participante registrado: ID={self.id}, {self.name} ({self.visitor_type})")
