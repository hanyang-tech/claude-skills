#!/usr/bin/env bash
# Run one turn of a pi coding agent for sdlc-fast-pi, non-interactively.
#
# Usage:
#   pi-run.sh --name <session name> --cwd <working path> --brief <file> --report <path>
#             --pi-dir <work dir>/pi [--model <pattern>] [--thinking <level>]
#             [--timeout-min <n>] [--idle-min <n>]
#
# The first call with a given --name starts a pi session; later calls with the same
# --name continue it (by session file, so it works from any --cwd). Use a new --name
# for a fresh agent in the same role. Names are kebab-case: no underscores.
#
# --timeout-min (default 45) is the longest the run may take.
# --idle-min (default 15, 0 = off) stops a run whose session file has not grown for
# that long. pi appends to the file on every message and tool call, so it stands
# still only while one command or one model reply is in progress: set it above the
# longest single command pi is expected to run.
#
# Prints, after pi's own output:
#   PI_RUN: exit=<code> duration=<s>s report=present|unchanged|missing session=<file>
#   (unchanged: the report was there before the run and this run did not change it)
#   PI_CHANGED:
#   <git status --porcelain lines for --cwd's repository, without the work directory>
# Exit 124: stopped at --timeout-min. Exit 125: stopped by --idle-min.

set -u

name="" cwd="" brief="" report="" pi_dir="" model="" thinking="" timeout_min=45 idle_min=15

while [ $# -gt 0 ]; do
  case "$1" in
    --name) name="$2"; shift 2 ;;
    --cwd) cwd="$2"; shift 2 ;;
    --brief) brief="$2"; shift 2 ;;
    --report) report="$2"; shift 2 ;;
    --pi-dir) pi_dir="$2"; shift 2 ;;
    --model) model="$2"; shift 2 ;;
    --thinking) thinking="$2"; shift 2 ;;
    --timeout-min) timeout_min="$2"; shift 2 ;;
    --idle-min) idle_min="$2"; shift 2 ;;
    *) echo "pi-run.sh: unknown argument: $1" >&2; exit 2 ;;
  esac
done

for v in name cwd brief report pi_dir; do
  if [ -z "${!v}" ]; then echo "pi-run.sh: --${v//_/-} is required" >&2; exit 2; fi
done
case "$name" in *_*) echo "pi-run.sh: --name must not contain an underscore: $name" >&2; exit 2 ;; esac
[ -d "$cwd" ] || { echo "pi-run.sh: no such directory: $cwd" >&2; exit 2; }
[ -f "$brief" ] || { echo "pi-run.sh: no such brief: $brief" >&2; exit 2; }
command -v pi >/dev/null || { echo "pi-run.sh: pi is not on PATH" >&2; exit 2; }

sessions="$pi_dir/sessions"
mkdir -p "$sessions" "$(dirname "$report")"
[ -f "$pi_dir/.gitignore" ] || printf '*\n' > "$pi_dir/.gitignore"

find_session() { ls -t "$sessions"/*_"$name".jsonl 2>/dev/null | head -n 1; }

session_file=$(find_session)
if [ -n "$session_file" ]; then
  session_args=(--session "$session_file")
else
  session_args=(--session-id "$name")
fi

args=(-p --no-approve --session-dir "$sessions" "${session_args[@]}"
      --tools read,bash,edit,write,grep,find,ls)
[ -n "$model" ] && args+=(--model "$model")
[ -n "$thinking" ] && args+=(--thinking "$thinking")

start=$(date +%s)
# What the report held before the run, to tell a report this run wrote from an old one.
report_before=$([ -s "$report" ] && cksum < "$report")
cd "$cwd" || exit 2
stopped="$pi_dir/.stopped.$$"
rm -f "$stopped"

# Own process group, so stopping the run also stops the commands pi started.
# "--" keeps a brief that starts with a dash from being read as an option.
set -m
pi "${args[@]}" -- "$(cat "$brief")" < /dev/null &
pid=$!
set +m

limit=$((timeout_min * 60))
idle_limit=$((idle_min * 60))
(
  waited=0 idle=0 last=""
  while kill -0 "$pid" 2>/dev/null; do
    sleep 5; waited=$((waited + 5))
    f=$(find_session)
    size=$([ -n "$f" ] && wc -c < "$f" 2>/dev/null)
    if [ "$size" != "$last" ]; then last="$size"; idle=0; else idle=$((idle + 5)); fi
    reason=""
    [ "$waited" -ge "$limit" ] && reason=124
    [ -z "$reason" ] && [ "$idle_limit" -gt 0 ] && [ "$idle" -ge "$idle_limit" ] && reason=125
    if [ -n "$reason" ]; then
      echo "$reason" > "$stopped"
      kill -TERM -- "-$pid" 2>/dev/null; sleep 10; kill -KILL -- "-$pid" 2>/dev/null
      break
    fi
  done
) > /dev/null 2>&1 &
watchdog=$!

wait "$pid"
code=$?
wait "$watchdog" 2>/dev/null
if [ -s "$stopped" ]; then code=$(cat "$stopped"); fi
rm -f "$stopped"

end=$(date +%s)
[ -z "$session_file" ] && session_file=$(find_session)
if [ ! -s "$report" ]; then rstate=missing
elif [ -n "$report_before" ] && [ "$(cksum < "$report")" = "$report_before" ]; then rstate=unchanged
else rstate=present
fi

echo
[ "$code" = 124 ] && echo "pi-run.sh: stopped after ${timeout_min} min (--timeout-min)"
[ "$code" = 125 ] && echo "pi-run.sh: stopped after ${idle_min} min with no session activity (--idle-min)"
echo "PI_RUN: exit=$code duration=$((end - start))s report=$rstate session=${session_file:-none}"
echo "PI_CHANGED:"

# The work directory (the parent of --pi-dir) holds reports and state, not project
# files, so leave it out when it sits inside the repository.
top=$(git -C "$cwd" rev-parse --show-toplevel 2>/dev/null)
if [ -n "$top" ]; then
  top=$(cd "$top" && pwd -P)
  work_dir=$(cd "$pi_dir/.." && pwd -P)
  case "$work_dir/" in
    "$top"/*) git -C "$top" status --porcelain --untracked-files=all -- . ":(exclude)${work_dir#"$top"/}" ;;
    *) git -C "$top" status --porcelain --untracked-files=all ;;
  esac
fi
exit "$code"
