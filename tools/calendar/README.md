# Calendar: service instructions in every language

Azbyka publishes the detailed instructions (Богослужебные указания) one to two months ahead:
`https://azbyka.ru/bogosluzhebnye-ukazaniya?date=YYYY-MM-DD`; a day without them says «отсутствуют». Checked 27 Dec 2026: last day is 13 Jan 2027.

To add newly published days
1. Write the day's `rubric` (`combineNote` and `sections[].paras[]`) in our own words in Russian and English, in the style of the days already there, and add it to `calendar-data/YYYY-MM.js`. Fetch Azbyka slowly: it answers 403 to fast requests.
2. Copy this folder to `/tmp/calendar-work`, and put all days in `cal.json` there. `sents.py` lists the English sentences that have no translation; `dsl.py` splits the telegraphic ones into phrases; `plan.py` writes the numbered lists (E people, T phrases, F full sentences, Q hymn openings).
3. `phrases/<lang>.txt` holds the translations in the same order (17 languages; `%` = person, `#` = number, `§` and `[n]` = hymn opening). New phrases go at the end of each list. `chk.py <lang>` checks the counts and placeholders, `compose.py <lang> <paragraph numbers>` shows the result.
4. Traditional Chinese (`zh-hant`) is converted from `zh` with OpenCC `s2twp` and stored next to it for every field.
5. Raise `CAL_DATA_VER` in `calendar.html`; run `tools/parishes/build_parishes.py` for the short calendar on parish pages; run `caltest.py`: it opens eight days in all 20 languages and reports any text left in English.

`books.py` puts the Bible book names and saints' dates into `calendar.html` (`BOOK_T`, `refTr`, `yrTr`, `zachTr`).
