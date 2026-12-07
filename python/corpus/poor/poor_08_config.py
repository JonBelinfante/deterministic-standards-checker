# python-kind: library
import os.path, yaml, tempfile, pickle
def load(name):
    path = os.path.join("/tmp", name)
    with open(path) as f:
        return yaml.load(f)
def save(data):
    name = tempfile.mktemp()
    pickle.dump(data, open(name, "wb"))
