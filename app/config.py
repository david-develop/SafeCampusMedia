import os
from dotenv import load_dotenv

load_dotenv()

# Base de datos (SQLite por defecto, sin configuración extra)
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./safecampus.db")

# JWT
SECRET_KEY = os.getenv("SECRET_KEY", "cambia_esto_en_produccion")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))

# Cloudmersive — API Key solo en backend, nunca expuesta al cliente (NFR-02)
CLOUDMERSIVE_API_KEY = os.getenv("CLOUDMERSIVE_API_KEY", "")

# Umbrales NSFW: score >= REJECT → RECHAZADA, >= REVIEW → EN_REVISION (NFR-06)
NSFW_REJECT_THRESHOLD = float(os.getenv("NSFW_REJECT_THRESHOLD", "0.7"))
NSFW_REVIEW_THRESHOLD = float(os.getenv("NSFW_REVIEW_THRESHOLD", "0.4"))

# Tamaño máximo de imagen en MB (FR-02)
MAX_IMAGE_SIZE_MB = float(os.getenv("MAX_IMAGE_SIZE_MB", "3.5"))
