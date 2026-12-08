# Sports Edge — daily Instagram pipeline

1. Fonts (once per session):
   GIT_LFS_SKIP_SMUDGE=1 git clone --depth 1 --filter=blob:none --sparse https://github.com/google/fonts /home/claude/google/fonts
   cd /home/claude/google/fonts && git sparse-checkout set ofl/saira ofl/barlow ofl/azeretmono
2. Write posts.json. USE THE v2 STYLE (Paula approved 8 Dec): cover2, call2, calledit2. Older types (locked, story, exact, week) remain for slides without a v2 version.
3. python3 tools/render.py posts.json <YYYY-MM-DD>/   (needs playwright + /usr/bin/google-chrome)
4. Commit + push the PNGs; public URL:
   https://raw.githubusercontent.com/paulayallan/sports-edge-social/main/<YYYY-MM-DD>/<file>.png
5. Show Paula the images + captions; only after her "sí" schedule in Metricool
   (brand sportsedge01, blogId 6970694, timezone Australia/Sydney, autoPublish true).

Rules: every caption ends "18+". Win posts carry the running record; the weekly review shows misses.
Only post achievements (exact score, streaks) that the app's graded record confirms.
