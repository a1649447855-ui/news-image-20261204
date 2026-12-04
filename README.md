# News Image — 4 December 2026

Entry for the make.fun bounty "Sum up 4 December's world news in
one image".

A program-drawn 1024x1024 newspaper front page summing up Friday
4 December 2026: Kyiv mourns, mines in Hormuz, Kim returns home,
US jobs due, Italy on strike, Nepal dead toll.

## Run

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Writes `entry.png` (PNG, 1024x1024, under 1 MiB). Pure standard
library, deterministic — two runs produce identical bytes — and no
network.
