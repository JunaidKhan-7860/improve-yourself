import os

from app import create_app
from config import DevelopmentConfig, ProductionConfig

config_name = os.environ.get('FLASK_CONFIG', 'development').lower()
config_class = ProductionConfig if config_name == 'production' else DevelopmentConfig

app = create_app(config_class=config_class)

if __name__ == '__main__':
    host = os.environ.get('FLASK_RUN_HOST', '127.0.0.1')
    port = int(os.environ.get('PORT', 5000))
    app.run(host=host, port=port, debug=app.config.get('DEBUG', False))
