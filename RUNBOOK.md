> **From Dec 24, 2026 the page has a new look and a new way of working. Follow `studio/RUNBOOK.md`.**
> Everything below describes the old two-reels-a-day system (Sep to Dec 2026). It is kept for reference and is no longer run.

# The Gilded Ticker — daily runbook

Two Reels go out on Instagram **@thegildedticker** every day, through Metricool. The run starts at **05:35 CT**.

## Reels only, new times, a shorter finance Reel (from 21 Nov 2026)
On 20 Nov 2026 the owner asked: "can you make only reels, make the changes necessary to help the account", then
approved the plan ("can you do it now with my approval"). The scheduled task's prompt was rewritten that day. It
says that **where the prompt and this file differ, the prompt wins**. This file was brought into line on 21 Nov.

| Time (America/Chicago) | Post | Built by |
|---|---|---|
| 09:40 | **Ten on the Tape** — a 25–40 s finance Reel: the 3–5 stocks with the biggest news-driven moves | `pipeline/tape_reel.py` (short format) |
| 11:40 | **Geopolitics Reel** — 45–60 s map explainer ending in a one-word question | `pipeline/reel.py` |

- **Finance Reel.** Scene 1 (2.4 s): the single biggest move as a giant number with its ticker and the reason,
  all readable in the very first frame. Then one scene per stock: ticker badge, % move, one-line reason and the
  2-month candlestick chart in a gold frame, then two facts worked out from the spec (volume against normal,
  distance from the 52-week high). Last scene: the question card ("Which one are you watching?"). Put 3, 4 or 5
  stocks in the spec and `tape_reel.py` builds this format (26–34 s). Ten stocks still gives the old 36-second one.
- **Geopolitics Reel.** As described in step 5. Hook rule: the first 2 seconds must show the conflict and one
  hard number on screen, so put the number in scene 1's headline ("3 MISSILES AT RIYADH. …").
- **Late runs.** Never schedule a time that has passed: schedule that Reel 20 minutes from now and the other at
  least 60 minutes after it.
- **No carousels, no feed posts.** `pipeline/tape.py` (the old 10-slide carousel) stays in the repository; use
  it only if the owner asks for it again.

