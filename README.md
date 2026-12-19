# SEVER: Ink & Steel website

One page: the trailer, Wishlist and Discord buttons, and the patch notes.

## Add a patch note

1. Make `updates/YYYY-MM-DD-short-name.md`, copying the newest one. The top block sets the title, date, kind (Major Update, Minor Update, Hotfix), header picture and the one-line summary.
2. Put its clips and pictures in `media/YYYY-MM-DD/`.
3. Show clips with a block like this (file | title | caption), one per line:

   ```
   ::: clips Optional label above the row
   - parry.mp4 | Deflects from the side | Your blade meets each one from the side it came from.
   :::
   ```

4. Preview: `python build.py`, then open `_site/index.html`.
5. Push to `main`. The site rebuilds itself in about a minute.

Clips: short, muted mp4, about 640 to 960 wide, under 2 MB each. The newest update opens by itself; older ones fold up.

## Change How to play

Edit `pages/how-to-play.md` (same format; tables work too). Its clips live in `media/how-to-play/`.
