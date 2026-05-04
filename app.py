from flask import Flask
from config import Config
import database
from routes import auth, core, admin, user

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # init db teardown
    database.init_app(app)

    # just to make the code easy to read we use flask blueprints
    # this allows us to split the entire thing into differnent files
    app.register_blueprint(auth.bp)
    app.register_blueprint(user.bp)
    app.register_blueprint(admin.bp)
    app.register_blueprint(core.bp)

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
