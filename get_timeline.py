# scripts/01_get_timelines.py
import os, json, time, pathlib, pandas as pd
from dotenv import load_dotenv
from riotwatcher import LolWatcher, ApiError
import backoff, tqdm, asyncio, aiohttp, async_timeout

REGION_ROUTE   = "americas"
RAW_DIR = pathlib.Path(r"C:\...\raw")
RAW_DIR.mkdir(exist_ok=True)
RATE_QPS       = 5 

load_dotenv(r"C:\...\.env")
API_KEY = os.getenv("RIOT_API_KEY"); assert API_KEY
lol = LolWatcher(API_KEY)
match_ids = pd.read_csv(r"C:\...\match_ids.csv")["match_id"].unique().tolist()

@backoff.on_exception(backoff.expo, ApiError, max_tries=5,
                      giveup=lambda e: e.response.status_code not in (429, 503))
def fetch_sync(mid):
    tl  = lol.match.timeline_by_match(REGION_ROUTE, mid)
    g   = lol.match.by_id(REGION_ROUTE, mid)
    return {"timeline": tl, "match": g}

semaphore = asyncio.Semaphore(RATE_QPS)

async def fetch_async(mid, loop):
    fn = RAW_DIR / f"{mid}.json"
    if fn.exists(): return
    async with semaphore:
        try:
            data = await loop.run_in_executor(None, fetch_sync, mid)
            fn.write_text(json.dumps(data))
        except Exception as e:
            print("skip", mid, e)

async def runner():
    loop = asyncio.get_event_loop()
    tasks = [fetch_async(mid, loop) for mid in match_ids]
    for _ in tqdm.tqdm(asyncio.as_completed(tasks), total=len(tasks),
                       desc="download"):
        await _

if __name__ == "__main__":
    asyncio.run(runner())
    print("timelines saved to raw/")
