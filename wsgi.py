import os

from app import create_app
from config import ProductionConfig

app = create_app(config_class=ProductionConfig)

if __name__ == '__main__':
    host = os.environ.get('FLASK_RUN_HOST', '0.0.0.0')
    port = int(os.environ.get('PORT', 5000))
    app.run(host=host, port=port)
