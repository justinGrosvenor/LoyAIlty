from PyQt6.QtWidgets import QApplication
import os
import sys
from sentence_transformers import SentenceTransformer
from ui.main_window import MainWindow
from config.settings import settings
from config.logging_config import setup_logging, get_logger

# Initialize logging
setup_logging()
logger = get_logger(__name__)


def main():
    logger.info("Starting LoyAIlty application")

    MODEL_PATH = f"./models/{settings.embeddings_model_name}"
    if not os.path.exists(MODEL_PATH):
        logger.info("Downloading embedding model...")
        model = SentenceTransformer(
            f"sentence-transformers/{settings.embeddings_model_name}"
        )
        model.save(MODEL_PATH)
        logger.info("Model downloaded and saved")
    else:
        logger.info("Embedding model found at " + MODEL_PATH)

    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    logger.info("Main window displayed")
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
