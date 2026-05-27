---
name: a-share-realtime-signal-monitor
description: Build or maintain a standalone A-share/ETF realtime technical-signal monitor using AkShare multi-timeframe bars, MACD/KDJ conditions, anti-spam state, and Feishu delivery through larksuite/cli or webhook.
version: 1.0.1
---

# A-share Realtime Signal Monitor

Use when the user wants an automated script that watches A-share/ETF symbols, calculates realtime/near-realtime MACD/KDJ signals, and sends Feishu alerts.

## Proven project shape

Keep it standalone under the quant workspace, not mixed into generic `src/`:

```text
/workspace/quant-study/realtime-signal-monitor/
├── realtime_signal_monitor.py
├── README.md
├── config/
│   └── signal_watchlist.csv
├── src/
│   └── signal_monitor/
├── data/
│   └── state/
└── logs/
```

Watchlist file:

```csv
code,name,kind,enabled,holding,notes
600326,西藏天路,stock,1,1,持仓
159516,半导体设备,etf,1,0,仅观察/空仓
```

Columns: `code,name,kind,enabled,holding,notes`; `kind` is `stock` or `etf`; disable with `enabled=0`. `holding=1` means the symbol is currently held and should receive both buy/entry and sell/reduce/exit/take-profit/risk alerts. `holding=0` means empty-position observation: keep buy/entry/observation alerts, but suppress position-dependent sell/risk alerts. For backward compatibility, watchlists without a `holding` column may default to old behavior (`holding=True`); once the column exists, blank/`0` should mean not held.

When replacing/removing a symbol, validate CSV format and clean old artifacts:

```bash
# dry-run/prewarm a newly added symbol without real Feishu delivery
python3 realtime_signal_monitor.py --once --dry-run --ignore-trading-hours --symbols 688362 --notifier auto --state-path /tmp/realtime_signal_backfill_688362.json

# delete old symbol caches after replacement/removal
rm -f data/cache/daily_bars/688776_daily.csv \
      data/cache/minute_bars/688776_15m.csv \
      data/cache/minute_bars/688776_30m.csv \
      data/cache/minute_bars/688776_60m.csv
```

Also remove old keys from `data/state/realtime_signal_state.json`: both the legacy key like `688776:macd_kdj_15_30_60` and v1 key `688776` if present. New symbols will auto-warm caches on monitor startup; using a temporary state path for manual prewarm avoids sending or mutating production alert state.

## Data fetching lessons

- For multi-timeframe 15/30/60min bars, prefer Sina AkShare:

```python
ak.stock_zh_a_minute(symbol='sh600326', period='15', adjust='')
ak.stock_zh_a_minute(symbol='sh600326', period='30', adjust='')
ak.stock_zh_a_minute(symbol='sh600326', period='60', adjust='')
```

- It worked for A-shares and ETF `sz159516`.
- For daily direction in the v1.0 strategy, use previous completed daily bars only; Sina daily endpoints are a useful fallback when EastMoney disconnects:

```python
ak.stock_zh_a_daily(symbol='sh600326', start_date='20250101', end_date='20260525', adjust='')
ak.fund_etf_hist_sina(symbol='sz159516')
```

  Normalize both `day` and `date` columns to the internal `datetime` column, because Sina daily returns `date`.
