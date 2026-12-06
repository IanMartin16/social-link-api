# clients/alternative_client.py
import httpx
from utils.cache import cache

ALTERNATIVE_FNG_URL = "https://api.alternative.me/fng/"
FNG_TTL = 6 * 60 * 60   # 6h — alternative.me actualiza 1x/día

async def _fetch_fng_raw():
    async with httpx.AsyncClient(timeout=12.0) as client:
        res = await client.get(ALTERNATIVE_FNG_URL, params={"limit": 1},
                               headers={"accept": "application/json"})
        res.raise_for_status()
        return res.json()

async def fetch_fear_greed():
    return await cache.get_or_fetch(key="fng", fetch_fn=_fetch_fng_raw, ttl_seconds=FNG_TTL)