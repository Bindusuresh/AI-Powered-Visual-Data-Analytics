from .engine import train

def run(**kwargs):
    return train("clustering", **kwargs)
