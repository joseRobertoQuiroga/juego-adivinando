import logging
import os

from flask import Flask, render_template, request, jsonify, session

from database import init_db
from game_controller import GameController
from admin_controller import AdminController
from models import Career, Participant, VISITOR_LEVELS

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = os.urandom(24)

game = GameController()

@app.route('/')
def index():
    careers = Career.get_all()
    return render_template('index.html', careers=careers, visitor_levels=VISITOR_LEVELS)

@app.route('/api/register', methods=['POST'])
def api_register():
    data = request.get_json()
    name = data.get('name', '').strip()
    visitor_type = data.get('visitor_type', '')
    subtype = data.get('subtype', '').strip()

    if not name:
        return jsonify({'error': 'El nombre es obligatorio'}), 400
    if visitor_type not in Participant.TYPES:
        return jsonify({'error': 'Tipo de visitante inválido'}), 400

    p = Participant(name=name, visitor_type=visitor_type, subtype=subtype)
    p.save()

    logger.info(f"Visitante registrado: {p.name} ({visitor_type}, {subtype}) ID={p.id}")
    return jsonify({
        'success': True,
        'participant_id': p.id,
        'visitor_type': visitor_type,
        'available_levels': Participant.get_available_levels(visitor_type),
    })

@app.route('/api/start', methods=['POST'])
def api_start():
    data = request.get_json()
    career_id = data.get('career_id')
    level = data.get('level')
    participant_id = data.get('participant_id')
    visitor_type = data.get('visitor_type')
    logger.info(f"Iniciando juego: career_id={career_id}, level={level}, participant={participant_id}")
    result = game.start_game(career_id, level, participant_id, visitor_type)
    if 'error' in result:
        return jsonify(result), 400
    return jsonify(result)

@app.route('/api/guess', methods=['POST'])
def api_guess():
    data = request.get_json()
    intent = data.get('word', '').strip().upper()
    logger.info(f"Intento recibido: '{intent}'")
    result = game.submit_attempt(intent)
    if 'error' in result:
        return jsonify(result), 400
    return jsonify(result)

@app.route('/api/reset', methods=['POST'])
def api_reset():
    game.reset()
    logger.info("Juego reiniciado manualmente")
    return jsonify({'success': True})

# --- ADMIN ROUTES ---

@app.route('/admin')
def admin_index():
    data = AdminController.get_dashboard()
    participants_data = AdminController.get_participants()
    return render_template(
        'admin.html', careers_data=data,
        participants_data=participants_data,
        edit_career=None, edit_keyword=None
    )

@app.route('/admin/career/create', methods=['POST'])
def admin_career_create():
    name = request.form.get('name', '')
    description = request.form.get('description', '')
    result = AdminController.create_career(name, description)
    if 'error' in result:
        data = AdminController.get_dashboard()
        return render_template('admin.html', careers_data=data, error=result['error']), 400
    return redirect_safe()

@app.route('/admin/career/<int:career_id>/edit', methods=['GET'])
def admin_career_edit(career_id):
    data = AdminController.get_dashboard()
    career = Career.get_by_id(career_id)
    return render_template('admin.html', careers_data=data, edit_career=career)

@app.route('/admin/career/<int:career_id>/update', methods=['POST'])
def admin_career_update(career_id):
    name = request.form.get('name', '')
    description = request.form.get('description', '')
    result = AdminController.update_career(career_id, name, description)
    if 'error' in result:
        data = AdminController.get_dashboard()
        return render_template('admin.html', careers_data=data, error=result['error']), 400
    return redirect_safe()

@app.route('/admin/career/<int:career_id>/delete', methods=['POST'])
def admin_career_delete(career_id):
    AdminController.delete_career(career_id)
    return redirect_safe()

@app.route('/admin/career/<int:career_id>/keywords')
def admin_career_keywords(career_id):
    career, kw_data = AdminController.get_career_keywords(career_id)
    if not career:
        return redirect_safe('/admin')
    return render_template('admin_keywords.html', career=career, data=kw_data)

@app.route('/admin/career/<int:career_id>/keyword/create', methods=['POST'])
def admin_keyword_create(career_id):
    word = request.form.get('word', '')
    context = request.form.get('context', '')
    level = request.form.get('level', 'facil')
    result = AdminController.create_keyword(word, context, level, career_id)
    if 'error' in result:
        career, kw_data = AdminController.get_career_keywords(career_id)
        return render_template('admin_keywords.html', career=career, data=kw_data, error=result['error']), 400
    return redirect_safe(f'/admin/career/{career_id}/keywords')

@app.route('/admin/keyword/<int:keyword_id>/edit', methods=['GET'])
def admin_keyword_edit(keyword_id):
    from models import Keyword
    kw = Keyword.get_by_id(keyword_id)
    if not kw:
        return redirect_safe('/admin')
    career, kw_data = AdminController.get_career_keywords(kw.career_id)
    return render_template('admin_keywords.html', career=career, data=kw_data, edit_keyword=kw)

@app.route('/admin/keyword/<int:keyword_id>/update', methods=['POST'])
def admin_keyword_update(keyword_id):
    from models import Keyword
    kw = Keyword.get_by_id(keyword_id)
    if not kw:
        return redirect_safe('/admin')
    word = request.form.get('word', '')
    context = request.form.get('context', '')
    level = request.form.get('level', 'facil')
    result = AdminController.update_keyword(keyword_id, word, context, level, kw.career_id)
    if 'error' in result:
        career, kw_data = AdminController.get_career_keywords(kw.career_id)
        return render_template('admin_keywords.html', career=career, data=kw_data, error=result['error']), 400
    return redirect_safe(f'/admin/career/{kw.career_id}/keywords')

@app.route('/admin/keyword/<int:keyword_id>/delete', methods=['POST'])
def admin_keyword_delete(keyword_id):
    from models import Keyword
    kw = Keyword.get_by_id(keyword_id)
    if kw:
        AdminController.delete_keyword(keyword_id)
        return redirect_safe(f'/admin/career/{kw.career_id}/keywords')
    return redirect_safe('/admin')

def redirect_safe(location=None):
    from flask import redirect, url_for
    if location:
        return redirect(location)
    referrer = request.referrer
    if referrer:
        return redirect(referrer)
    return redirect(url_for('admin_index'))

if __name__ == '__main__':
    init_db()
    logger.info("Servidor iniciado en http://localhost:5000")
    app.run(debug=True, port=5000)
