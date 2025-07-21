
from flask import Flask
from flask_cors import CORS
from api import register_routes

app = Flask(__name__)


register_routes(app)

CORS(app, resources={r"/api/*": {"origins": "*"}})

if __name__ == '__main__':
    app.run(debug=True)
