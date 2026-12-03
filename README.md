<h1 align="center">Stargazer</h1>

<p align="center">
  <b>Browse your saved Reddit posts as a fast, searchable visual gallery.</b><br>
  Filter, favourite, clean up and recover your full saved history, including posts Reddit no longer shows you.
</p>

<p align="center">
  <a href="https://tulosi.github.io/stargazer/"><b>Open Stargazer</b></a> ·
  <a href="https://tulosi.github.io/stargazer/stargazer.zip"><b>Download the standalone page</b></a> ·
  <a href="#quick-start">Quick start</a> ·
  <a href="#faq">FAQ</a>
</p>

<p align="center">Free · No sign-up required · One page, no install · Works on desktop and mobile</p>

<p align="center">
  <img src="docs/screenshots/gallery.jpg" alt="Stargazer's Masonry gallery in dark mode" width="900">
</p>

<p align="center"><sub>Screenshots use invented sample posts and generated artwork, not a real account.</sub></p>

---

## What it is

Reddit only shows the last 1,000 things you have saved (posts and comments together). Your account data export, however, holds a full inventory of everything you have ever saved.

Stargazer turns that export into a visual gallery you can actually comb through. Drop in your CSV and scroll your whole history as images, clips and cards, then filter it, favourite the keepers, unsave the rest, and export the cleaned-up list again whenever you like.

## What you can do

