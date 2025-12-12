# Sentry AI | Facial Recognition System

A high-performance, Flask-based Facial Recognition application with a premium, sci-fi inspired UI. This system uses OpenCV and Local Binary Patterns Histograms (LBPH) for robust face recognition without heavy dependencies.

![App Screenshot](app_preview.png)
*Figure 1: Sentry AI Interface running in real-time.*

## Features
*   **Real-time Recognition**: Instantly detects and identifies registered faces from the live video feed.
*   **Premium Web UI**: Fully responsive, dark-mode interface with glassmorphism and neon aesthetics.
*   **One-Click Registration**: Easily register new faces directly from the browser.
*   **Privacy-First**: All data is processed locally. Images are stored in the `known_faces` directory.
*   **Robust Error Handling**: Auto-recovery and user feedback for registration issues.

## Tech Stack
*   **Backend**: Python, Flask
*   **Computer Vision**: OpenCV (cv2), Haarcascades, LBPH Face Recognizer
*   **Frontend**: HTML5, CSS3 (Variables, Flexbox), JavaScript (Fetch API)

## Installation

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/jeyarammca/facial_recognition_python.git
    cd facial_recognition_python
    ```

2.  **Install Dependencies:**
    ```bash
    pip install flask opencv-contrib-python numpy
    ```
    *Note: `opencv-contrib-python` is required for the LBPH recognizer.*

3.  **Run the Application:**
    ```bash
    python app.py
    ```

4.  **Access the Interface:**
    Open your browser and navigate to `http://127.0.0.1:5000`.

## Usage
1.  **View Feed**: The camera will start automatically.
2.  **Register**: Type your name in the "Identity Registration" box and click "Register Face".
3.  **Recognize**: Move your head slightly or re-enter the frame. The box should turn **Green** and display your name.

## Project Structure
```
facial_recognition_python/
├── app.py              # Flask Application Entry Point
├── camera.py           # Computer Vision Logic (OpenCV)
├── known_faces/        # Storage for registered face images
├── static/
│   ├── style.css       # Premium Styling
│   └── script.js       # Client-side Logic
└── templates/
    └── index.html      # Main Web Interface
```

## License
MIT License.
