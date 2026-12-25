# Truth with Data: social media pipeline

Claude drafts each week's posts as a pull request; Vishal approves the batch by merging it; a scheduled
task posts what is due from `main` at 07:55, 13:55 and 18:55 UK time.

This repo is separate from the website (`truthwithdata/webstie`, deployed by Netlify) so that drafting,
merging and posting never trigger a Netlify deploy. Images and videos are served by **GitHub Pages** from
this repo at `https://truthwithdata.github.io/social/<path>` (Settings → Pages: deploy from `main`, root).
Pages rebuilds a minute or so after each push, so merge a week's PR at least 10 minutes before its first slot.
Old links to `https://truthwithdata.com/social/…` (sent newsletters, early posts) redirect here.

Drafting needs both repos side by side: `git clone …/social` and `git clone …/webstie` in the same folder.
Carousel charts (`blog/charts/…`), articles, `js/config.js` and `data/` are read from `../webstie`
(or from the path in `TWD_SITE`). Nothing in this pipeline changes the website repo.

| Path | What it is |
| --- | --- |
| `queue/<monday>.json` | One week of posts (format in `scripts/social_check.py`) |
| `img/<monday>/…`, `img/reddit/`, `img/brand/` | Slides, story images, Reels (MP4), Reddit charts, logo outro; served at https://truthwithdata.github.io/social/img/… |
| `specs/<monday>/*.json` | Carousel specs; render with `python3 scripts/make_carousel.py <spec>` |
| `analysis/` | Scripts behind any number that is not in a published article |
| `posted.json` | Log of what has been posted or skipped (id, platform, time, link); written only by the poster |
| `press/log.json` | Which articles have been pitched (the pitches and contacts are in the private control room) |
| `topics/` | Monthly topic shortlists (`log.json`) |
| `linkedin-newsletter/<thursday>.html` | LinkedIn newsletter editions, published **by hand** from Vishal's profile every Thursday at 06:30; covers in `img/li-newsletter/` |
| `scripts/` | `social_check.py` (validate, list due posts), `make_carousel.py`, `make_reel.py`, `make_logo_outro.py`, `make_li_newsletter.py` |

Accounts: LinkedIn = Vishal's personal profile (`urn:li:person:QueTevIgLG`). Instagram = the
**truthwithdata** account only; never post to any other Instagram account. X = the Truth with Data account,
once connected. Newsletter = Kit. Reddit = **u/truthwithdata** only (Composio account `reddit_grame-menald`). The LinkedIn company page reposts by hand (the API connection has no
page permission).

## Control room (private)

