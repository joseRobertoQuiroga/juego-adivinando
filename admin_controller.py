import logging

from models import Career, Keyword, Participant

logger = logging.getLogger(__name__)

class AdminController:
    @staticmethod
    def get_dashboard():
        careers = Career.get_all()
        data = []
        for c in careers:
            counts = Keyword.count_by_career(c.id)
            data.append({
                'career': c,
                'total_keywords': sum(counts.values()),
                'counts': counts,
            })
        return data

    @staticmethod
    def create_career(name, description=''):
        name = name.strip()
        if not name:
            return {'error': 'El nombre de la carrera es obligatorio'}
        if Career.get_by_name(name):
            return {'error': f'Ya existe una carrera llamada "{name}"'}
        career = Career(name=name, description=description)
        career.save()
        logger.info(f"Carrera creada: {name}")
        return {'success': True, 'career': career}

    @staticmethod
    def update_career(career_id, name, description=''):
        name = name.strip()
        if not name:
            return {'error': 'El nombre de la carrera es obligatorio'}
        career = Career.get_by_id(career_id)
        if not career:
            return {'error': 'Carrera no encontrada'}
        existing = Career.get_by_name(name)
        if existing and existing.id != career_id:
            return {'error': f'Ya existe otra carrera llamada "{name}"'}
        career.name = name
        career.description = description
        career.save()
        return {'success': True, 'career': career}

    @staticmethod
    def delete_career(career_id):
        career = Career.get_by_id(career_id)
        if not career:
            return {'error': 'Carrera no encontrada'}
        career.delete()
        return {'success': True}

    @staticmethod
    def get_career_keywords(career_id):
        career = Career.get_by_id(career_id)
        if not career:
            return None, []
        keywords = Keyword.get_by_career(career_id)
        counts = Keyword.count_by_career(career_id)
        return career, {'keywords': keywords, 'counts': counts}

    @staticmethod
    def create_keyword(word, context, level, career_id):
        word = word.strip().upper()
        context = context.strip()
        if not word or not context:
            return {'error': 'Todos los campos son obligatorios'}
        if level not in Keyword.LEVELS:
            return {'error': 'Nivel inválido'}
        career = Career.get_by_id(career_id)
        if not career:
            return {'error': 'Carrera no encontrada'}
        keyword = Keyword(word=word, context=context, level=level, career_id=career_id)
        keyword.save()
        return {'success': True, 'keyword': keyword}

    @staticmethod
    def update_keyword(keyword_id, word, context, level, career_id):
        word = word.strip().upper()
        context = context.strip()
        if not word or not context:
            return {'error': 'Todos los campos son obligatorios'}
        if level not in Keyword.LEVELS:
            return {'error': 'Nivel inválido'}
        keyword = Keyword.get_by_id(keyword_id)
        if not keyword:
            return {'error': 'Palabra no encontrada'}
        keyword.word = word
        keyword.context = context
        keyword.level = level
        keyword.career_id = career_id
        keyword.save()
        return {'success': True, 'keyword': keyword}

    @staticmethod
    def delete_keyword(keyword_id):
        keyword = Keyword.get_by_id(keyword_id)
        if not keyword:
            return {'error': 'Palabra no encontrada'}
        keyword.delete()
        return {'success': True}

    @staticmethod
    def get_participants():
        participants = Participant.get_all()
        counts = Participant.count_by_type()
        return {'participants': participants, 'counts': counts}
