from flask import Flask, request, jsonify, render_template
from flask_sqlalchemy import SQLAlchemy

# ----------------------
# INIT APP
# ----------------------
app = Flask(__name__)

# Database config
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///slots.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ----------------------
# DATABASE MODEL
# ----------------------
class Slot(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    time = db.Column(db.String(50), nullable=False)
    is_booked = db.Column(db.Boolean, default=False)

# ----------------------
# CREATE TABLES
# ----------------------
with app.app_context():
    db.create_all()

# ----------------------
# ROUTES
# ----------------------

# Home page (UI)
@app.route('/')
def home():
    return render_template('index.html')

# Add slot (Admin)
@app.route('/admin/add-slot', methods=['POST'])
def add_slot():
    # Support both form and JSON input
    time = request.form.get('time')

    if not time and request.is_json:
        data = request.get_json()
        time = data.get('time') if data else None

    if not time:
        return jsonify({"error": "Time is required"}), 400

    new_slot = Slot(time=time)
    db.session.add(new_slot)
    db.session.commit()

    return "Slot added successfully <br><a href='/'>Go Back</a>"

# View all slots
@app.route('/slots', methods=['GET'])
def get_slots():
    slots = Slot.query.all()

    result = []
    for s in slots:
        result.append({
            "id": s.id,
            "time": s.time,
            "is_booked": s.is_booked
        })

    return jsonify(result)

# Book a slot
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

# ----------------------
# RUN APP
# ----------------------
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5050)
