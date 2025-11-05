
print("Starting app.py")
import os
try:
    from flask import Flask, request, jsonify, send_from_directory
    from PIL import Image, ImageEnhance, ImageFilter
except ImportError as e:
    print(f"ImportError: {e}")
    exit(1)
import uuid
import json

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
RENDER_FOLDER = 'renders'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['RENDER_FOLDER'] = RENDER_FOLDER

# In-memory database for sessions
sessions = {}

@app.route('/v1/session/create', methods=['POST'])
def create_session():
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400
    if file:
        session_id = str(uuid.uuid4())
        filename = f"{session_id}.png"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        img = Image.open(filepath)
        width, height = img.size

        session = {
            "session_id": session_id,
            "base_image_url": f"/uploads/{filename}",
            "current_metadata": {
                "width": width,
                "height": height
            },
            "preview_url": f"/render/{session_id}/latest.png",
            "selection": {
                "type": "rectangle",
                "x": 0, "y": 0, "width": width, "height": height
            },
            "history": []
        }
        sessions[session_id] = session
        return jsonify(session), 201

@app.route('/v1/session/<session_id>', methods=['GET'])
def get_session(session_id):
    session = sessions.get(session_id)
    if not session:
        return jsonify({"error": "Session not found"}), 404
    return jsonify(session)

@app.route('/v1/session/<session_id>/execute', methods=['POST'])
def execute_operations(session_id):
    session = sessions.get(session_id)
    if not session:
        return jsonify({"error": "Session not found"}), 404
    
    operations = request.json.get('operations', [])
    session['history'].extend(operations)
    
    # In a real implementation, this would trigger a re-render
    # For the POC, we'll just update the history
    
    return jsonify(session)

@app.route('/render/<session_id>/latest.png', methods=['GET'])
def render_image(session_id):
    session = sessions.get(session_id)
    if not session:
        return jsonify({"error": "Session not found"}), 404

    base_image_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{session_id}.png")
    img = Image.open(base_image_path)

    for op in session['history']:
        tool = op.get('tool')
        params = op.get('params')
        if tool == 'resize':
            img = img.resize((params.get('width', img.width), params.get('height', img.height)))
        elif tool == 'rotate':
            img = img.rotate(params.get('degrees', 0))
        elif tool == 'rotate':
            img = img.rotate(params.get('degrees', 0))
        elif tool == 'adjust_filter':
            filter_type = params.get('filter')
            amount = params.get('amount')
            if filter_type == 'brightness':
                enhancer = ImageEnhance.Brightness(img)
            elif filter_type == 'contrast':
                enhancer = ImageEnhance.Contrast(img)
            elif filter_type == 'saturation':
                enhancer = ImageEnhance.Color(img)
            else:
                continue
            img = enhancer.enhance(amount)
        elif tool == 'apply_effect':
            effect_type = params.get('effect')
            if effect_type == 'grayscale':
                img = img.convert('L')
            elif effect_type == 'blur':
                img = img.filter(ImageFilter.BLUR)
            elif effect_type == 'sharpen':
                img = img.filter(ImageFilter.SHARPEN)
        # Add more operations here as needed

    render_path = os.path.join(app.config['RENDER_FOLDER'], f"{session_id}_latest.png")
    img.save(render_path)
    
    return send_from_directory(app.config['RENDER_FOLDER'], f"{session_id}_latest.png")

if __name__ == '__main__':
    if not os.path.exists(UPLOAD_FOLDER):
        os.makedirs(UPLOAD_FOLDER)
    if not os.path.exists(RENDER_FOLDER):
        os.makedirs(RENDER_FOLDER)
    print("Starting Flask server")
    app.run(debug=True, port=5001)
