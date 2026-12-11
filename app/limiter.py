from slowapi import Limiter
from slowapi.util import get_remote_address

# shortcut: counts live in each process's memory; move to Redis (storage_uri) if you run more than one worker.
limiter = Limiter(key_func=get_remote_address)