- It returns historical bars (observed ~1970 rows). **Keep history** for MACD/KDJ warmup; do not filter to only today before indicators.
- ~2000 bars per timeframe are enough for 15/30/60min MACD/KDJ warmup and signal monitoring; avoid fetching/recomputing full history on every loop when a cache is available.
- Persist per-symbol/per-period minute bars as CSV under `data/cache/minute_bars/{code}_{period}m.csv`; update incrementally or reuse the last good cache on transient fetch failures, and mark stale data instead of silently treating it as live.
- Cache should be used before live fetch when it is fresh enough: for due 15/30/60 periods, latest cached bar time must be >= the expected theoretical close; before the first intraday close, a recent previous-trading-day cache is enough for warmup/opening snapshot. This avoids refetching historical bars on every startup or duplicate due-loop.
- After computing indicators, require the latest bar date to equal current China trade date before triggering a live alert.
- For date-window 1min downloads, EastMoney interfaces may abort with `RemoteDisconnected`; keep Sina fallback.
- Validate minute `period` at the data-fetch boundary before calling AkShare. Allowed values for Sina/EastMoney minute bars are `1,5,15,30,60`; fail fast with a clear `ValueError` instead of letting AkShare return empty/ambiguous errors.
- If EastMoney is used with `keep_history=True` and a CSV cache exists, use the cache latest datetime as an incremental `start_from` with one-period overlap, then merge/dedup into the CSV. Only fall back to the long ~900-day warmup pull when no cache exists.
- Add a simple TTL around in-process `_FETCH_CACHE` / `_FETCH_DAILY_CACHE` (e.g. 24h) so long-running or multi-day monitor processes do not keep stale results forever. CSV freshness should still be checked against expected theoretical bar close.
- Retry transient AkShare/network failures with exponential backoff (e.g. `0.5 * 2**attempt_index`) rather than fixed linear sleeps.
- Do not add symbol-level parallel fetching casually: state cursors, runtime cache, opening-summary aggregation, notifier idempotency, and AkShare rate limits make naive `ThreadPoolExecutor` risky. If needed, parallelize only pure data fetches and keep state mutation + notification serial.

## Indicator implementation notes

- KDJ `K/D` smoothing in Chinese technical-analysis libraries is commonly `SMA(X,N,1)`, i.e. recursive `K_t = (1/N)*RSV_t + (1-1/N)*K_{t-1}`. In pandas this is equivalent to `ewm(alpha=1/N, adjust=False).mean()`. Add comments/tests so reviewers do not misread it as arbitrary EWM.
- Keep public indicator helpers non-mutating, but avoid duplicate copies in `add_indicators`: copy once, then add MACD/KDJ columns on that internal frame.
- Indicator functions should fail fast on `None`, empty frames, missing required OHLC columns, and non-positive MACD/KDJ config values. Keep `min_rows` as strategy-layer validation, not indicator-layer policy.

## Signal logic used

Current v1.0 strategy:

```text
Daily direction: use only previous completed daily bar.
60min: trend confirmation layer.
30min: main buy/sell layer.
15min: fine entry layer.
Only evaluate 15/30/60 signals after the corresponding bar is closed.
If daily is not bullish, minute-level gold crosses are rebound-observation only, not formal buys.
```

Opening snapshot policy: do **not** push per-stock opening snapshot alerts. Still compute snapshots locally, but send at most one compact `【开盘观察池摘要】` per day/startup, listing only the most useful top items (e.g. top 5). Formal realtime signals (daily trend turns, buy/upgrade/entry, reduce/exit/take-profit) remain per-stock Feishu alerts. Weak opening states should be counted or logged, not pushed as individual messages. In each opening-summary item, format all 15/30/60 periods consistently on separate lines using `+`/`-` markers for MACD and KDJ, e.g. `60m: MACD=-  KDJ=+`, `30m: MACD=+  KDJ=+`, `15m: MACD=+  KDJ=-`; avoid old mixed forms such as `30m:bull/bull`.

For API-pressure reduction, do not fetch every timeframe on every loop. Startup/cross-trade-date warmup fetches daily+15/30/60; later loops fetch only periods whose theoretical close time has advanced beyond the persisted `last_checked_*_bar_time`:

```text
15m: 09:45, 10:00, ..., 11:30, 13:15, ..., 15:00
30m: 10:00, 10:30, 11:00, 11:30, 13:30, 14:00, 14:30, 15:00
60m: 10:30, 11:30, 14:00, 15:00
```

Keep a short grace delay after the close (e.g. `SIGNAL_MONITOR_BAR_CLOSE_DELAY_SECONDS=30`) and reuse in-process cached frames for non-due periods. Use cache-first fetching: startup/cross-day warmup and due-period processing should first read local CSV caches; if the cache already contains the required latest theoretical close bar (or recent previous-day bars before the first intraday close), return `csv_cache_fresh` / `daily_csv_cache_fresh` without hitting AkShare. Only call live endpoints when cache is missing, too old, or lacks the due bar. Logs may show `skipped=` for symbols with no newly closed K-line due; this is normal throttling.

Calculate MACD with 12/26/9:

```text
DIF = EMA12 - EMA26
DEA = EMA(DIF, 9)
MACD = 2 * (DIF - DEA)
```

Calculate KDJ with 9/3/3:

