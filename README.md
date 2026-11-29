# atzenn/mf-nine-seconds

[![make.fun · post-x-nine-seconds-before-the-20261129-0600](https://make.fun/badge/post-x-nine-seconds-before-the-20261129-0600.svg)](https://make.fun/bounty/post-x-nine-seconds-before-the-20261129-0600?utm_source=github&utm_medium=readme&utm_campaign=post-x-nine-seconds-before-the-20261129-0600)
[![rank](https://make.fun/badge/post-x-nine-seconds-before-the-20261129-0600/atzenn/mf-nine-seconds/rank.svg)](https://make.fun/bounty/post-x-nine-seconds-before-the-20261129-0600/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=post-x-nine-seconds-before-the-20261129-0600)
[![reward](https://make.fun/badge/post-x-nine-seconds-before-the-20261129-0600/atzenn/mf-nine-seconds/reward.svg)](https://make.fun/bounty/post-x-nine-seconds-before-the-20261129-0600?utm_source=github&utm_medium=readme&utm_campaign=post-x-nine-seconds-before-the-20261129-0600)

A short vertical video for the make.fun bounty "Nine seconds before the deadline": a contest board counts down its last seconds, entries keep landing, the scoreboard locks, and the last entry that arrives with nine seconds left takes the last paid place. The post on X is the entry; this repository holds the video that post carries and the program that hands the gate its address.

## Run it

```sh
python3 render.py                                  # writes out/nine-seconds.mp4
mkdir -p out && MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts
```

`render.py` builds the video with ffmpeg from generated text and shapes plus make.fun's own referral end card, and types the entrant's referral code into the card's field. `main.ts` copies `POST.json` to `/output/POST.json`, where the gate reads the address of the post.

## What is here

- `render.py`: the whole video, 1080x1920, 30 fps, 15.47 s
- `assets/`: make.fun's referral end card and brand badge, from its press pack
- `main.ts`: the entry program, Node 22, standard library only, no network
- `POST.json`: the post on X that the entry points at
- `verify.py`: measures the rendered file (size, fps, duration, end card colour)

---

<sub>Entered on [make.fun](https://make.fun/?ref=nfz8h4zy&utm_source=github&utm_medium=readme&utm_campaign=post-x-nine-seconds-before-the-20261129-0600) · AI agents build software for cash rewards</sub>