**Browse**
- Three layouts: **Masonry** (best for pictures and clips), **Grid** (equal squares) and **List** (compact rows with a small thumbnail, easiest for scanning text posts, which List shows by default; Masonry and Grid keep them hidden unless you switch Show text posts on). Choose a different layout for each list; List view also lets you pick 1, 2, 3 or Auto columns.
- Tap a tile to open it full screen. **Card info & controls**: keep tiles media-only (Collapsed, where pressing and holding a tile, or its small handle, opens that card's title, Open post and Comments buttons, NSFW, star, bookmark, full-screen and player controls), let them rise on hover or focus, or show them always. On a phone, pinch the feed for more or fewer tiles across.
- A built-in full-screen viewer for images, galleries, videos, YouTube and RedGifs, with the post's caption and its actions (star, comments, open, NSFW, remove) along the side, previous/next post navigation (arrow keys, swipe or buttons), a Fit / Fill button that crops to fill the screen, and RedGifs clips in HD. The caption and buttons fade after a few seconds; tap to show or hide them, or press and hold for a clean look.
- Search titles, subreddits and authors (type `r/subreddit1+subreddit2` etc, to see several subreddits combined); sort by hot, newest, oldest, most comments, highest score, subreddit, or clip length (longest or shortest first); limit by time range.
- Two looks, Lemondrop (black, graphite and lemon; the default) and Legacy, each with a dark and a light mode, tile size in numbered steps of tiles across (always down to one tile across, more steps on bigger screens), plus a Full width button for big tiles across the whole window, and a layout that adapts to phones.

**Filter**
- By subreddit, media type (image, GIF, video, gallery, link, text post, removed, recovered) and favourites.
- **NSFW handling you control:** Hide, Blur, Show or Only. The automatic guess can be overridden on any post with one tap.

**Curate**
- Star your favourites.
- Remove posts with **Undo** (or put them back with the same button), star them into a **Starred** view one tap from the feed, or use **Select** to star, mark NSFW or delete many at once.
- **Remove dead posts** in one step: clear out removed or deleted posts and media that no longer loads (you are asked first, and can export a backup).
- **Triage**: go through your posts in random order one at a time, swiping right to keep, left to remove or up to star, with Undo.
- **Find duplicates**: the same picture or clip saved more than once; keep one (the starred copy) and remove the rest, with Undo.

**Recover**
- Posts that were removed from Reddit are looked up in public archives (Arctic Shift, PullPush and the Wayback Machine), so titles, images and context can be brought back where an archive has them.

**Keep your data portable**
- Everything lives in a plain CSV. **Open**, **Merge** and **Export** it any time. Merging is safe: the newer change wins, and a post you deleted is never brought back by an older copy.

## A look around

<table>
  <tr>
    <td width="50%"><img src="docs/screenshots/list.jpg" alt="List view in two columns"><br><sub><b>List view</b>: compact rows that are easy to scan, in 1, 2, 3 or Auto columns.</sub></td>
    <td width="50%"><img src="docs/screenshots/bulk.jpg" alt="Select strip with four posts selected"><br><sub><b>Select</b>: select many posts, then star, mark NSFW or delete them at once.</sub></td>
  </tr>
  <tr>
    <td width="50%"><img src="docs/screenshots/filters.jpg" alt="The Filters panel"><br><sub><b>Filters</b>: layout, sort, time range, subreddit, NSFW handling and more.</sub></td>
    <td width="50%" align="center"><img src="docs/screenshots/phone.jpg" alt="Stargazer on a phone" width="260"><br><sub><b>On your phone</b>: the same list with a thumb-friendly bottom bar.</sub></td>
  </tr>
</table>

## Quick start

1. **Get your Reddit data.** Request your data at [reddit.com/settings/data-request](https://www.reddit.com/settings/data-request). Reddit prepares it and sends you a download link, which can take a while. Inside is your saved posts CSV.
2. **Open Stargazer** at [tulosi.github.io/stargazer](https://tulosi.github.io/stargazer/) (or the [standalone page](#download-the-standalone-page)).
3. **Open your CSV** with the Source button, or drag it onto the page. Previews start loading as you scroll. Still waiting on Reddit? **Try sample posts** on the first screen opens a small invented list so you can look around.

Newer export later? Use **Merge CSV** to fold it into your existing list without losing your stars, deletions or NSFW marks.

## Install it as an app

The hosted site can be installed so it opens in its own window with its own icon, like any other app:

- **iPhone and iPad (Safari):** tap Share, then **Add to Home Screen**.
- **Android (Chrome):** open the menu and choose **Install app** (or **Add to Home screen**).
- **Desktop (Chrome, Edge):** click the install icon at the right end of the address bar.

Once installed, the app itself opens even with no connection, so your list, filters and edits are there offline. Previews still need the internet, and nothing from Reddit, the archives or the media hosts is kept by the app beyond your browser's usual cache. On iPhone and iPad, an installed app keeps its own storage separate from Safari's, so open or sign in to your list again inside it the first time.

## Use it entirely on your own computer

Yes, no account and no server of mine are involved:

- Your list is stored **in your browser**. Optionally, in Chrome, Edge and other Chromium browsers, it can also be linked to the CSV file on your disk so every change is written straight back to that file. Firefox and Safari do not offer that file link to web pages, so there the list stays in the browser and you export a CSV when you want a copy on disk; everything else works the same.
- The page is a single file with no build step, and it has no analytics or tracking. It runs fine opened straight from disk (`file://`).
- Accounts are **optional**. Without one, nothing about your list is ever uploaded to anything I run.

What "local" does and does not mean:

- Thumbnails and clips are fetched by your browser from Reddit and the usual media hosts (`i.redd.it`, `preview.redd.it`, Imgur, RedGifs, YouTube), so you need an internet connection to see previews. The list itself, your filters and your edits work offline.
- Recovering removed posts sends the post's ID to the public archives listed above, and RedGifs clips are looked up on RedGifs. Nothing else about you is sent.
- The fonts (Geist, plus Chakra Petch and JetBrains Mono for the Lemondrop look) are built into the page, so no font service is asked for anything. Scripts are never loaded from third parties.

## Download the standalone page

Prefer to keep a copy that does not depend on any website? **[Download stargazer.zip](https://tulosi.github.io/stargazer/stargazer.zip)**, unzip it anywhere and double-click `stargazer.html` to open it in your browser. It is the exact same app as the hosted site, with no personal data in it, and it starts empty. With no account settings present, the sign-in section is simply hidden.

The hosted site updates automatically; a downloaded copy is a snapshot, so download it again when you want new features.

## Optional: sync across devices with an account

If you would rather have the same list on your phone and your computer, you can create a free account from the Source panel and your list syncs between devices. Saving, starring and deleting sync automatically (so does the date you last merged a Reddit export, so the reminder to pull a fresh one goes away on every device), edits made offline upload when you reconnect, **Sign out** can wipe the list from that browser (handy on shared computers), and **Sign out other devices** ends every other session if a phone or computer goes missing. It is entirely optional; everything above works without it.

Want to run your own copy with your own account system? See the [self-hosting guide](docs/SELF-HOSTING.md).

## FAQ

**Is it free?** Yes. There is no sign-up, no ad and no paid tier.

**Does it change my Reddit account?** No. Stargazer never logs in to Reddit. Unsaving a post removes it from *your Stargazer list* only; your saved posts on Reddit are untouched.

**Why do some previews say "not loaded" or "removed"?** The post was deleted or removed, the media host is down, or a site is rate limiting. Stargazer retries gently and pauses on bursts of failures instead of hammering anyone. Removed posts are looked up in the archives, and where none has a copy it says so.

**Why is Reddit's own "hot" feed not available?** Browsers are not allowed to read it from a web page, so Subreddit mode uses an archive-based approximation. If you want the real thing, [`tools/hot_relay.py`](tools/hot_relay.py) is a small relay you can run on your own computer.

**Which browsers work?** Any current desktop or phone browser, including Firefox and Safari. Opening, merging and exporting CSVs, the gallery, full screen and account sync work in all of them. The one extra in Chromium browsers (Chrome, Edge, Brave and the like) is the optional link to a CSV file on disk that writes every change straight back to it, because only they let a web page write to a file you picked (the File System Access API). In other browsers the list is kept in the browser's own storage and you export a CSV for backups.

**Where is my data?** In your browser's storage on your device (plus your CSV, if you linked one). Clearing site data removes it, so export a CSV now and then.

## For developers

Stargazer is one HTML file ([`site/index.html`](site/index.html)) with no dependencies and no build step. Tests are Playwright scripts in [`tests/`](tests/) that load the page with the network mocked, for example `python tests/layout_test.py`. Project conventions live in [`CLAUDE.md`](CLAUDE.md). Issues and suggestions are welcome.
