# SEVER: Ink & Steel website

The home page has the trailer, Wishlist and Discord buttons, a card for every update, and How to play. Each update gets its own page, laid out like a review page: one section per `## ` heading with its clips, then the post's text.

## Add a patch note

1. Make `updates/YYYY-MM-DD-short-name.md`, copying the newest one. The top block sets the title, date, kind (Major Update, Minor Update, Hotfix), header picture and the one-line summary.
2. Put its clips and pictures in `media/YYYY-MM-DD/`.
3. Each `## Heading` is a section (it gets a link in the page's top bar). End with `## The notes` and the post's exact text inside `::: post` ... `:::`.
4. Show clips with a block like this (file | title | caption), one per line:

   ```
   ::: clips Optional label above the row
   - parry.mp4 | Deflects from the side | Your blade meets each one from the side it came from.
   :::
   ```

5. Run `python build.py`. It writes `index.html`; open it to preview.
6. Commit everything, `index.html` and `notes/` too, and push to `main`. The site updates in about a minute.

Clips: short, muted mp4, about 640 to 960 wide, under 2 MB each. The newest update opens by itself; older ones fold up.

## Change How to play

Edit `pages/how-to-play.md` (same format; tables work too). Its clips live in `media/how-to-play/`.
