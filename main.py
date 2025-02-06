from PyQt6.QtWidgets import QApplication
import os
import sys
from sentence_transformers import SentenceTransformer
from ui.main_window import MainWindow


def main():
    MODEL_PATH = "./models/all-MiniLM-L6-v2"
    if not os.path.exists(MODEL_PATH):
        print("Downloading embedding model...")
        model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
        model.save(MODEL_PATH)
        print("Model downloaded and saved.")
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