Why (Metricool's numbers, as the task prompt gives them): Reels reach 10–40x more people than the carousels did
(best Reel 909 views, carousels 9–22). The audience is most active 9 AM–noon Central, peak about 10 AM. The Reel
with the lowest skip rate ("Russia's oil, hit from two sides") opened on a clear conflict with a number on screen.


## Discovery: hashtags, keywords and on-screen text (owner's request, 22 Nov 2026)
Instagram caps posts and Reels at 5 hashtags (caption and comments together) and ranks mostly on caption keywords,
on-screen text and the video. So every caption follows these rules (`pipeline/check.py` enforces the starred ones):
- *Exactly 5 hashtags, last line. The first is always `#thegildedticker`.
- *At most one broad tag (#stocks, #stockmarket, #investing, #trading, #finance, #news). The others are specific:
  the company or sector (#nvidia, #chipstocks, #oilprices), the country or theme (#saudiarabia, #tariffs), and a
  niche community tag (#stockmarketnews, #marketnews, #geopoliticsnews, #macroeconomics).
- Never trending or unrelated tags (#fyp, #viral, #explore, #reels): Instagram says they hurt reach.
- *The caption's first line holds searchable words people type: the company name and ticker, and a plain topic
  phrase ("stock market news", "oil prices", "Saudi Arabia"). Keep the hook; add the words to it.
- The Reel's opening title card uses the same key words as the first line (Instagram reads on-screen text).
- Do not delete and repost a Reel to change its tags: edit the caption in the Instagram app instead.

### Posting budget: the limit is real, and the owner has a choice to make (asked 21 Nov, asked again 26 Nov)
Metricool's **Free plan publishes 20 posts a calendar month**. Its help centre ("Main differences between Free and
paid plans", read on 26 Nov 2026) says: "Up to 20 posts per month in the planner"; "The counter includes only posts
that are actually published, not scheduled ones"; "You can schedule more than 20 posts, but only 20 will be
published during that month"; "Drafts are not counted until they are published"; "The limit resets on the 1st of
each month". So Metricool accepts a 21st post without any warning and then fails it at its publishing time.
The owner chose to stay on the Free plan on 18 Nov, and `pipeline/budget.py` was written then to ration posts (one
Reel on most days) so the account would not go quiet at the end of the month. The task prompt of 20 Nov asks for
both Reels every day ("create exactly these two Reels") and does not mention the limit.
- **21–24 Nov:** both Reels went out every day, because the owner had not answered. The 24 Nov Reels were the 19th
  and 20th posts *published* in November.
- **25 Nov: both Reels failed.** Metricool had accepted them (PENDING, no warning). At 09:40 and 11:40 it did not
  publish them: status ERROR, "You have reached your Metricool account limit." (seen on 26 Nov).
- **The mistake to avoid.** The runs of 24 and 25 Nov counted everything `getScheduledPosts` returned, and that
  includes a carousel draft of 12 Nov that was never published. So the 24 Nov Reels were called the 20th and 21st
  posts, and the 25 Nov run concluded that "posts beyond the 20th do publish" and told the owner that two a day
  could continue. That was wrong. Count what is PUBLISHED (step 0). A post that is PENDING on the morning it was
  created proves nothing: look at its status after its time has passed.
- **26 Nov:** 20 published, so nothing was built and nothing was scheduled. The report told the owner that the
  25 Nov Reels did not go out, corrected the 25 Nov report, and asked him to choose (below). The project's
  reference page (`claude/gilded-ticker-daily-format.md`, "The monthly post limit") **still carries the wrong
  25 Nov text** ("the limit turned out not to stop posts"): the unattended run was not permitted to rewrite it.
  Do not try again from a scheduled run. The corrected section is in `log/2026-11-26.json`
  (`reference_page_fix_proposed`) for a chat where the owner can approve it. Until then trust this file.
- **Rest of November (27–30 Nov):** in step 0, if 20 of the month's posts are PUBLISHED, **build nothing and
  schedule nothing**. Send a two-line report ("Nothing scheduled: Metricool's 20 posts for November are used.
  Posting resumes on 1 December unless you upgrade."). Do not create a post to test the limit: that is retrying a
  plan error, which the prompt forbids. Two things lift this rule: the owner says he has upgraded (his answer will
  be written below or in the task prompt), or a post dated after the 20th published one shows PUBLISHED. Then post
  both Reels and run `budget.py` with `--cap 0`.
- **From 1 December, until the owner answers:** the task prompt is the newer instruction and says it wins, so
  follow it: both Reels, every day. That uses December's 20 posts on 10 December, and nothing can go out from 11 to
  31 December. Say so in every report ("x of 20 published; at two a day the last one goes out on <date>"). When
  20 are PUBLISHED, stop as above. If one of yesterday's posts shows ERROR, report its `detailedStatus` word for
  word. If a `createScheduledPost` call is refused with a plan or limit error: no retry, no workaround, report its
  exact message; if that happens on the first Reel, do not create the second.
- **2 Dec: the allowance did reset.** Both 1 Dec Reels show PUBLISHED with Instagram links, so December started
  at 0 of 20 as the help centre says. Keep counting N every morning (step 0): at two a day the 20th post goes out
  on 10 December.
- **8 Dec: 14 used.** Thirteen posts show PUBLISHED. The 7 Dec finance Reel shows ERROR with "The Instagram post
  was published with some warnings: Could not post the first comment.": it went out, without its first comment
  and with no Instagram link in the answer, so it counts. The 8 Dec Reels are the 15th and 16th.
- **9 Dec: 16 used.** Both 8 Dec Reels show PUBLISHED. The 9 Dec Reels are the 17th and 18th, so the 10 Dec Reels
  are the 19th and 20th. From 11 Dec step 0 will find 20 published: build nothing, send the two-line report, and do
  not create a post to test the limit (see "Rest of November" above; the same rule holds for December).
- **10 Dec: 18 used, and today's two make 20.** Both 9 Dec Reels show PUBLISHED. The 10 Dec Reels (finance id
  462289200, geopolitics id 462289618) went in as PENDING with no warning. On 11 Dec count first: if both show
  PUBLISHED, N = 20. Build nothing, schedule nothing and send the two-line report ("Nothing scheduled: Metricool's
  20 posts for December are used. Posting resumes on 1 January unless you upgrade."). If one shows ERROR, report
  its `detailedStatus` word for word. The rule lifts only if the owner says he has upgraded (his answer will be
  written here or in the task prompt) or a post dated after the 20th published one shows PUBLISHED.
- **11 Dec: 20 used, nothing built.** Both 10 Dec Reels show PUBLISHED with Instagram links, so December's list
  holds 20 posts that went out (19 PUBLISHED and the 7 Dec finance Reel with its first-comment warning), no draft
  and nothing PENDING. Metricool's help page was read again that morning (last changed 24 Nov): the Free plan's
  20 a month, counted when published and reset on the 1st, is unchanged, and the pricing page still lists Starter
  "From $20/month" and "From $25/month" with no monthly post cap. No answer from the owner was found. The report
  told him once in full: nothing until 1 January, that a run cannot see his plan so he has to say when he
  upgrades, and that January's 20 run out on the 10th at two a day unless he asks for one a day.
- **12 to 31 Dec: step 0 only.** Count. If it is still 20 and he has not answered: build nothing, schedule
  nothing, create no test post and send the two-line report. No market wraps, no Robinhood calls, no searches
  (Metricool's pages were re-read on 11 Dec; that need not be repeated every day). Write the day's short log.
- **23 Dec: still 20, and a gap in `log/`.** The branch has no log and no commit for 18 to 22 Dec; the 23 Dec run
  could not tell whether those runs started. It changes nothing: Metricool's list is the record of what went out,
  and it shows no post of any kind dated after 10 Dec. The help page was read again that morning (last changed
  24 Nov: still 20 a month on the Free plan, counted when published, reset on the 1st). When `log/` has a gap,
  say so once in the report and carry on from Metricool's list.
- **1 January 2027** is the first day of January's allowance and a market holiday (a Friday). Count January's
  posts (expect none). With no answer from the owner the rule "From 1 December" applies again: both Reels, the
  finance one a daily edition for Thursday 31 Dec with its closes taken as step 3's "A market holiday morning
  works like a weekend" says. On 2 January look at the 1 January Reels first: PUBLISHED means the allowance reset.
- **The owner's choice** (put to him in the 26 Nov report; when he answers, write his answer here, delete the
  bullets above and act on it):
  1. Upgrade Metricool. Its pricing page (26 Nov) lists the Starter plan with unlimited scheduling, "From
     $20/month" billed yearly or "From $25/month" billed monthly. Then: two Reels a day all month, `--cap 0`.
  2. Stay on Free and ration: `budget.py` and the swap rule in step 0 decide (about one Reel a day, all month).
  3. Stay on Free with two a day until the 20 are used (about the 10th), then nothing until the next month.

Earlier decisions that still hold (18 Nov 2026, from Metricool's numbers for this account):
- 46–60% of viewers swiped away in the first 3 seconds and the average watch was 5–12 s. The best Reel
  (21 Sep, 747 reached, 12.3 s average watch) had the lowest skip rate. **The first second decides everything.**
- He asked for posts that look "way less like AI". Both renderers add film grain, a vignette, a handle bug and
  sound effects on every cut, pin and number (`pipeline/finish.py`); the voice guide below is for the words.

The owner can delete or edit anything in Metricool before it goes out ("publish automatically, with a preview").

## Rules that are not negotiable

1. **Every number and claim comes from something you read during this run.** Prices come from Robinhood.
   News comes from named outlets; prefer two independent sources for the key claim of each card or scene.
   If you cannot source it today, leave it out. Never fill a gap from memory.
2. **Prices are official regular-session closes** (`get_equity_quotes` → `close.price`, and check
   `close.date`). Never use a late-night `last_trade_price`. The % move is computed by the code from the spec.
3. **A headline number must match the chart under it.** (A futures source once said oil was down 24% while
   the BNO chart on screen showed 18%; the Reel had to be fixed. Use the number the viewer can see.)
   Say "briefly" when something only touched a level during the day.
4. **Politics: neutral.** Say who said what ("Trump told CNN…", "Tehran says…"). When one side's view is
   quoted, give the other side's answer too. No opinion, no prediction, no loaded adjectives. An election
   call names who projected it. Run more than one search on a contested story. Don't tie a market move to an
   event that happened after it (on 16 Nov Taiwan fell 6% *before* the US chip rule was issued).
5. **People:** maps, charts and type only. No photos or drawings of real people. When a story is about a
   named person, state only what the company, a court or a major outlet has stated, in market terms.
6. **Your own words.** No copied sentences. At most a few quoted words from a speaker, attributed.
7. **Git:** push only to `gilded-ticker` (code, specs, log) and `gilded-ticker-media-YYYY-MM` (media).
   Plain pushes only: no force-push, no branch deletion, never touch `main` or anything else in the repo.
8. **Metricool:** brand `thegildedticker`, blogId `7018528`, Instagram only, timezone `America/Chicago`. Create
   exactly the two Reels above and nothing else. If a call fails with a plan or limit error, do not retry and do
   not work around it: report its exact message and stop. A media error may be retried once.
9. If anything needed for a post cannot be verified or built, **skip that post** and say so in the report.
   A missed post is fine. A wrong post is not.
10. **Be economical.** This run shares the owner's usage allowance with his other tasks; on 17 Nov the 03:05
    run failed at once with "usage limit reached". Build only today's post(s). Do the research once, render
    with `--preview` until the layout is clean, then do one full render. Do not loop on cosmetic tweaks.

## Market calendar (NYSE)
Closed: Thu 26 Nov 2026, Fri 25 Dec 2026, Fri 1 Jan 2027, Mon 18 Jan, Mon 15 Feb, Fri 26 Mar (Good Friday),
Mon 31 May, Fri 18 Jun, Mon 5 Jul, Mon 6 Sep, Thu 25 Nov, Fri 24 Dec 2027. Early close (1 PM ET / noon CT):
Fri 27 Nov 2026, Thu 24 Dec 2026, Fri 26 Nov 2027. Veterans Day is a normal trading day. Always confirm
with `close.date` on SPY.

## Step by step

### 0. Set up and decide what to post (about 5 minutes)
- `mcp__claude_ai__current_time` (or `TZ=America/Chicago date`) → today's date **D** in America/Chicago.
- Attach and clone: `add_repo(owner="altemosematthew-jpg", repo="nomad-privacy", access="push")`, then
  `git clone --depth 1 --branch gilded-ticker https://github.com/altemosematthew-jpg/nomad-privacy gt`
  and `cd gt`. Read this file and `log/` (the last 7 days: which stocks, Reel topics and Reel types went out).
- Tools on the machine: `python3 -c "import PIL, numpy" && ffmpeg -version | head -1`.
  If Python packages are missing: `pip install -q --break-system-packages -r pipeline/requirements.txt`.
  If ffmpeg is missing and cannot be installed, post nothing and say so.
- Load tools with ToolSearch: Metricool (`getScheduledPosts`, `createScheduledPost`), Robinhood
  (`get_equity_quotes`, `get_equity_historicals`, `get_equity_fundamentals`, `get_earnings_calendar`,
  `get_index_quotes`).
- **Count this month's posts:** `getScheduledPosts(brandId="7018528", fromDate="<first of month>T00:00:00-06:00",
  toDate="<last of month>T23:59:59-06:00", timezone="America/Chicago")` (use -05:00 while daylight saving time is
  on). The answer is large and the harness saves it to a file: read each post's `providers[0].status`,
  `providers[0].detailedStatus` and `draft` with a few lines of Python. **N** = the posts with status PUBLISHED
  plus the posts that are PENDING and not drafts (they use the allowance when they go out). Drafts and posts with
  status ERROR do not count: Metricool counts only what it publishes. One ERROR does count (seen 8 Dec): a
  `detailedStatus` of "The Instagram post was published with some warnings: Could not post the first comment."
  means the Reel went out without its first comment, so read the words, not only the status. Then `python3 pipeline/budget.py D --used N`
  → `remaining` and `weekdays_left` for the report (see "Posting budget" at the top for what its `post` list means
  now). **If a post shows ERROR, report its `detailedStatus` word for word.** If N is 20 or more on the Free plan,
  the month's posts are used: build nothing, report and stop, as "Posting budget" at the top says.
- **Already done?** From the same list, if today's finance Reel (text starting "Ten on the Tape |") or today's
  geopolitics Reel is already there, drop it from today's list. More than one session can work on a day. If both
  are there, report that and stop.
- **Swapping the type** (only if the owner chooses to ration again and one Reel is allowed): post the other Reel instead of `default` when its story
  is clearly bigger today, e.g. a mega-cap's earnings reaction or a market-wide crash (finance), or a war,
  summit, sanctions or election abroad moving oil, gold or currencies (geopolitics). Never post the same type
  three days in a row (check `log/`). Say in the log why you swapped.

### 1. Which edition of Ten on the Tape
**S** = the last completed US trading day before D. On Tuesday to Friday mornings `close.date` on a
`get_equity_quotes` for SPY is S. **On Saturday and Sunday it is still Thursday** (see "Weekend closes" in step 3).

| D is… | Edition | Spec fields |
|---|---|---|
| Tue–Sat (S was yesterday) | **Daily**: the 3–5 stocks with the biggest news-driven moves on S | defaults |
| Sunday | **Week**: the 3–5 biggest news-driven movers of the week (see "Week edition" below) | `move_label: "This week"`, `move_bars`: sessions that week (usually 5) |
| Monday | **Watch**: 3–5 stocks with earnings or big events this week (`get_earnings_calendar`) | `move_label: "Last week"`, `move_bars`: 5 |
| Day after a market holiday | Treat like Monday (Watch) or Sunday (Week), whichever is truer. Never repeat the last tape's stocks. | |

**Week edition (first made 22 Nov 2026; `specs/2026-11-22-tape.json` is the example).**
- Candidates: every stock from the week's daily tapes, the week's earnings (`get_earnings_calendar` with
  `filter="high_market_cap"`) and the big index names. One `get_equity_historicals` call (up to 75 symbols, about
  two weeks of daily bars) gives every Friday-to-Friday move at once. Pick one stock per story.
- With `move_bars` above 1, `tape_reel.py` writes "WEEK TO FRIDAY 20 NOV" in the header, measures volume as the
  week's average against normal, shows "hit a 52-week low" if any session that week touched it, and labels the
  last card "THE WHOLE MARKET, THIS WEEK". Put the week's index closes in `indices` (previous Friday as `prev_close`).
- The single biggest weekly move opens the Reel, so every stock still needs a reason read that morning, and the
  caption says "Moves are for the week, up to Friday D Month closing prices."

**Watch edition (first made in the short format on 23 Nov 2026; `specs/2026-11-23-tape.json` is the example).**
- Candidates: `get_earnings_calendar(start_date=D, days=5, filter="high_market_cap")`, checked against a published
  calendar (StockTitan's "Earnings Calendar for the Week of …" gives day, session and call time). One
  `get_equity_historicals` call for about 20 of them gives every Friday-to-Friday move. Pick five names people know.
- Each card's headline says when the company reports ("Reports Tuesday after the close"). It must fit one line
  if it can: "Reports Wednesday before the open" wraps and leaves one word alone, "Reports Wednesday morning" fits.
- The biggest of last week's five moves opens the Reel. Its hook gives the sourced reason for the fall and the
  report day ("FELL WITH AI STOCKS.\n[EARNINGS ON TUESDAY]"); the sub gives one fact, such as the company's own forecast.
- Analyst estimates differed widely between outlets on 23 Nov (and from Robinhood's), so keep them off the screen
  unless two sources agree. The company's own guidance is safer.
- The caption says "Moves are for last week, up to Friday D Month closing prices."

### 2. Find the three to five (daily edition)
Steps 2–4 were written for ten stocks. The method is the same for three to five: collect many candidates, check
every move yourself, keep the biggest moves that have a real, sourced reason. The single biggest of them opens the
Reel, so its reason has to be the best-sourced one.
- Read two or three market wraps for S (CappNotes' Closing Look, StockTitan's daily live blog, Motley Fool's
  "Stock Market Today", CNBC, Reuters, Yahoo Finance) and collect 20+ candidates with reasons. The Robinhood
  scanner's "% change" includes after-hours trading, so overnight it shows the wrong day: use it only during
  market hours. Check article dates: search results often surface the same headline from an earlier year.
- For each candidate: official close and previous close from Robinhood. Compute the move yourself and drop
  anything that does not match the reports (articles sometimes mix up days, or use a last trade, not the close).
- Pick three to five with a real, sourced reason. Mix winners and losers. Prefer names people know and companies
  worth $1B+. Skip stocks under about $3. Do not feature Anthropic-related stories just because they exist.
  Do not repeat a stock from the last 3 days unless there is genuinely new news.
- **Order = editorial**: the story most people will care about first, then by size and fame.

### 3. Data for the ten
- `get_equity_historicals(symbols=[the ten], start_time = about 95 calendar days before S, end_time = S+1 00:00Z, interval="day")`
  (two calls of five if the result is too large). The harness saves big results under the session's
  `tool-results/` folder: copy them into `work/` and pass them to `mkspec.py`.
- Check that every symbol has a real (not `interpolated`) bar for S. **Gotcha:** overnight, some symbols return
  no bar or an `interpolated: true` bar for S. For those, put `"session": [open, high, low, volume]` from
  `get_equity_fundamentals(bounds="regular")` in stories.json (check `market_date == S`). If you cannot get
  either, drop that stock and pick another. Do not build candles from hourly bars (incomplete).
- `get_equity_fundamentals` also gives `average_volume_30_days`, `high_52_weeks`, `low_52_weeks`. The short Reel
  needs all three for every stock (it turns them into the two facts under the chart).
- **Weekend closes.** On Saturday and Sunday `get_equity_quotes` still returns `close.date` = Thursday, because
  the quote only rolls to the next session on Sunday evening. Friday's official close is then the `close_price`
  of Friday's daily bar from `get_equity_historicals`. Use it only after three checks, and say so in the log:
  the bar is not `interpolated` and has volume; the same symbol's Thursday bar equals `close.price` from
  `get_equity_quotes`; and the move you compute matches a published closing move (CappNotes prints two decimals).
  On 21 Nov all thirteen symbols checked this way matched to the cent. `last_trade_price` did not (SPY was $1.10
  away from its close), so never use it. Where a published Friday close can be found (22 Nov): the quote box on any
  Motley Fool article about the stock ("As of 4:00 PM ET 11/20/26"), `fool.com/quote/…` ("Last close" with its
  date), Yahoo Finance's chart page ("At close: November 20 at 4:00:02 PM EST") and news stories that print the
  close. Google Finance, Yahoo's main quote page and Finviz came back stale or blocked; check the date label.
- **A market holiday morning works like a weekend.** On Thanksgiving morning (Thu 26 Nov 2026, market closed)
  `get_equity_quotes` returned `close.date` 2026-11-24 for SPY, QQQ and DIA: Tuesday's close, not Wednesday's,
  because the quote had not rolled to a new session. On such a morning the last session's close is its daily bar,
  after the same three checks. (Seen, not used: no Reel was built that day, see "Posting budget".)
- Index moves for the outro and caption: `get_index_historicals` gives official daily closes for the S&P 500, the
  Nasdaq 100 and the Dow (take the instrument ids from `get_index_quotes(symbols=["SPX","NDX","DJX"])`; DJX is the
  Dow divided by 100). The Nasdaq Composite is not on Robinhood: use the Nasdaq 100 and call it that, or take the
  Composite from CappNotes or Motley Fool. Put them in the spec as
  `"indices": [{"name": "S&P 500", "close": …, "prev_close": …}, …]` so the checker can compare.

### 4. Write and render the finance Reel
- Write `work/stories.json` (format in the docstring of `pipeline/mkspec.py`; `specs/2026-11-17-tape.json` is a
  complete example). Per stock: `headline` ≤ about 28 characters, the way a person would say it ("A $2 billion
  cost cut", "Sales up 49%, forecast cut"); `body` = 2–3 short sentences (they go in the log and help you write
  the caption); `sources` = two outlet names + "Robinhood". Headlines must still be true on the day of posting.
- Hook fields (scene 1, under the giant number of the biggest move; `specs/2026-11-21-tape.json` is an example):
  `"reel_hook": "REUTERS: SEC IS EXAMINING\n[ITS ACCOUNTING]"` — the reason for that move in two short lines of
  capitals with one `[highlight]`, under 8 words, saying who reported it when it is a report. `"reel_sub"`: one
  short plain sentence (it is on screen for 2.4 seconds). Optional `"reel_outro"`
  (default "WHICH ONE ARE\nYOU [WATCHING]?"). The Reel prints `scene 1: $SYM −x.x%` so you can check which stock leads.
- **A move over 80%** stops the render ("check for a split or bad data"). When it is real (1 Dec 2026: Summit
  Therapeutics +92% on trial results), check it three ways: the official close and its date, the daily bars around
  it (no split: the days before sit at the old price and the session bar has heavy volume), and two published
  closing moves. Then write how you checked in that stock's `"big_move_checked"` field in stories.json. Without
  the note the spec is refused. If any of the three checks fails, drop the stock.
- `python3 pipeline/mkspec.py work/stories.json specs/D-tape.json work/<history files>`
- `python3 pipeline/tape_reel.py specs/D-tape.json out/D/finance --preview` (2 seconds). It stops with a clear
  message if a headline does not fit. **Look at** `out/D/finance/_preview.jpg` and `cover.jpg` with the Read
  tool: every ticker, sign, price and headline against your notes. `_first.jpg` is the very first frame: the
  ticker, the number and the reason must all be readable in it. Then render once without `--preview`
  (about 2 minutes).
- Caption → `out/D/finance_caption.txt` (see the voice guide; example in `specs/2026-11-21-finance-caption.txt`):
  ```
  Ten on the Tape | <hook: the biggest move in plain words>

  <one or two plain sentences: what the day was about>

  $NVDA −14.0% the SEC is examining its accounting, Reuters reports
  … (one line per stock, same order as the Reel: $SYM, the move with the real minus sign −, 3–8 words of why)

  Which one are you watching? Comment the ticker.   (the question may vary; it always ends "Comment the ticker.")

  S&P 500 −1.9% · Nasdaq −2.5% · Dow −1.4%
  <Day D Month> closing prices. Sources: …, Robinhood. Not financial advice.

  #thegildedticker #stockmarketnews #<company or sector> #<company or theme> #<niche tag>   (exactly 5, last line; see "Discovery")
  ```

### 5. The geopolitics Reel
- **Topic:** the geopolitical story of the last 24 hours that moves markets (oil, tariffs, sanctions, export
  controls, wars and peace talks, summits, elections abroad). It must be **different** from the last 7 Reels in
  `log/` (a new story, or a clearly new chapter with a new hook and new maps). Run several searches; read the
  reporting from more than one side.
- **Shape (45–55 s, 8–10 scenes of 4–6 s):** hook (≤ 4 s: a surprising, concrete fact in ≤ 8 words, readable in
  the first frame, `"cam": "out"`) → what happened → the market number (chart panel with Robinhood closes: an
  ETF such as BNO, USO, GLD, SMH, a country ETF, or a stock) → why → the other side's answer → the catch →
  what's next → **a one-word question** ("PEACE or PAUSE?", "CLOSED or MOVED?"). One idea per scene, short
  subs (one sentence), something moving every 2–3 seconds (pins, routes, a pull-back, a number).
- **Make it move:** put a scene's map between its text and its panel with `"focus": [70, top, 1010, bottom]`;
  for "two places at once", start close and pull back (`"bbox"` → `"bbox_to"`, `"cam_span": [2.4, 5.4]`);
  keep panel bottoms above y ≈ 1480 (the source line sits at 1500). Mark approximate locations as approximate.
- Storyboard format: the docstring of `pipeline/reel.py`; `specs/2026-11-17-reel.json` is a recent example.
  Map coordinates are [longitude, latitude]; a `bbox` is [west, south, east, north]; `tint` colours whole
  countries by ISO-3 code. Avoid disputed place names; don't tint the two sides of a conflict differently.
- `python3 pipeline/reel.py specs/D-reel.json out/D/reel --preview` prints a **LAYOUT CHECK**. **Fix every `!!`
  line**, then Read `out/D/reel/_preview.jpg` and `cover.jpg` yourself. Then render once without `--preview`.
- Caption → `out/D/reel_caption.txt` (voice guide; example in `specs/2026-11-17-reel-caption-v2.txt`):
  ```
  <the hook as one plain sentence>

  <2–4 short sentences: what happened, who said what (both sides), the market number the chart shows>

  <the question> Comment WORD or WORD.

  Sources: …, Robinhood. Prices to <Day D Mon> close. Not financial advice.

  #thegildedticker #geopolitics #<country or region> #<market: oil, tariffs, gold…> #<niche tag>   (see "Discovery")
  ```
  Under about 1,300 characters. First comment: the question again in one line ("CLOSED or MOVED? One word.").

### 6. Check, host, and get the Metricool requests
```
python3 pipeline/check.py D        # files, formats, captions vs specs, voice; fix every !! and re-run
python3 pipeline/publish.py D --finance-first-comment "<question line>" --first-comment "<question line>" [--trailer "<attribution line>" ...]
```
`publish.py` includes each post whose folder exists (`out/D/finance`, `out/D/reel`), hosts the files on the
month's media branch under content-hash names, waits until every public link answers, and writes
`out/D/metricool_finance.json` and/or `out/D/metricool_reel.json` (09:40 and 11:40 by default).
If your instructions give you lines to end commit messages with, pass each one with `--trailer`.
**Late runs:** never schedule a time that has passed. If 09:40 has passed, schedule the finance Reel 20 minutes
from now (`--finance-time HH:MM`) and the geopolitics Reel at least 60 minutes after it (`--reel-time HH:MM`).
If only 11:40 has passed, schedule the geopolitics Reel 20 minutes from now.

### 7. Schedule in Metricool
**Check again right before you create anything:** call `getScheduledPosts` for D once more just before each
`createScheduledPost`. If that Reel is already there and is not a draft, do not create another one: report it.
Read each JSON file and call `createScheduledPost(blogId=…, date=…, info=…)` with its three fields exactly as
written. Then call `getScheduledPosts` for D and confirm each is there, status PENDING, at the right time.
To correct a post that is already scheduled, use `updateScheduledPost` with the post's `id` and `uuid` from
`getScheduledPosts` and the **full** content (it replaces everything, and the post gets a new `id`); host the
corrected file first (`publish.py` gives it a new name).

### 8. Log and report
- Write `log/D.json`: date, budget line (N used, what `budget.py` said, any swap and why), for each post: type,
  title/hook, tickers with moves (finance) or topic and question (geo), Metricool id, uuid, planner link, time;
  anything skipped and why. Commit it with `specs/D-*` and the captions copied to `specs/D-finance-caption.txt` /
  `specs/D-reel-caption.txt` to `gilded-ticker`, and push.
- Final message (it goes to the owner's phone, under 15 lines): what is scheduled and for when; the finance
  Reel's stocks and moves in one line; the geopolitics Reel's title and one-word question; the two Metricool
  planner links; posts left this month and when they run out; anything skipped or uncertain; if Metricool refused
  a post, its exact message; and a reminder that he can delete or edit either Reel in Metricool before it goes out.

## Voice guide: sound like a person, not a press release
People scroll past anything that reads machine-written. The checker (`check.py`) flags the worst tells.
- **Short.** Captions under about 1,300 characters. Sentences under 20 words. One idea per line.
- **Plain words, specific facts.** "Tyson's profit fell 47%" beats "Tyson navigated a challenging quarter".
- **No template headers** like "What happened:", "Why markets care:", "The catch:" and no bullet lists in the
  geopolitics caption. The finance caption's ten `$SYM` lines are the one list, because people search cashtags.
- **Banned:** "Watch to the end", "Here's why / what / how", "Let's dive in", "delve", "game-changer",
  "buckle up", "stay tuned", "it's not just…", em dashes (—), "!!", rocket and fire emoji.
- **Vary the call to action** day to day ("Drop the ticker.", "Which one surprised you?", "Holding any of these?").
  One question per post, never two.
- **Disclaimers stay short:** "Not financial advice." once, at the end.
- **On screen:** hooks are concrete ("CHINESE FIRMS RENT US AI CHIPS ABROAD"), never teasers ("You won't
  believe…"). Subs are one sentence.

## Things learned the hard way
- Instagram's own buttons cover the right edge of a Reel from about y 1,100 down, and its caption covers the
  bottom from y 1,560. `tape_reel.py` keeps charts left of x 930; keep anything readable above y 1,520.
- Film grain that changes every frame made a 36-second Reel 62 MB (x264 cannot compress noise). `finish.py`
  uses one still grain plate: ~12 MB for the finance Reel, ~27 MB for a 53-second map Reel. Keep files under
  45 MB (the public host and the checker).
- 10 slides is Instagram's limit for carousels posted through any scheduler (old carousel format only).
- JPEG only for images. Videos from this pipeline (H.264, AAC 48 kHz at −14 LUFS, faststart, no edit list)
  are accepted.
- The grid crops Reel covers to the middle of the frame; both renderers keep the cover's text inside it.
- Metricool posts the first comment after the Reel goes live; nothing can pin it. The owner pins it.
- "−58% from 52-week high" can look extreme but is normal after a bad year; it comes straight from Robinhood.
- The public host (raw.githubusercontent.com) caches each link for 5 minutes. Never reuse a file name for
  different content; `publish.py` handles this.
- The workspace cannot reach static.metricool.com; trust the new file id Metricool returns.
- Metricool's Instagram statistics appear some hours after a post goes live, not straight away.
- Trending Instagram audio is not available here. The music is synthesized per day from the seed.
- In `tape_reel.py`'s first and last scenes text is drawn straight onto the frame, and there Pillow ignores a
  text colour's transparency: text is either absent or fully solid, never half faded (boxes and shapes do fade).
  That is why scene 1 can show everything in the first frame. Do not rely on a text fade in those two scenes.
- Reading pages: the session's fetch helper only opens links that a web search returned in this session. A link
  it finds on a page (or a redirect) is refused, and asking again through a new helper is refused too, so search
  for the page instead. Search results mix years: check every page's date before using it.
- A story that is still "reported, not announced" when the Reel is built (25 Nov: new US tariffs on 16 economies):
  put "REPORTS:" in the hook, date every statement that could change ("by early Wednesday"), build the hook on a
  number that stays true whatever is announced (the 16 on the US list since March), and say in the report that the
  official news may land before the Reel goes out. A whole-world map works: `"bbox": [-128, -14, 152, 68]`.
- The layout check does not know land from sea. Before the full render, look at two or three scenes at full size:
  `python3 pipeline/frames.py specs/D-reel.json work/check.jpg 1@3.6 3@5.0` (scene number @ seconds). On 1 Dec the
  label "Oman" sat in the Gulf of Oman until it was moved; a route has to stay on water; a country name that ends
  up beside the text on the cover can be faded there with `"min_y"` on the name.
- A quoted phrase that reached you through a translation or an aggregator (1 Dec: Iran's Guard on the "southern
  route", "unsafe and illegal" in one outlet and "unsafe and unauthorised" in another) goes on screen without
  quotation marks, as "a route it calls unsafe and illegal".
- News that lands after the close has no session move (1 Dec 2026: Berkshire Hathaway said at 6:01 PM ET that
  Warren Buffett had died). It gets no card in the finance Reel: one attributed sentence in the caption's day line,
  and a line in the report so the owner can decide on a post of his own.
- Check that the hook's number belongs to what a rule really covers. On 2 Dec outlets led China's robot export
  rule with humanoids (97% of shipments, Bloomberg), but AP reported that finished humanoids look exempt. The hook
  used the robot-dog share of world sales (nearly 70%, AP) instead.
- A market scene can show a fund that did not react (2 Dec: the US-listed robot fund KOID rose while Unitree fell
  in Shanghai). Then the headline's only number is the fund's own move; the foreign shares go in the sub with their source.
- The session refuses `rm` with a wildcard inside `work/`. Write check frames to a new folder name instead.
- `get_equity_historicals` saves its answer to a file only when it is large. Ask for all the day's symbols in one
  call from about 1 April (about 160 bars each) and it lands in the session's `tool-results/` folder, ready for
  `mkspec.py`, which keeps the last 70 bars.
- A "biggest movers" list mixes sessions. On 3 Dec CNBC's Wednesday list carried C3.ai (−19%), Netskope (+11%),
  Salesforce, Snowflake, Five Below and American Eagle, which all reported after Wednesday's close: their official
  Wednesday closes had barely moved. Work out every move from the official close and the previous daily bar before
  you believe a list, and carry the after-hours names to the next morning's candidates.
- When no outlet prints a stock's closing move, an intraday line still checks the base price: Benzinga's "up 19.97%
  at $7.03" gives Newell's previous close ($5.86). Say in `data_notes` which kind of check each stock had.
- An index that moves less than 0.05% shows as −0.0% on the last card and in the caption (3 Dec: S&P 500 −0.04%).
  The checker wants the two to agree, so leave it.
- Do not pick a geopolitics topic whose decisive event falls between the run and 11:40 (3 Dec: the US and Japanese
  finance chiefs were due to talk about the yen at 08:00 CT). Take a story the morning's news cannot overturn and
  note the other one in the log for the next run.
- A story with a market event before 11:40 can still run if nothing in it can be overturned (4 Dec: the yen, with the
  US jobs report at 07:30 CT and Japan able to step in at any moment). Date every statement, build the hook on numbers
  that are already history (money spent, a level already reached), ask a question that still makes sense if the event
  happens ("FIX or DELAY?", not "INTERVENE or WAIT?"), and tell the owner in the report what would make him delete it.
- A highlight in a map Reel headline must open and close on the same line. `[US 3.75-4%,\nJAPAN 1.25%]` printed a
  stray bracket on 4 Dec and the LAYOUT CHECK still said ok: look at every headline on the preview sheet.
- A currency story: Robinhood has no exchange rates, so the chart panel shows a currency fund (FXY for the yen) and
  the headline's number is the fund's own move. Say once on screen which way the rate reads ("More yen per dollar
  means a weaker yen"). Japan's intervention amounts come from its finance ministry's releases; when its pages and
  the Japan Times cannot be opened, macrosetup.com/yen-intervention lists them by day (check a total against a
  second outlet).
- Attending is not agreeing. On 4 Dec about 40 nations met in Paris on Russia's shadow fleet and headlines said "40
  countries vow". AP's text says France and Britain issued the statement and 17 other countries and the EU signed
  it. Before writing "N nations vowed", ask the fetch helper for the sentence that introduces the signatories.
- A big name whose story involves a personal matter can still get a card when outlets give a market reason for the
  move (5 Dec: Nvidia −7.8%, "Semafor: 10-Q expected late"). Past tense, the outlet named, the personal matter left
  out, and a line in the report so the owner can delete the Reel if he would rather not carry it.
- A year-long chart: start it on the year's first close and say so in the panel title. `reel.py` now centres the
  first month label when the second is under 96 px away ("JAN" and "FEB" ran together on 5 Dec). A futures fund can
  move far more than the commodity (BNO +112% in 2026): the headline and the caption say "fund".
- A tool answer that is too small to be saved under `tool-results/` is still in the session's record, the `.jsonl`
  file beside that folder. On 5 Dec a year of BNO bars came back inline and was read from there, not asked for twice.
- A week-edition move over 80% (6 Dec: Summit +173%, $10.63 to $29.05): Motley Fool's quote page (`fool.com/quote/NASDAQ/SMMT`)
  prints "Last close USD 29.05, 2026-12-04" and a 1-week return with its base close and date, and TwelveData's
  `historical-data` page prints the daily table. Both open once a search for "<name> <ticker> stock quote fool.com last
  close" has returned their links. Searches for a stock's "this week" mix years (Summit's 2024 and mid-2026 jumps came
  up): ask the fetch helper for each page's date before anything else.
- A study's number in the hook keeps the study's own scope. The 28,000 weapon parts of 6 Dec "contain four critical
  minerals whose supply China dominates" (SCMP); that is not the list the 1 January purchasing rule covers, so the
  hook said "minerals China dominates" and the rule got its own scene with its own source.
- A list panel hides the map names under it and the LAYOUT CHECK says so. Put the map above the panel:
  `"focus": [70, 640, 1010, 1050]` with the panel at `"y": 1070` and three items.
- A world map that tints the United States: `"bbox_to": [-152, -14, 128, 68]` keeps Alaska whole. The usual
  `[-128, -14, 152, 68]` cuts it to a gold sliver at the left edge of the cover.
- A Monday story from Asia (7 Dec: Taiwan fell 5.07% while the US was still closed). Robinhood's newest official
  close is Friday's, so the chart shows a US-listed fund (EWT) up to Friday, its headline number is the fund's own
  (distance from its high), and the sub says "before Monday's fall". The foreign index goes in a stat panel with its
  source. Take a foreign close from the agency's closing report (CNA's "Taiwan shares close down 5.07%"): two
  aggregators printed an earlier snapshot (−4.7%) as if it were the close.
- A route nobody has named: a list panel under the map ("Built in Taiwan / Shipped to a third country / Sent on
  to China", title "no company or country named"), not lines or a chain of text drawn across countries the source
  did not name.
- A map Reel over the size limit (7 Dec: 53.5 s and four maps gave 45.5 MB at CRF 20). Do not render again. Move the
  file to `work/` and re-encode it once: `ffmpeg -i work/x/reel_crf20.mp4 -c:v libx264 -preset medium -crf 23
  -pix_fmt yuv420p -profile:v high -g 60 -c:a copy -movflags +faststart -use_editlist 0 out/D/reel/reel.mp4`
  (28 MB), then run `check.py` and look at frames from the new file.
- Watch edition headlines: "Reports Wednesday after the close" wraps and leaves one word alone; "Reports Wednesday
  after close" fits. When the calendars disagree on a company's day or session (7 Dec: GameStop), leave it out.
- A story next to a personal matter at a company (7 Dec: Nvidia's board investigation) can run on the company's
  filing, a government's statement and the market's numbers alone. Name no person, quote the "no evidence"
  statement about the company only, and tell the owner in the report that he may prefer to delete it.
- A year-to-date chart starts on the last close of the year before (31 Dec), so the headline is the year-to-date
  figure a viewer finds anywhere (8 Dec: FXI $38.29 to $31.32, −18.2%; from the year's first close it would have
  read −21.3%). Put both prices in the panel title. `reel.py` leaves out the first month label when the second is
  under 40 px away, so "DEC" and "JAN" do not print on top of each other.
- Pages the fetch helper could not open on 8 Dec: CNBC, NPR, Bloomberg, Benzinga, the Washington Times, AOL. What
  worked: AP's closing table on a local station's site (search "How major US stock indexes fared Monday
  12/7/2026": the S&P 500, the Dow, the Nasdaq and the Russell with points and percent), CNBC's movers list as
  WhistleBuzz and WOL reprint it (analyst, old and new rating, old and new target), and filings on sec.gov once a
  search has returned their link.
- A reprinted analyst call can be checked against Robinhood: "34% upside from Friday's close" for an $80 target
  puts Roblox's Friday close near $59.70, and Robinhood's was $59.74. If the sum does not fit, the page is about
  another day.
- A buyout report after Friday's close (8 Dec: Bloomberg on Samsung and Modexus): Monday's move is the session
  move. The hook names the outlet ("BLOOMBERG: SAMSUNG NEARS…"), the sub gives the buyer's answer ("no final
  decision"), and the card says "Report:". Outlets print the jump before the open and during the day (+53%, +36%);
  the close was +32.6%.
- A map Reel can open on official data that is already history (8 Dec: China's customs figures) and give a plan
  that is only reported its own scene, tagged as a reported draft with its day ("MON 7 DEC · REPORTED DRAFT").
- A wrap can tie a move to results that came out after the close (8 Dec session: SailPoint +11.1%; two wraps said
  "after results", but the 8 Dec log had its report after Tuesday's close and the stock was down about 6% before
  Wednesday's open). When a reason's timing does not fit, leave the stock for the next tape and say so in `left_out`.
- A big name that rises with the market (9 Dec: Microsoft +4.0%): when only one outlet gives a company reason, the
  card says what two outlets agree on ("Led the rebound in tech") and the one outlet's reason stays in the body.
- A rebound with no hard news can get a card when it follows up one of our own leads (9 Dec: Freedom Holding
  +20.7%, "Bounced back from SEC suit"). The headline states only what the price did; the company's and the CEO's
  statements go in the body with their outlets, and nobody is named on screen.
- An attack after the US close (9 Dec: Riyadh's Kingdom Tower was hit at about 1:20 a.m. local time, after
  Tuesday's 4 PM ET close). The chart is a country fund up to the last close and the sub says "before the strike".
  Start the series on the last close before the month the fighting resumed (KSA from 30 June, because the truce
  broke in July) and check that no ex-dividend date falls inside the window. Casualty figures carry their source
  on screen; the other side's figures get their own scene with "could not verify".
- Two map names on the same latitude run together ("RED SEASAUDI ARABIA"), a name can sit under a pin's pulse
  ring, and a long chart title is cut at the panel's right edge. The LAYOUT CHECK reports none of these: run
  `frames.py` for every scene with names or a chart.
- A fetch helper that has already read a page can be asked a follow-up with `SendMessage` and its agent id. It
  answers from the text it holds (9 Dec: the exact sentence behind "threatened Aramco") without a new fetch.
- Pages the fetch helper could not open on 9 Dec: Benzinga, CNBC, Bloomberg, US News, BusinessWorld, Quartz, mlq.ai,
  Business Upturn, IOL, TalkMarkets, StockMarketWatch. What worked: AP's closing table on KRMG, Motley Fool's "Stock
  Market Today" (its quote box prints the 4:00 PM close), Unusual Whales' closing report, Vista Partners' daily
  summary, Newsquawk's three daily notes on StockNow, GlobeNewswire, sec.gov exhibits, AP on KETV and NPR
  stations, AFP on CBS and the Times of Israel.
- A stock that fell the day before its jump (10 Dec: MBX −15.6% on Tuesday, +64.1% on Wednesday after trial data).
  The session move is what every outlet prints, so it stays on screen; `data_notes` and the report say what the
  move is against the earlier close (+38.4%), and the hook keeps the trial's own words ("up to", "early trial").
- "Unlocked" is not "announced". Micron rose 11% when a CHIPS Act limit on buybacks expired; no purchase had been
  announced, and one outlet worded an old authorization as a new one. The card says "A $35B buyback is unlocked".
- A forecast with no estimate to compare it with (10 Dec: Photronics): compare it only with the quarter the
  company has just reported ("Forecast a weaker quarter") and say so in `story_sources`.
- A bill that has passed one chamber: the hook says "HOUSE VOTES TO BAN ..." and the sub says where it goes next.
  Give only the dates every outlet agrees on (2042); start dates differed between outlets on 10 Dec. The sponsors'
  press releases on house.gov open through the fetch helper and settle what the bill covers in their own words.
- A US-China scene: the map cannot centre on the Pacific, so the two countries sit at the ends of a world band
  (`"bbox_to": [-152, -14, 128, 68]`, both tinted the same colour, a pin each) and no route is drawn between them.
- Chart labels: before the first preview, work out where the line runs under each label box (a few lines of Python
  with the formulas in `reel.py`'s `panel`) and put the box above the line. Ford's year: start label
  `"dy": -132, "dx": 125`, end label `"dy": -205, "dx": -110`.
- Pages the fetch helper could not open on 10 Dec: KRMG, the Seattle Times, CNBC, Chartmill, RTE, the Washington
  Examiner, Futu News, investorideas.com. What worked: AP's closing table on Beloud (search the table's exact title
  with the date in quotes), StockTitan's daily live blog (it labels each move as a close or an intraday price),
  Vista Partners, Motley Fool, WhistleBuzz's reprint of CNBC's movers, Reuters on KFGO and Business Recorder,
  sec.gov exhibits, StockAnalysis, TIKR, house.gov press releases, WTOL via Yahoo.
