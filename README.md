# Guzu Andon Config

[English](README.md) | 简体中文见下方

Lightweight, standalone **Andon (工位异常呼叫) configuration generator** for small & mid-size furniture / manufacturing workshops.

Define stations, alarm types and escalation rules in a simple YAML file — get a ready-to-run local Andon board (web UI) that logs every trigger, push, acknowledgement and close. This is the open-source edition extracted from the Guzu Smart Manufacturing ERP/MES, rewritten to run standalone with zero dependencies beyond Python 3.10.

> **Production edition** lives inside the Guzu ERP: multi-workshop linkage, WeCom/Feishu push, live dashboards, piece-rate & traceability modules.
> 👉 https://ai.zephastra.com/en/ · YouTube: https://www.youtube.com/@GuzuSmartMfg

## Why open source?

We build hardware *and* software with AI pipelines at Guzu Smart Manufacturing (珠海智造物联). This repo is a working, runnable proof of how we think: one button, one screen, every call logged — 82 logged calls on a real furniture line in one day (see [our Andon story](https://ai.zephastra.com/posts/guzu-andon.html) / [English](https://ai.zephastra.com/en/posts/guzu-andon.html)).

## Quick start

```bash
pip install -r requirements.txt   # Flask only
python -m andon_config.demo       # generates sample config + starts board
# open http://127.0.0.1:5000
```

## How it works

1. `config/andon.yaml` — stations, alarm categories, escalation chains (human-editable)
2. `andon_config/generator.py` — validates the YAML and emits a SQLite schema + seed data
3. `andon_config/board.py` — tiny Flask UI: trigger / ack / close, full event log
4. Everything stays on your machine. No cloud, no data leaves the shop floor.

## Status

- ✅ Config validation, SQLite event log, local web board
- 🚧 WeCom/Feishu push adapters (planned)
- 🚧 Multi-station escalation timers (planned)

## License

MIT © 2026 珠海智造物联科技有限公司 / Zhuhai Zhizao IoT Technology Co., Ltd. (Guzu Smart Manufacturing)