```text
RSV = (close - low_n) / (high_n - low_n) * 100
K = smoothed RSV
D = smoothed K
J = 3K - 2D
```

## Anti-spam state policy

For the v1.0 event-driven strategy, use per-symbol strategy state, not “send every scan”. Persist `last_run_time`, `last_checked_15m_bar_time`, `last_checked_30m_bar_time`, `last_checked_60m_bar_time`, `last_checked_daily_bar_time`, `last_signal_type`, `last_signal_time`, and `last_signal_stock` for easy manual inspection.

- First startup observation should only create/opening snapshot cursors; do not back-alert old historical crosses when no cursor exists.
- After startup, replay completed bars newer than each period cursor; if `startup_last_run_time` indicates missed bars, mark emitted signals as backfill.
- Same stock + same period + same signal type + same K-line close time sends once only.
- Opening snapshot is evaluated once per trade date; in this implementation it is summarized into one `【开盘观察池摘要】` instead of per-stock pushes.
- Daily trend turn signals only send on actual previous-day MACD state transition, not every day the daily state remains bull/bear.
- Formal buy signals have a 24h cooldown per symbol; block same-or-lower buy rank and allow upgrades. Suggested ranks: `强买入信号` 4, `强买入升级` 3, `30分钟买入信号` 2, `15分钟入场提醒` 1.
- If multiple signals share the same stock/K-line close time, group them and send only the lowest numeric priority / highest-severity signal that is not suppressed.
- With larksuite/cli add `--idempotency-key` from trade date + signal version/key + symbol + signal type + period + bar time + backfill flag to reduce duplicate sends.

The older inactive→active state machine may remain only for backward-compatible experimental helpers; do not use it as the main v1.0 strategy de-dup model.

## Feishu delivery

Support both webhook and official CLI.

### Webhook

```bash
export SIGNAL_MONITOR_NOTIFIER=webhook
export FEISHU_WEBHOOK_URL='https://open.feishu.cn/open-apis/bot/v2/hook/...'
```

### larksuite/cli

Install/check:

```bash
PATH=$HOME/.local/bin:$HOME/.hermes/node/bin:$PATH
npx @larksuite/cli@latest install
lark-cli auth status
```

If Hermes has no `FEISHU_APP_ID`/secret, `lark-cli config bind --source hermes --identity bot-only` fails. In that case create a separate CLI app:

```bash
lark-cli config init --force-init --new --lang zh
```

Send the emitted URL to the user; after they complete browser setup, run:

```bash
lark-cli auth login --recommend --no-wait --json
# send verification_url to user exactly as returned
lark-cli auth login --device-code '<device_code>'
lark-cli auth status
```

No need to reinstall lark-cli on every run. If `lark-cli` is not globally on PATH, call it through npx instead; npx will download/cache as needed:

```bash
npx -y @larksuite/cli@latest auth status
npx -y @larksuite/cli@latest contact +get-user --as user --format pretty
```

For project runtime set:

```bash
LARK_CLI_CMD="npx -y @larksuite/cli@latest"
```

Find the user's own `ou_xxx` open_id after user auth:

```bash
lark-cli contact +get-user --as user --format pretty
# or, without global install:
npx -y @larksuite/cli@latest contact +get-user --as user --format pretty
```

Or search by name/keyword:

```bash
lark-cli contact +search-user --as user --query '张三' --format pretty
```

The `open_id` field is typically the value used as `LARK_CLI_USER_ID`.

For alerts to the user personally, prefer bot identity to the user's open_id:

```bash
export SIGNAL_MONITOR_NOTIFIER=lark-cli
export LARK_CLI_USER_ID='ou_xxx'
export LARK_CLI_AS=bot
export LARK_CLI_CMD='npx -y @larksuite/cli@latest'
```

Dry-run send:

```bash
lark-cli im +messages-send --as bot --user-id 'ou_xxx' --text '实时信号监控测试消息' --dry-run
```

Real send only after user explicitly approves a test message.

Current v1.0 Feishu messages should explicitly say what was sent, what it means, and what to do next. Keep raw indicator tables, interface names, and anti-spam internals in local logs, but include these user-facing fields in every strategy alert:

