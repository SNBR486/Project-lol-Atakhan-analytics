# get_matches.py
import os, time
from dotenv import load_dotenv
from riotwatcher import LolWatcher, ApiError
import backoff, pandas as pd
from tqdm import tqdm
from dotenv import load_dotenv


#API Key
load_dotenv(r"C:\...\.env")
API_KEY = os.getenv("RIOT_API_KEY")
if not API_KEY:
    raise RuntimeError(".env file not found or API_KEY not set")

lol = LolWatcher(API_KEY)

REGION_LOR        = "na1"         # region
REGION_ROUTING    = "americas"    # match/v5

PATCH_START_EPOCH = 1752710400    # 2025-07-16 00:00:00 UTC
PATCH_END_EPOCH   = 1753833600    # 2025-07-30 00:00:00 UTC

OUT_CSV           = "match_ids.csv"

MAX_PLAYER        = 600
MATCHES_PER_PUUID = 100           # match-v5

#package
@backoff.on_exception(backoff.expo, ApiError, max_tries=5,
                      giveup=lambda e: e.response.status_code not in (429, 503))
def safe(fn, *a, **kw): 
    return fn(*a, **kw)

#PUUID
def fetch_league_puuids(queue="RANKED_SOLO_5x5"):
    puuids = []
    for tier in ["challenger", "grandmaster"]:
        league = safe(getattr(lol.league, f"{tier}_by_queue"), REGION_LOR, queue)
        puuids += [e.get("puuid") for e in league.get("entries", []) if e.get("puuid")]
    puuids = list(dict.fromkeys(puuids))[:MAX_PLAYER]
    print(f" {len(puuids)}  PUUID")
    return puuids

#matchId
def fetch_match_ids(puuid):
    return safe(
        lol.match.matchlist_by_puuid,
        REGION_ROUTING, puuid,
        start_time=PATCH_START_EPOCH,
        end_time=PATCH_END_EPOCH,
        count=MATCHES_PER_PUUID,
        type="ranked"
    )

def main():
    puuids, rows = fetch_league_puuids(), []
    for p in tqdm(puuids, desc="PUUID → matches"):
        try:
            for mid in fetch_match_ids(p):
                rows.append({"puuid": p, "match_id": mid})
        except ApiError as e:
            print(f"skip {p}: {e}")
        time.sleep(0.2)

    new_df = pd.DataFrame(rows).drop_duplicates(subset=["match_id"])

    # rewrite or append
    if os.path.exists(OUT_CSV):
        old_df = pd.read_csv(OUT_CSV)
        all_df = (pd.concat([old_df, new_df], ignore_index=True)
                    .drop_duplicates(subset=["match_id"]))
    else:
        all_df = new_df

    all_df.to_csv(OUT_CSV, index=False)
    print(f" {len(all_df)} matches → {OUT_CSV}（new added {len(new_df)}）")

if __name__ == "__main__":
    main()
