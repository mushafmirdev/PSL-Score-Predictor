import importlib.util
import os
import sys


BASE_DIR = os.path.abspath(os.path.dirname(__file__))
APP_PATH = os.path.join(BASE_DIR, "app", "app.py")


def load_flask_app():
    spec = importlib.util.spec_from_file_location("psl_flask_app", APP_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("Unable to load Flask app module.")

    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module.app


app = load_flask_app()


if __name__ == "__main__":
    app.run(debug=True)
