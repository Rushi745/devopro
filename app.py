from flask import Flask, request, jsonify, render_template
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///slots.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

class Slot(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    time = db.Column(db.String(50), nullable=False)
    description = db.Column(db.String(300), nullable=True)
    is_booked = db.Column(db.Boolean, default=False)

with app.app_context():
    db.create_all()

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/admin/add-slot', methods=['POST'])
def add_slot():
    data = request.get_json() if request.is_json else None
    title = (data.get('title') if data else None) or request.form.get('title')
    time = (data.get('time') if data else None) or request.form.get('time')
    description = (data.get('description') if data else None) or request.form.get('description', '')
    if not title:
        return jsonify({"error": "Title is required"}), 400
    if not time:
        return jsonify({"error": "Time is required"}), 400
    new_slot = Slot(title=title, time=time, description=description)
    db.session.add(new_slot)
    db.session.commit()
    return jsonify({"message": "Slot added successfully", "id": new_slot.id})

@app.route('/slots', methods=['GET'])
def get_slots():
    slots = Slot.query.order_by(Slot.id.desc()).all()
    return jsonify([{"id": s.id, "title": s.title, "time": s.time, "description": s.description or "", "is_booked": s.is_booked} for s in slots])

@app.route('/book/<int:id>', methods=['POST'])
def book_slot(id):
    slot = Slot.query.get(id)
    if not slot:
        return jsonify({"error": "Slot not found"}), 404
    if slot.is_booked:
        return jsonify({"error": "Slot already booked"}), 400
    slot.is_booked = True
    db.session.commit()
    return jsonify({"message": "Slot booked successfully"})

@app.route('/reset/<int:id>', methods=['POST'])
def reset_slot(id):
    slot = Slot.query.get(id)
    if not slot:
        return jsonify({"error": "Slot not found"}), 404
    slot.is_booked = False
    db.session.commit()
    return jsonify({"message": "Slot reset successfully"})

@app.route('/delete/<int:id>', methods=['DELETE'])
def delete_slot(id):
    slot = Slot.query.get(id)
    if not slot:
        return jsonify({"error": "Slot not found"}), 404
    db.session.delete(slot)
    db.session.commit()
    return jsonify({"message": "Slot deleted"})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5050)
