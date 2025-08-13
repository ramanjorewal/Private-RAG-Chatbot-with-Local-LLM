import sys
import requests
import json
from PyQt6.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, 
                             QHBoxLayout, QWidget, QTextEdit, QLineEdit, 
                             QPushButton, QLabel, QScrollArea, QFrame, QProgressBar)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt6.QtGui import QFont, QIcon, QTextCursor

class BackendWorker(QThread):
    response_ready = pyqtSignal(dict)
    error_occurred = pyqtSignal(str)
    
    def __init__(self, question, backend_url="http://localhost:5000"):
        super().__init__()
        self.question = question
        self.backend_url = backend_url
    
    def run(self):
        try:
            response = requests.post(
                f"{self.backend_url}/ask",
                json={"question": self.question},
                timeout=60  # Increased timeout to 60 seconds
            )
            
            if response.status_code == 200:
                self.response_ready.emit(response.json())
            else:
                error_data = response.json()
                self.error_occurred.emit(error_data.get('error', 'Unknown error'))
                
        except requests.exceptions.ConnectionError:
            self.error_occurred.emit("Cannot connect to backend. Please start the backend server first (python backend_server.py).")
        except requests.exceptions.Timeout:
            self.error_occurred.emit("Request timed out. The backend might still be loading the model. Please wait a moment and try again.")
        except Exception as e:
            self.error_occurred.emit(f"Error: {str(e)}")

class HealthCheckWorker(QThread):
    health_updated = pyqtSignal(bool, str)
    
    def __init__(self, backend_url="http://localhost:5000"):
        super().__init__()
        self.backend_url = backend_url
    
    def run(self):
        try:
            response = requests.get(f"{self.backend_url}/health", timeout=10)  # Increased timeout
            if response.status_code == 200:
                data = response.json()
                if data.get('model_loaded') or data.get('retriever_loaded'):
                    self.health_updated.emit(True, "✅ Backend ready")
                else:
                    self.health_updated.emit(False, "⏳ Backend initializing...")
            else:
                self.health_updated.emit(False, "❌ Backend error")
        except requests.exceptions.Timeout:
            self.health_updated.emit(False, "⏳ Backend loading...")
        except:
            self.health_updated.emit(False, "❌ Backend not available")

class ChatWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Private RAG Chatbot")
        self.setGeometry(100, 100, 900, 700)
        
        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Create layout
        layout = QVBoxLayout(central_widget)
        
        # Title and status
        title_layout = QHBoxLayout()
        
        title = QLabel("Private RAG Chatbot")
        title.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_layout.addWidget(title)
        
        self.status_label = QLabel("❌ Backend not available")
        self.status_label.setFont(QFont("Arial", 10))
        self.status_label.setStyleSheet("color: red;")
        title_layout.addWidget(self.status_label)
        
        layout.addLayout(title_layout)
        
        # Chat display area
        self.chat_display = QTextEdit()
        self.chat_display.setReadOnly(True)
        self.chat_display.setFont(QFont("Consolas", 10))
        self.chat_display.setStyleSheet("""
            QTextEdit {
                background-color: #f8f9fa;
                border: 1px solid #dee2e6;
                border-radius: 5px;
                padding: 10px;
            }
        """)
        layout.addWidget(self.chat_display)
        
        # Input area
        input_layout = QHBoxLayout()
        
        self.input_field = QLineEdit()
        self.input_field.setPlaceholderText("Ask a question...")
        self.input_field.setFont(QFont("Arial", 11))
        self.input_field.returnPressed.connect(self.send_message)
        self.input_field.setStyleSheet("""
            QLineEdit {
                padding: 8px;
                border: 2px solid #007bff;
                border-radius: 5px;
                font-size: 14px;
            }
            QLineEdit:focus {
                border-color: #0056b3;
            }
        """)
        input_layout.addWidget(self.input_field)
        
        self.send_button = QPushButton("Send")
        self.send_button.clicked.connect(self.send_message)
        self.send_button.setStyleSheet("""
            QPushButton {
                background-color: #007bff;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #0056b3;
            }
            QPushButton:pressed {
                background-color: #004085;
            }
            QPushButton:disabled {
                background-color: #6c757d;
            }
        """)
        input_layout.addWidget(self.send_button)
        
        layout.addLayout(input_layout)
        
        # Progress bar for loading
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)
        
        # Initialize
        self.chat_worker = None
        self.health_worker = None
        self.add_message("System", "Welcome to Private RAG Chatbot! 🤖\n\nThis chatbot can answer questions from your local documents and optionally search the web.\n\nTo get started:\n1. Make sure the backend is running (python backend_server.py)\n2. Ask questions about your documents\n3. For questions outside your knowledge base, configure web search in SETUP_WEB_SEARCH.md")
        
        # Start health check timer
        self.health_timer = QTimer()
        self.health_timer.timeout.connect(self.check_backend_health)
        self.health_timer.start(5000)  # Check every 5 seconds
        
        # Initial health check
        self.check_backend_health()
    
    def check_backend_health(self):
        """Check if backend is available"""
        if self.health_worker:
            self.health_worker.quit()
            self.health_worker.wait()
        
        self.health_worker = HealthCheckWorker()
        self.health_worker.health_updated.connect(self.update_health_status)
        self.health_worker.start()
    
    def update_health_status(self, is_healthy, message):
        """Update the health status display"""
        self.status_label.setText(message)
        if is_healthy:
            self.status_label.setStyleSheet("color: green;")
            self.send_button.setEnabled(True)
        else:
            self.status_label.setStyleSheet("color: red;")
            self.send_button.setEnabled(False)
    
    def send_message(self):
        question = self.input_field.text().strip()
        if not question:
            return
        
        self.add_message("You", question)
        self.input_field.clear()
        self.send_button.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, 0)  # Indeterminate progress
        
        # Start worker thread
        self.chat_worker = BackendWorker(question)
        self.chat_worker.response_ready.connect(self.handle_response)
        self.chat_worker.error_occurred.connect(self.handle_error)
        self.chat_worker.start()
    
    def handle_response(self, data):
        answer = data.get('answer', 'No answer received')
        sources = data.get('sources', [])
        
        self.add_message("Assistant", answer)
        if sources:
            sources_text = "Sources: " + ", ".join(sources[:3])
            self.add_message("System", sources_text)
        
        self.send_button.setEnabled(True)
        self.progress_bar.setVisible(False)
    
    def handle_error(self, error_message):
        self.add_message("System", f"Error: {error_message}")
        self.send_button.setEnabled(True)
        self.progress_bar.setVisible(False)
    
    def add_message(self, sender, message):
        timestamp = QTimer().remainingTime()
        formatted_message = f"[{sender}]: {message}\n\n"
        
        # Set text color based on sender
        cursor = self.chat_display.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        
        # Apply formatting
        if sender == "You":
            self.chat_display.append(f'<span style="color: #007bff; font-weight: bold;">{formatted_message}</span>')
        elif sender == "Assistant":
            self.chat_display.append(f'<span style="color: #28a745; font-weight: bold;">{formatted_message}</span>')
        else:
            self.chat_display.append(f'<span style="color: #6c757d; font-style: italic;">{formatted_message}</span>')
        
        # Auto-scroll to bottom
        scrollbar = self.chat_display.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

def main_ui():
    app = QApplication(sys.argv)
    
    # Set application style
    app.setStyle('Fusion')
    
    # Create and show window
    window = ChatWindow()
    window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main_ui()
