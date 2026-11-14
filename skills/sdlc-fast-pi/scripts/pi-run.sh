#!/usr/bin/env bash
# Run one turn of a pi coding agent for sdlc-fast-pi, non-interactively.
#
# Usage:
#   pi-run.sh --name <session name> --cwd <working path> --brief <file> --report <path>
#             --pi-dir <work dir>/pi [--model <pattern>] [--thinking <level>] [--timeout-min <n>]
#
# The first call with a given --name starts a pi session; later calls with the same
# --name continue it (by session file, so it works from any --cwd). Use a new --name
# for a fresh agent in the same role.
#
# Prints, after pi's own output:
#   PI_RUN: exit=<code> duration=<s>s report=present|missing session=<file>
#   PI_CHANGED:
#   <git status --porcelain lines in --cwd>
# exit 124 means the run hit --timeout-min and was stopped.

set -u

name="" cwd="" brief="" report="" pi_dir="" model="" thinking="" timeout_min=45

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
    *) echo "pi-run.sh: unknown argument: $1" >&2; exit 2 ;;
  esac
done

for v in name cwd brief report pi_dir; do
  if [ -z "${!v}" ]; then echo "pi-run.sh: --${v//_/-} is required" >&2; exit 2; fi
done
[ -d "$cwd" ] || { echo "pi-run.sh: no such directory: $cwd" >&2; exit 2; }
[ -f "$brief" ] || { echo "pi-run.sh: no such brief: $brief" >&2; exit 2; }
command -v pi >/dev/null || { echo "pi-run.sh: pi is not on PATH" >&2; exit 2; }

sessions="$pi_dir/sessions"
mkdir -p "$sessions" "$(dirname "$report")"
[ -f "$pi_dir/.gitignore" ] || printf '*\n' > "$pi_dir/.gitignore"

session_file=$(ls -t "$sessions"/*_"$name".jsonl 2>/dev/null | head -n 1)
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
cd "$cwd" || exit 2
timed_out="$pi_dir/.timeout.$$"
rm -f "$timed_out"

# Own process group, so a timeout also stops the commands pi started.
set -m
pi "${args[@]}" "$(cat "$brief")" < /dev/null &
pid=$!
set +m

limit=$((timeout_min * 60))
(
  waited=0
  while kill -0 "$pid" 2>/dev/null; do
    sleep 2; waited=$((waited + 2))
    if [ "$waited" -ge "$limit" ]; then
      : > "$timed_out"
      kill -TERM -- "-$pid" 2>/dev/null; sleep 10; kill -KILL -- "-$pid" 2>/dev/null
      break
    fi
  done
) > /dev/null 2>&1 &
watchdog=$!

wait "$pid"
code=$?
wait "$watchdog" 2>/dev/null
if [ -e "$timed_out" ]; then code=124; rm -f "$timed_out"; fi

end=$(date +%s)
[ -z "$session_file" ] && session_file=$(ls -t "$sessions"/*_"$name".jsonl 2>/dev/null | head -n 1)
[ -s "$report" ] && rstate=present || rstate=missing

echo
echo "PI_RUN: exit=$code duration=$((end - start))s report=$rstate session=${session_file:-none}"
echo "PI_CHANGED:"
git -C "$cwd" status --porcelain --untracked-files=all 2>/dev/null
exit "$code"
