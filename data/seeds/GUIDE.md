# Seed sentences

Hand-varied example commands for Luxe Nano. `generate.py` uses each one as it is and as a pattern: the marked words are swapped for others with the same label.

Line format: `INTENT<TAB>FLAGS<TAB>TEXT`, spans marked inline as `[X:words]`, several flags separated by a space, empty FLAGS allowed (keep both tabs).

Rules
- Punctuation, politeness, pronouns ("giùm chị", "nha má", "hộ cái") and command words stay OUTSIDE spans.
- `create_task`: T title (verb phrase or noun; without date, reminder or politeness words), W date/time words with their lead-in ("lúc 9h", "trước thứ 6", "chiều mai"), B how long before to remind ("trước 15 phút"). Several tasks: several T/W. Flags: m asks to be reminded; p=high, p=low, p=medium only if said; r=daily, r=weekly, r=monthly ("mỗi ngày", "hàng tuần" stay unmarked).
- `set_reminder`: a reminder on something named as an existing task: K, W (W keeps its lead-in word, "lúc 5h", "vào 6h").
- `update_task`: K, W new date; flags p=..., s=in_progress, s=todo. `complete_task`: K. `delete_task`: K, W only when a date identifies it.
- `list_tasks`: asks about their own tasks or schedule: optional W, optional K (the task asked about).
- `break_down`: K, S for each step listed.
- `start_focus`: optional D duration, K what they work on (the thing itself, without "làm").
- `pause_focus`, `resume_focus`, `stop_focus`: no spans. `set_timer`: D, optional T what it is for.
- `add_note`: C the whole content. `find_note`: optional Q topic. `add_mantra`: C. `add_quote`: C including quotation marks and the author.
- `open_site`: Q site or page name only. `search_web`: Q search words only.
- `play_music`: optional Q genre, artist, song or playlist, without "nhạc" before a genre and without the purpose ("để học", "cho ba nghe"). `stop_music`: no spans.
- `get_weather`: optional W, P place. `change_background`: optional Q what the picture shows. `set_theme`: flag t=dark or t=light, no spans.
- `small_talk`: greetings, thanks, praise, ok, goodbye. `none`: anything the app cannot act on. No spans.
