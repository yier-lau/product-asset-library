import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads', 'products')
DATABASE = os.path.join(BASE_DIR, 'data.db')
THUMBNAIL_SIZE = (300, 300)
MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50MB
ALLOWED_IMAGE_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}
ALLOWED_VIDEO_EXTENSIONS = {'mp4', 'mov', 'webm'}