Vishal's private dashboard: https://claude.ai/artifact/1gUjxYZt8REcgABiF7t5L6 (only he can open it).
Every scheduled task reports there with the `ArtifactData` tool (load it with ToolSearch
`select:ArtifactData`), `url` = that link. Private material (weekly summaries, press pitches and
journalists' contacts) goes **only** there, never in this public repo.

Collections (one document per thing; times are UTC ISO 8601):
| Collection / id | Fields | Who writes |
| --- | --- | --- |
| `tasks/<trigger id>` | `last_run`, `last_result` (`ok`, `nothing`, `failed`), `last_note` (one line), `next_run` | every task, at the end of each run (`update`) |
| `activity/<YYYY-MM-DDTHHMMSS>-<slug>` | `at`, `source` (task name), `text` (one line), `result`, optional `link`, `link_label` | every task, one `set` per thing done or failed (not for "nothing due") |
| `schedule/<queue id>` | `at`, `platform`, `kind`, `community`, `text` (first line, 160 chars), `status` (`queued`, `posted`, `skipped`, `failed`, `removed`, `manual`), `link`, `week` | poster (status after each item; adds missing items for the next 14 days from `python3 scripts/social_check.py --upcoming 14`); drafter (the manual LinkedIn edition) |
| `actions/<id>` | `title`, `detail`, `due`, `kind`, `link`, `link_label`, `status` (`open`/`done`), `source`, `created_at` | any task that needs Vishal to do something; he ticks them off on the page |
| `summaries/<YYYY-MM-DD>` | `date`, `title`, `markdown` | weekly summary |
| `press/<YYYY-MM-DD>-<slug>` | `date`, `title`, `article`, `drafts`, `markdown` | press pitches |

Rules: a write to a document that exists needs its current version: `get` it, then pass that
`version` as `if_version` (on a version conflict, get it again and redo the write). Before creating an
action, `get` its id: if it exists (open or done), leave it alone, so a task never re-opens something
Vishal ticked off. A task may set its own action to `done` once the thing has happened (for example the
drafter's "Merge social posts" action once the queue file is on `main`). If the control room cannot be
reached, carry on with the task and say so in the final summary: reporting never blocks posting.

## Weekly drafting (scheduled: Thursday evening)

1. Read the last two queue files and `posted.json` so the new week does not repeat an angle.
2. Pick the week's material: any article or tool published since the last batch first, otherwise a fresh
   angle on an existing one (each article has many findings; use a different one each time).
3. Schedule for the week starting next Monday, in the `08:00`, `14:00` (reels only) and `19:00` slots:
   - LinkedIn (personal): Tue, Wed, Thu at 08:00. Links go in `first_comment`, never the post body.
   - Instagram carousels: Tue and Thu 19:00, Sat 19:00 (6–8 slides, 1080x1350), each followed in the
     same slot by a story made from its first slide (`make_reel.py --story`), `kind: "story"`.
   - Reels go out at 14:00 UK time (Vishal's chosen 13:30–15:30 window), on three platforms at once: the
     Instagram Reel, a LinkedIn video post (`platform: "linkedin"` with the same `video`, the caption rewritten
     for LinkedIn with 3 CamelCase hashtags and the link in `first_comment`) and a Facebook Page Reel
     (`platform: "facebook"`, `kind: "reel"`, same `video`, `text` = the Instagram caption). Every reel in
     the week gets all three, including reels queued in other queue files, unless that item already exists.
   - Instagram Reel: Wed 14:00, made from that week's strongest carousel with `scripts/make_reel.py`
     (7 slides max, about 20 s), `kind: "reel"`, with `video` and `cover`.
   - TikTok draft: for every Instagram Reel in the week (including Veo reels already queued in another
     file), a `platform: "tiktok"` item at 08:00 the same day with the same `video`, `kind: "draft"`,
     a caption in `text` (2-4 sentences leading with the finding, "link in bio", 3-5 hashtags, at most
     2,200 characters) and `"is_aigc": true` when the footage is AI-generated. The poster puts it in the
     TikTok inbox; Vishal adds a sound and posts it himself. TikTok's API can't take a cover image and
     uses the first frame, so the TikTok `video` is the `-tiktok.mp4` version that opens on the Reel's
     cover for half a second (`make_veo_reel.py` writes it from a spec's "cover";
     `make_veo_reel.py --tiktok-only COVER.jpg REEL.mp4` makes one for any other Reel).
   - Reel covers: a designed 1080x1920 cover whose headline sits in the middle 3:4 area (y 240 to 1680),
     because the Instagram profile grid crops Reels to 3:4; never a frame with the text near the top.
   - X: one thread on Wed 08:00.
   - Newsletter: Sun 08:00, `platform: "newsletter"`, one chart with three or four sentences, links to
     the week's articles, signed "Vishal". HTML in `text`, short `subject`.
   - Reddit: 3 or 4 posts a week, every other day at 19:00, each in a **different** community, never the
     same community twice within 10 days and never two posts on the same day. See "Reddit" below.
4. Every link to truthwithdata.com carries UTM tags:
   `?utm_source=<linkedin|x|instagram|newsletter|reddit>&utm_medium=<social|email>&utm_campaign=<post id or date>`.
5. Rules for every post: plain, specific, no hype, no emoji in LinkedIn text. **Every number must appear
   in a published article on the site, a data file in the website repo's `data/`, or a script in `analysis/` that
   you commit with it.** State uncertainty the way the article does. Never invent quotes, testimonials or
   follower numbers. Disclose any affiliate link or sponsorship.
   Hashtags: LinkedIn posts end with 3 relevant hashtags on their own line (CamelCase, e.g. `#ABTesting`);
   Instagram carousels and Reels end with at most 5 (Instagram's limit since Dec 2025), specific to the
   topic, the last one `#truthwithdata`. No hashtags on Reddit (communities treat them as spam), in X
   threads, stories or the newsletter.
6. Write specs, render carousels, stories and the Reel; look at every slide and a frame from the Reel.
7. Run `python3 scripts/social_check.py` (must pass).
8. Open a PR titled `Social posts: week of <date>`. In the description: the table of every post, the full
   texts, and two extras that are never posted automatically:
   - **Optional Reel idea for Vishal**: one 8–10 second clip he can generate in Gemini (Veo) and post by
     hand with trending audio. Give the exact Gemini prompt (vertical 9:16, 8 seconds, a concrete
     everyday scene that matches the week's topic, camera movement, lighting, "no text, no logos, no
     recognisable people"), the on-screen text to add in the Instagram editor (one line, a number from
     the article), and the caption.
   - **Reddit comment opportunities** (posted by hand, never automatically): three recent threads (link,
     under 14 days old) in the communities above where someone asks a question an article answers, each
     with a reply of 80–150 words that answers it fully on its own, with no link unless the community allows
     it. Commenting helpfully is what lets new-account posts survive Reddit's filters.
   - **LinkedIn newsletter edition** (weekly; see "LinkedIn newsletter" below): every week,
     link the edition page (for that week's Thursday) and paste its title, the post text and the SEO fields into the description.
   - **Two Quora answers**: the question (search Quora/Google for real, recent questions matching an
     article; give the URL), a full answer of 120–200 words that is useful on its own with the article's
     numbers, and one closing line linking to the article.

## LinkedIn newsletter (published by hand)

"Truth with Data", on Vishal's personal LinkedIn profile, **every Thursday at 06:30 UK time**. Edition 1 went
out on Mon 16 Nov 2026; from edition 2 (Thu 19 Nov 2026) it is weekly on Thursdays (26 Nov, 3 Dec ...).
LinkedIn's API cannot publish newsletter editions, so the poster never touches it; a calendar reminder
prompts Vishal.

When drafting the week that starts on Monday M, also write `linkedin-newsletter/<thursday>.html` for that
week's Thursday (M + 3 days), unless it already exists on main:
1. Base it on the Kit newsletter sent the Sunday before that Thursday (it is in the previous week's queue
   file). If that topic has already had an edition (check `linkedin-newsletter/`), use the newest
   published article or case study that has not. Expand it to 450-700 words for readers who have not seen
   the article: the question, what was done, three or four
   findings with bold lead-ins, what it means, the limits, then the link. Plain and specific, no emoji,
   no hype. The same number rule as every post: each figure must appear in the published article or case
   study, and keep its uncertainty. Do not paste the whole article: LinkedIn editions must stay a summary
   so they do not compete with the site in search.
2. Copy the layout of the latest edition file: a grey "How to publish" box (title, cover, SEO title under
   60 characters, SEO description under 160, the short post text that goes out with the edition) and the
   dashed "Copy from here" box with the body as HTML (h2, p, strong, a), which keeps its formatting when
   pasted into LinkedIn's editor. Number the edition (count the files in `linkedin-newsletter/`) in the
   cover date line.
3. Links carry `?utm_source=linkedin&utm_medium=newsletter&utm_campaign=li-nl-<thursday>`. End with the Kit
   sign-up (`https://truthwithdata.com/?<utm>#nl-title`), then the Calendly link if the topic suits a
   service, then "Vishal".
4. Cover: `python3 scripts/make_li_newsletter.py cover img/li-newsletter/<thursday>-cover.png --title "<question,
   under 60 characters>" --date "Edition <n> · <d Month yyyy>" --image <the Kit email's chart slide, or a
   1080x1350 render of the article's chart>`. Look at it before committing.
5. The edition page is served at `https://truthwithdata.github.io/social/linkedin-newsletter/<thursday>.html`
   once the PR is merged; put that link at the top of the PR's LinkedIn newsletter section.

## Reddit

**Paused for automatic posting (13 Nov 2026).** Reddit's sitewide filter removed the new account's
automated posts, so `scripts/social_check.py --due` never returns Reddit items (`MANUAL_PLATFORMS`) and
the control room shows them as `manual`. Vishal posts them by hand from the Reddit app, using the copy-ready
text in the control room's actions, while the account builds history (comments first, at most one post a
week). Reddit links carry no `utm_` parameters. Any other post can be left for him with `"manual": true`.

Reddit works differently from the other platforms: each community has its own rules, moderators remove
anything that reads like promotion, and a new account is filtered harder. So:

- **Before drafting for a community**, read its rules (`REDDIT_GET_SUBREDDIT_RULES`) and follow them. Skip any
  community that bans self-promotion, links to blogs or tools, or AI-written content (as of Nov 2026:
  r/UKPersonalFinance, r/programming, r/learnprogramming, r/statistics, r/AskStatistics, r/ProgrammingLanguages,
  r/analytics, r/Economics, r/ProductManagement outside its Friday thread, r/artificial, r/Futurology,
  r/singularity, r/Infographics). r/HousingUK allows no links at all: text-only discussion posts there.
- **Communities that fit** (checked 7 Nov 2026): r/dataisbeautiful (charts, `[OC]` in the title, data sources
  and tools in the first top-level comment, plain titles, US politics only on Thursdays, personal data only on
  Mondays), r/datavisualization (chart craft; ask for design feedback), r/CRO (A/B testing), r/MachineLearning
  (`[P]` project posts with public code and real substance), r/cscareerquestionsuk (text only), r/dataanalysis,
  r/HousingUK (no links). Re-check rules each time; they change. Also read
  `proxy_execute("GET", "/api/v1/<sub>/post_requirements", "reddit")`: it lists required flair and blocked title
  words (r/MachineLearning requires flair, e.g. "Project", and blocks titles containing words such as "bot",
  "chatgpt", "rag", "agi"). r/dataisbeautiful does not let users set flair; `[OC]` in the title is enough.
- **Write for the community, not for the site.** Lead with the finding and the method, put the numbers in the
  post, say what's uncertain, end with a genuine question. At most two links, at the end (the write-up, and the
  public code on GitHub where there is some). No "check out my site", no hashtags, no emoji, no sales.
- **Visuals**: `kind: "image"` posts a chart natively. Use the article's own charts rendered to PNG at 2000 px
  wide (`rsvg-convert -w 2000 -b white ../webstie/blog/charts/<chart>.svg -o img/reddit/<chart>.png`), not the
  Instagram slides, and look at each one. Image posts have no body text, so the explanation and links go in
  `first_comment`, which is posted straight away as the first top-level comment.
- Titles describe the data plainly (max 300 characters). Every number follows the same sourcing rule as
  other posts.

## Posting (scheduled: 07:55, 13:55 and 18:55 UK time, every day)

1. `git pull` on `main`, then `python3 scripts/social_check.py --due`. Nothing due: stop.
2. For each due item, in file order, using the Composio tools:
   - **LinkedIn**: for each image, download `image_urls[i]` in the Composio workbench, `upload_local_file`,
     then `LINKEDIN_CREATE_LINKED_IN_POST` with author `urn:li:person:QueTevIgLG`, `commentary` = text,
     `visibility` PUBLIC, `images` = [{name, mimetype, s3key}]. The response `x_restli_id` is the post URN.
     If the item has `video_url` instead of images (a native video post): `LINKEDIN_UPLOAD_VIDEO` with
     `video_url` (it waits until the video is ready and returns its `urn:li:video:...`), then
     `LINKEDIN_CREATE_VIDEO_POST` with that `video_urn`, `commentary` = text, `visibility` PUBLIC; the
     post URN is in the response. If the upload by URL fails, download the MP4 in the workbench,
     `upload_local_file`, and pass it as `file` instead.
     If `first_comment` is set, `LINKEDIN_CREATE_COMMENT_ON_POST` with actor = the person URN,
     object and target_urn = the post URN, message.text = first_comment.
   - **Instagram**: several Instagram accounts are connected in Composio; always pass account
     `instagram_miter-dodo` (alias truthwithdata) on every Instagram call, never the default. First confirm
     with `INSTAGRAM_GET_USER_INFO` (ig_user_id "me") that the username is
     `truthwithdata`; if not, or if the token fails, post nothing to Instagram and report it. Check
     `INSTAGRAM_GET_IG_USER_CONTENT_PUBLISHING_LIMIT`. Then by `kind`:
     carousel → `INSTAGRAM_CREATE_CAROUSEL_CONTAINER` with `child_image_urls` = image_urls and caption;
     reel → `INSTAGRAM_POST_IG_USER_MEDIA` with media_type REELS, video_url, cover_url, caption,
     share_to_feed true; story → `INSTAGRAM_POST_IG_USER_MEDIA` with media_type STORIES and image_url.
     Then `INSTAGRAM_POST_IG_USER_MEDIA_PUBLISH` with the creation id.
   - **X**: if there is no active Twitter connection, record it as skipped. Otherwise upload the images,
     post the first item with them, then reply to each previous post in turn.
   - **Reddit**: paused, never posted automatically (see "Reddit"); `--due` does not return Reddit items.
     The steps below are kept for when it is turned back on. Composio account `reddit_grame-menald` only. First confirm with
     `proxy_execute("GET", "/api/v1/me", "reddit")` that the `name` is `truthwithdata`; if not, post
     nothing to Reddit. Make Reddit calls one at a time (Reddit rate-limits bursts with HTTP 429; wait
     60 seconds and try once more). Before posting, check `GET /user/truthwithdata/submitted?limit=10`: if a
     post with the same title is already there, record that one instead of posting again (never post the
     same item twice). Then by `kind`:
     - image: in the workbench download `image_urls[0]`, call `REDDIT_PREPARE_MEDIA_UPLOAD` (filename,
       mime_type image/png or image/jpeg), POST the file to `"https:" + args.action` with every field in
       `args.fields` as form data (expect HTTP 201; the image URL is `<Location>` in the XML reply), then
       `proxy_execute("POST", "/api/submit", "reddit", body={}, query_params={"sr": subreddit, "kind": "image",
       "title": title, "url": <Location>, "api_type": "json", "resubmit": "true", "sendreplies": "true"}`
       plus `"flair_id"` when one was found). The parameters must go in `query_params` with `body={}`: a JSON body
       is ignored by Reddit (tested 7 Nov 2026). Success is `{"json": {"errors": [], ...}}`. Image posts don't return the post id: wait about 20 seconds
       and read it from `/user/truthwithdata/submitted?limit=5` by title. If the native image post fails,
       fall back to `REDDIT_CREATE_REDDIT_POST` with kind `link` and `url` = `image_urls[0]`.
     - self: `REDDIT_CREATE_REDDIT_POST` with kind `self`, title, text (and flair_id).
     - link: `REDDIT_CREATE_REDDIT_POST` with kind `link`, title, url (and flair_id).
     Flair: if the item has `flair`, `REDDIT_LIST_SUBREDDIT_POST_FLAIRS` and use the template whose text
     contains it (case-insensitive); if that call fails or nothing matches, post without flair. If the
     submit fails with a flair-required error, pick the closest flair from the list and retry once.
     Then post `first_comment` with `REDDIT_POST_REDDIT_COMMENT` (thing_id `t3_<id>`).
     After about a minute, read the post (`proxy_execute("GET", "/api/info", "reddit",
     query_params={"id": "t3_<id>"})`). If `removed_by_category` is set or it is not visible, still record it
     in `posted.json` (never repost) with `"removed": "<reason>"`, and say so in the summary.
     `ref` = `https://www.reddit.com<permalink>`.
     Finally create a Google Calendar event on Vishal's primary calendar 30 minutes after the slot, 15 minutes,
     titled "TWD: reply to comments on r/<subreddit>", with the post link in the description (not for posts
     on the own profile, u_truthwithdata). Replies are
     Vishal's to write; the poster never replies to anyone.
   - **TikTok** (inbox drafts only; added 15 Nov 2026): first call `TIKTOK_QUERY_CREATOR_INFO` and confirm
     `creator_username` is `truth.with.data`; if not, or if there is no TikTok connection, record the item as
     skipped. In the workbench download `video_url`, `upload_local_file`, then `TIKTOK_UPLOAD_VIDEO` with
     `file_to_upload` = {name, mimetype "video/mp4", s3key} and `publish` false (it lands in the TikTok
     inbox as a draft; nothing is published). Check `TIKTOK_FETCH_PUBLISH_STATUS` with the returned
     `publish_id` after 5, 10 and 20 seconds: `PROCESSING_UPLOAD` or `SEND_TO_USER_INBOX` is success
     (inbox drafts often stay in PROCESSING_UPLOAD); `FAILED` is a failure (retry once). Never call
     `TIKTOK_PUBLISH_VIDEO` or upload with `publish` true. `ref` = the publish_id. Then create the control-room
     action `actions/tiktok-<item id>` {title: "Post the TikTok draft: <first line of text, 60 chars>",
     detail: "It's in your TikTok inbox (@truth.with.data). Add a sound at 10-20% volume, paste this caption,
     keep the first frame (the headline cover) as the cover, turn on More options > AI-generated content if the item has
     is_aigc, and post around 19:00. Caption: <text>",
     due: today 19:00 UK time, kind: "TikTok", link: "https://www.tiktok.com/@truth.with.data",
     link_label: "Open TikTok", status: "open", source: "Post due social posts", created_at}.
   - **Facebook** (Page Reels; added 14 Dec 2026): Composio account `facebook_posted-ductor`, Page "Truth with Data"
     (page_id `1529306370274892`); never the other Page the account manages. `FACEBOOK_PUBLISH_PAGE_REEL` with
     page_id, `file_url` = `video_url` (if Facebook can't fetch it, download the MP4 in the workbench,
     `upload_local_file` and pass it as `video`), `description` = text, `video_state` PUBLISHED and
     `is_ai_generated` = the item's `is_aigc`. `ref` = the returned video or post id (a permalink if returned).
   - **Newsletter**: if there is no active Kit connection, record it as skipped. Otherwise
     `KIT_CREATE_BROADCAST` with subject, content = text, send_at = `slot_iso` converted to UTC (if that
     is already past, 10 minutes from now), public true, description = the item id.
3. Immediately after each item succeeds (or is skipped for a missing connection), append
   `{id, platform, at, ref}` (plus `"skipped": "<reason>"` when skipped) to `posted.json`, commit to `main`
   with the message `Posted <id>`, then push. Never post an item whose id is already in
   `posted.json`.
4. If an item fails, retry once. If it still fails, leave it out of `posted.json` so the next run that
   day can try again, and report the error.
5. End with a short summary: what was posted (with links), what failed or was skipped and why.

## Review comments (scheduled: three times a day)

Vishal can comment on any open PR in plain English. A scheduled task reads new comments from
`vishalsharma3003` on open PRs, makes the requested change on that PR's branch (re-rendering images and
re-running the checks), pushes, and replies on the PR saying what changed. It never merges.