```text
【30分钟买入信号】
代码：300395
名称：菲利华
周期：30
K线收盘时间：2026-05-22 13:30:00
信号等级：B
具体信号：30分钟买入信号
触发原因：日线趋势偏多，30分钟MACD刚刚金叉，30分钟KDJ处于多头且未高位。
信号代表：日线趋势偏多，30分钟MACD刚刚金叉，30分钟KDJ多头且未高位，是标准短线买点。
后续建议：可以小仓位建仓；后续观察60分钟是否继续确认，若30分钟很快死叉，要考虑止损或离场。
```

If replaying missed completed bars, prefix the title with `【补发：...】` and add: `补发说明：这是对上次运行后缺失已收盘K线的回放补发，不是当前刚刚发生。`

## Runtime operations

Use small shell wrappers in the standalone folder:

```text
start_monitor.sh
stop_monitor.sh
status_monitor.sh
.env.example
.gitignore
```

`start_monitor.sh` should:

- `cd` to its own directory.
- Load project-local `.env` if present.
- Set safe defaults, e.g. `SIGNAL_MONITOR_INTERVAL_SECONDS=180`, `SIGNAL_MONITOR_REQUEST_PAUSE_SECONDS=1.5`, `SIGNAL_MONITOR_FETCH_RETRIES=2`, `SIGNAL_MONITOR_BAR_CLOSE_DELAY_SECONDS=30`.
- Refuse to start `lark-cli` notifier unless exactly a target is configured (`LARK_CLI_USER_ID` or `LARK_CLI_CHAT_ID`).
- Do not require the user to manually `source .venv/bin/activate` every trading day. In `start_monitor.sh`, resolve `PYTHON_BIN` as `${SIGNAL_MONITOR_PYTHON}` if set, else `.venv/bin/python` if it exists, else `python3`; then run `nohup "$PYTHON_BIN" -u realtime_signal_monitor.py ...`.
- Before backgrounding, verify required Python imports (`akshare`, `pandas`, `requests`) with the resolved interpreter and fail fast with a clear install hint if missing. This prevents the common “started” message followed by an immediate hidden `ModuleNotFoundError` in `nohup.out`.
- After writing `data/state/monitor.pid`, sleep briefly (e.g. 2s) and check `kill -0 $pid`; if the process exited immediately, print the latest `logs/nohup.out` tail and exit nonzero.
- Avoid hard-coding one machine's `ou_xxx` in the script; put it in `.env`.

Example startup interpreter block:

```bash
PYTHON_BIN="${SIGNAL_MONITOR_PYTHON:-}"
if [[ -z "$PYTHON_BIN" ]]; then
  if [[ -x ".venv/bin/python" ]]; then
    PYTHON_BIN=".venv/bin/python"
  else
    PYTHON_BIN="python3"
  fi
fi

if ! "$PYTHON_BIN" - <<'PY' >/dev/null 2>&1
import akshare, pandas, requests
PY
then
  echo "ERROR: required Python packages are missing for: $PYTHON_BIN" >&2
  echo "Run once: python3 -m venv .venv && .venv/bin/python -m pip install pandas requests akshare" >&2
  exit 2
fi
```

Project-local `.env.example` should show:

```bash
SIGNAL_MONITOR_NOTIFIER=lark-cli
LARK_CLI_USER_ID=ou_xxx
# LARK_CLI_CHAT_ID=oc_xxx
LARK_CLI_AS=bot
LARK_CLI_CMD=npx -y @larksuite/cli@latest
SIGNAL_MONITOR_INTERVAL_SECONDS=180
SIGNAL_MONITOR_REQUEST_PAUSE_SECONDS=1.5
SIGNAL_MONITOR_FETCH_RETRIES=2
SIGNAL_MONITOR_BAR_CLOSE_DELAY_SECONDS=30
SIGNAL_MONITOR_TIMEFRAMES=15,30,60
```

### Trading-session heartbeat notices

Add once-per-day Feishu heartbeat notices so the user knows the monitor is alive:

```text
上午开盘提醒：09:25-09:35
上午收盘提醒：11:30-11:40
下午开盘提醒：12:55-13:05
下午收盘提醒：15:00-15:10
```

Store sent notice flags under `session_notices` in the daily state JSON and send with deterministic idempotency keys such as `sha256(f"{trade_date}:session_notice:{key}")[:32]`.

### Logging expectations

