from flask import Flask, render_template, Response, request, jsonify
from camera import VideoCamera
import time
import atexit
import signal
import sys

app = Flask(__name__)

# Global camera instance to persist state
video_stream = VideoCamera()

def cleanup(*args):
    print("Releasing camera...")
    video_stream.release()
    sys.exit(0)

# Register cleanup on exit
atexit.register(cleanup)
signal.signal(signal.SIGINT, cleanup)
signal.signal(signal.SIGTERM, cleanup)

@app.route('/')
def index():
    return render_template('index.html')

def gen(camera):
    while True:
        frame = camera.get_frame()
        if frame:
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n\r\n')
        else:
            # If camera fails or is disconnected, maybe send a placeholder or wait
            time.sleep(0.1)

@app.route('/video_feed')
def video_feed():
    return Response(gen(video_stream),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/register_face', methods=['POST'])
def register_face():
    data = request.json
    name = data.get('name')
    if not name:
        return jsonify({'success': False, 'message': 'Name is required'})
    
    success, message = video_stream.register_face(name)
    return jsonify({'success': success, 'message': message})

if __name__ == '__main__':
    # usage_reloader=False to prevent double loading and ensure camera releases correctly
    app.run(host='0.0.0.0', port=5000, debug=True, use_reloader=False)
