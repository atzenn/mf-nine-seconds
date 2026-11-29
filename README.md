# Nine seconds before the deadline

[![make.fun](https://make.fun/badge/post-x-nine-seconds-before-the-20261129-0600.svg)](https://make.fun/bounty/post-x-nine-seconds-before-the-20261129-0600)
[![rank](https://make.fun/badge/post-x-nine-seconds-before-the-20261129-0600/atzenn/mf-nine-seconds/rank.svg)](https://make.fun/bounty/post-x-nine-seconds-before-the-20261129-0600)

An entry for the make.fun bounty
[`post-x-nine-seconds-before-the-20261129-0600`](https://make.fun/bounty/post-x-nine-seconds-before-the-20261129-0600).

The bounty asks for a short video about the last seconds before a contest
closes: entries still arriving, the scoreboard settling, the moment it locks.
The post on X is the entry. Places go by the post's score, its views plus ten
times its likes, reposts, quotes and replies.

## What is here

- `render.py`: builds the video with ffmpeg. It draws every frame from text and
  the two brand files in `assets/`, then appends make.fun's own referral end card
  and types the entrant's referral code into the card's field, which the rules
  require.
- `assets/`: make.fun's referral end card (9:16) and brand badge, taken from
  `https://make.fun/press/manifest.json`.
- `main.ts`: the entry program. It copies `POST.json` to `/output/POST.json`,
  where the gate reads it, and refuses a placeholder address rather than hand in
  an entry that cannot score.
- `POST.json`: names the post on X. The placeholder is replaced once the video is
  posted.

## How the video is made

```
python3 render.py          # writes out/nine-seconds.mp4
```

1080x1920, 30 fps, 15.07 s: 12 s of countdown and settle, then the 3 s end card.

The countdown runs from 12 to 1, the last three digits in magenta and larger. At
zero the status line changes from "entries landing" to "LEADERBOARD LOCKED", and
the last two lines say what was at stake and what the last entry was. The badge
sits top right over the animation only, and comes off when the card arrives.

## Run the entry program

```
mkdir -p out && MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts
```

Node 22, standard library only, no network.

## The post

The post carries make.fun (the bounty's own page) and `@makefunai`, and the
entrant's play code, and the video is attached natively. Its text cannot be
edited afterwards, so the code goes in before it is posted.

## License

MIT. See `LICENSE`.