Prefer watching the main structured log, not only nohup:

```bash
tail -f logs/realtime_signal_monitor.log
```

Each scan loop should end with a summary line:

```text
scan summary total=15 scanned=15 failed=0 active=0 alerts=0
```

This is the easiest way to prove the monitor is scanning approximately once per minute. `loop elapsed X; sleep Y` also confirms cadence.

## Portability / copying to another machine

The folder is portable for code/config/watchlist, but not truly zero-config:

- `lark-cli` app config/OAuth tokens live outside the project, e.g. `~/.lark-cli/...` and `~/.local/share/lark-cli`, so a copied folder will not use the same bot unless the target machine is configured with the same Feishu app credentials.
- If the user runs `lark-cli config init --new` on another machine, it may create a different Feishu app/bot.
- For portability, keep machine-specific settings in project-local `.env` (ignored by `.gitignore`) and copy only `.env.example`.
- On Ubuntu, first install dependencies: `python3 -m pip install pandas requests akshare` and `npx @larksuite/cli@latest install`.

## Handling flaky AkShare endpoints

Free intraday endpoints can fail during live trading:

```text
IndexError('list index out of range')
RemoteDisconnected('Remote end closed connection without response')
```

Treat occasional warnings as source/network flakiness, not strategy failure. Mitigations:

- Add per-interface retry, default `SIGNAL_MONITOR_FETCH_RETRIES=2`.
- Increase request pacing, default `SIGNAL_MONITOR_REQUEST_PAUSE_SECONDS=0.8`; if warnings are frequent, suggest `1.0` or `1.5` and `FETCH_RETRIES=3`.
- Keep an in-memory last-success cache per `(symbol, period)` and use it for that loop if both primary and fallback fail, logging `fetch failed; using cached bars`.
- Interpret severity via scan summary: occasional `failed=1` is acceptable; repeated high `failed` means reduce request load or symbol count.

## Verification checklist

1. Compile and run the unit suite:

```bash
cd /workspace/quant-study/realtime-signal-monitor
python3 -m py_compile realtime_signal_monitor.py src/signal_monitor/*.py tests/*.py
python3 -m unittest discover -s tests -v
```

2. Verify watchlist load and dry-run scan with a temporary state path so production de-dup state is untouched:

```bash
python3 realtime_signal_monitor.py --once --dry-run --ignore-trading-hours --symbols 600326,159516 --notifier auto --state-path /tmp/realtime_signal_monitor_dryrun.json
```

3. Inspect dry-run/log output for `interfaces={'daily': 'daily_csv_cache_fresh', ...}` or `csv_cache_fresh` when cache-first should hit, and verify `scan summary ... strategy=signal_logic_v1_0`.

4. Verify lark-cli auth:

```bash
lark-cli auth status
```

4. Verify send path with CLI dry-run before real send.

5. Verify heartbeat logic with a synthetic timestamp or dry-run notifier; ensure duplicate calls in the same window send only once.

6. Verify process wrappers:

```bash
./status_monitor.sh
./start_monitor.sh
./stop_monitor.sh
```

## Pitfalls

- Do not keep watchlist hard-coded once the user wants easy add/remove; use project-local CSV.
- Do not compute 60min MACD from only today's bars.
- When filtering completed minute bars with `china_now()` (timezone-aware `Asia/Shanghai`), drop timezone with local wall-clock semantics (`Timestamp.tz_localize(None)`), not UTC conversion (`tz_convert(None)`); otherwise 13:25+08 becomes 05:25 naive and today's completed bars are wrongly discarded.
- Do not put user-specific `ou_xxx`, app secrets, or OAuth tokens into source-controlled scripts; use `.env` and `.gitignore`.
- Do not assume copying the project folder copies lark-cli's credentials; explain local `~/.lark-cli` / `~/.local/share/lark-cli` state.
- Do not run `lark-cli auth login --device-code` in the same turn immediately after showing a URL unless the user has already confirmed authorization; the CLI warns this can invalidate device-code flow.
- Do not expose app secrets; status output is okay but avoid logging raw secrets.
- `auth status --jq` is not supported by lark-cli; redirect JSON to a file and parse with Python if needed.
- Do not tell the user to watch only `logs/nohup.out`; the actionable scan cadence is in `logs/realtime_signal_monitor.log`.
