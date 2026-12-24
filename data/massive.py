"""python data/massive.py DIR -> build/real.jsonl (training) and build/real-test.tsv (exam)

Maps part of Amazon's MASSIVE 1.1 (CC BY 4.0) onto Luxe Nano's intents. DIR holds vi-VN.jsonl and en-US.jsonl from
https://github.com/alexa/massive. Its slots do not match ours, so only the weather sentences keep span labels.
Intents whose meaning differs from ours (ordering food, sending email, lists) are left out rather than guessed.
"""
import json, re, sys

SAME = {"weather_query": "get_weather", "calendar_query": "list_tasks", "calendar_set": "create_task", "calendar_remove": "delete_task", "play_music": "play_music"}
NONE = {"audio_volume_up", "audio_volume_down", "datetime_query", "datetime_convert", "email_query", "email_querycontact", "general_joke", "iot_cleaning", "iot_coffee", "iot_hue_lightchange",
        "iot_hue_lightdim", "iot_hue_lightoff", "iot_hue_lightup", "iot_wemo_off", "iot_wemo_on", "music_query", "news_query", "qa_definition", "qa_factoid", "qa_maths", "transport_traffic", "recommendation_movies", "social_query"}
SLOT = {"date": "W", "time": "W", "timeofday": "W", "place_name": "P"}


def convert(row):
    intent = SAME.get(row["intent"]) or ("none" if row["intent"] in NONE else None)
    if not intent: return None
    segs = []
    for m in re.finditer(r"\[(\w+) : ([^\]]+)\]|([^\[]+)", row["annot_utt"]):
        segs.append([m[2], SLOT.get(m[1])] if m[1] else [m[3], None])
    if intent == "get_weather":  # "[lúc 5 giờ] [ngày mai]" is one time for us
        joined = []
        for s, l in segs:
            if l and len(joined) > 1 and joined[-1][0] == " " and joined[-2][1] == l: joined.pop(); joined[-1][0] += " " + s
            else: joined.append([s, l])
        segs = joined
    else: segs = [["".join(s for s, _ in segs), None]]
    return {"intent": intent, "segs": segs, "spans": intent in ("get_weather", "none"), "lang": row["locale"][:2]}


if __name__ == "__main__":
    train, test = [], []
    for name in ("vi-VN", "en-US"):
        for line in open(f"{sys.argv[1]}/{name}.jsonl"):
            row = json.loads(line)
            out = convert(row)
            if not out or len(row["utt"].split()) > 30: continue
            if row["partition"] == "test":
                if name == "vi-VN": test.append(f"{out['intent']}\t\t{row['utt']}")
            else: train.append(out)
    with open("build/real.jsonl", "w") as f: f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in train)
    open("build/real-test.tsv", "w").write("\n".join(test) + "\n")
    print("train", len(train), "test", len(test))
