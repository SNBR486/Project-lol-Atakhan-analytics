# scripts/02_build_events.py
import json, glob, pathlib, pandas as pd

RAW_DIR  = pathlib.Path(r"C:\...\raw")
OUT_PARQ = r"C:\...\out_parq.csv"

DEDUP_KEYS = ["match_id", "event", "minute", "team"]

def _iter_event_rows():
    files = list(glob.glob(str(RAW_DIR / "*.json")))
    for fp in files:
        fn = pathlib.Path(fp)
        #load JSON
        try:
            text = fn.read_text(encoding="utf-8")
            if len(text) < 200:
                continue
            data = json.loads(text)
            tl_frames = data["timeline"]["info"]["frames"]
            match     = data["match"]["info"]
        except Exception:
            continue

        # win 100, lose 200
        win_team = 100 if match.get("teams", [{}])[0].get("win") else 200

        #patch
        gv = str(match.get("gameVersion", ""))
        parts = gv.split(".")
        patch = ".".join(parts[:2]) if len(parts) >= 2 else gv

        for f in tl_frames:
            ts_ms = f.get("timestamp", 0)
            pf    = f.get("participantFrames", {})
            try:
                gold_A = sum(pf[str(i)]["totalGold"] for i in range(1, 6))
                gold_B = sum(pf[str(i)]["totalGold"] for i in range(6, 11))
                xp_A   = sum(pf[str(i)]["xp"]        for i in range(1, 6))
                xp_B   = sum(pf[str(i)]["xp"]        for i in range(6, 11))
            except Exception:
                continue

            minute = ts_ms / 60000.0
            events = f.get("events", [])
            for ev in events:
                etype = ev.get("type", "")
                if etype == "ELITE_MONSTER_KILL" and ev.get("monsterType") == "ATAKHAN":
                    yield {
                        "match_id": match.get("gameId"),
                        "patch":    patch,
                        "minute":   minute,
                        "event":    "ATAKHAN",
                        "team":     ev.get("killerTeamId"),
                        "gold_diff": gold_A - gold_B,
                        "xp_diff":   xp_A - xp_B,
                        "winner":    win_team,
                    }

                elif etype == "BUILDING_KILL" and ev.get("buildingType") == "TOWER_BUILDING":
                    lane  = ev.get("laneType", "")
                    tower = ev.get("towerType", "")
                    yield {
                        "match_id": match.get("gameId"),
                        "patch":    patch,
                        "minute":   minute,
                        "event":    f"{tower}_{lane}",
                        "team":     ev.get("teamId"),
                        "gold_diff": gold_A - gold_B,
                        "xp_diff":   xp_A - xp_B,
                        "winner":    win_team,
                    }

def main():
    # ADDON
    new_rows = list(_iter_event_rows())
    new_df = pd.DataFrame(new_rows)
    if new_df.empty:
        print("JSONs are empty, nothing to do.")
        return

    #REWRITE OR APPEND
    out_path = pathlib.Path(OUT_PARQ)
    if out_path.exists():
        old_df = pd.read_csv(out_path) if not OUT_PARQ.endswith(".parquet") else pd.read_parquet(out_path)
        all_df = pd.concat([old_df, new_df], ignore_index=True)
        if DEDUP_KEYS:
            all_df = all_df.drop_duplicates(subset=DEDUP_KEYS)
        else:
            all_df = all_df.drop_duplicates()
    else:
        all_df = new_df.drop_duplicates(subset=DEDUP_KEYS) if DEDUP_KEYS else new_df.drop_duplicates()

    if OUT_PARQ.endswith(".parquet"):
        all_df.to_parquet(OUT_PARQ, index=False)
    else:
        all_df.to_csv(OUT_PARQ, index=False)

    print(f"✅ add {len(new_df):,} lines；all {len(all_df):,} lines → {OUT_PARQ}")

if __name__ == "__main__":
    main()
