# Day Counter

<img src="icon.png" width="128" alt="Day Counter icon">

The world's day, on the action bar, where you can see it without opening
anything.

> **DAY 12**

![Day Counter in game: DAY 0 on the action bar](screenshot.png)

On the first day it reads `DAY 0`, the day after that `DAY 1` — the same number
`/time query day` gives. It is the world's clock divided by the length of a day,
so it counts the days the world has been through, and it moves when you sleep.

## What it does

- Puts the day of the world above your hotbar.
- Nothing else: no items, no blocks, no screens, no settings.
- Data only — two functions and two tag files, no code to compile.

## Install

1. Download `daycounter-<version>.hmod` from
   [Releases](https://github.com/Rzfan03/day-counter/releases/latest).
2. Put it in the game's `horizon-mods/` folder.
3. Enable **Day Counter** in Options → Mods, then restart the game.

It works in single player, on a LAN host, and on a server that has the mod: the
functions run where the world is simulated.

## Build

**Never locally.** Every artifact is built by GitHub Actions; see
[rules.md](rules.md). A push or pull request runs `ci/check`, and a `vX.Y.Z`
tag builds, signs, attests and publishes the release.

## What's inside

```
data/daycounter/function/load.mcfunction   the scoreboard the counter keeps
data/daycounter/function/tick.mcfunction   the count, and the action bar
data/minecraft/tags/function/load.json      runs load once, when the world loads
data/minecraft/tags/function/tick.json      runs tick, every tick
```

The day is read with `/time query time` and divided by the length of a day, so it
is the world's own day and not a number this mod keeps to itself.

## Credits

Inspired by the [Day Counter](https://modrinth.com/datapack/daycounter) data pack
by justwilly, released under CC0-1.0. This is a Horizon version of the same idea,
written for Horizon's function and scoreboard support.

## License

[MIT](LICENSE) — Copyright (c) 2026 Rzfan03.

Not an official Minecraft product. Not approved by or associated with Mojang or
Microsoft.
