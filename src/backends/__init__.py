from .offline import OfflineBackend
from .mempool import MempoolBackend


def make_backend(config, store):
    if config.network == "offline":
        return OfflineBackend(store)
    return MempoolBackend(config)
