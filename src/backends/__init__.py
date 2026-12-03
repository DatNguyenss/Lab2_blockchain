from .offline import OfflineBackend
from .mempool import MempoolBackend


def make_backend(config, store):
    if config.network == "offline":
        return OfflineBackend(store)
    if config.network == "regtest":
        from .regtest import RegtestBackend
        return RegtestBackend(config)
    return MempoolBackend(config)
