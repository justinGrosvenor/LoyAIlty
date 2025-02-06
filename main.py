from PyQt6.QtWidgets import QApplication
import os
import sys
from sentence_transformers import SentenceTransformer
from ui.main_window import MainWindow
from config.settings import settings


def main():
    MODEL_PATH = f"./models/{settings.embeddings_model_name}"
    if not os.path.exists(MODEL_PATH):
        print("Downloading embedding model...")
        model = SentenceTransformer(
            f"sentence-transformers/{settings.embeddings_model_name}"
        )
        model.save(MODEL_PATH)
        print("Model downloaded and saved.")
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
