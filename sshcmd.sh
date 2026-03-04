#!/usr/bin/env bash
set -euo pipefail

# Helper to send commands to remote host over SSH (Windows cmd by default).
# Defaults can be overridden via env vars or CLI flags.

DEFAULT_HOST="${SSH_HOST:-v850s}"
DEFAULT_REMOTE_DIR="${SSH_DIR:-D:\CODE\PY_PROJECT\PY_IOL\py_modules\PY_h5-data-ui}"
DEFAULT_MODE="${SSH_MODE:-cmd}"

host="$DEFAULT_HOST"
remote_dir="$DEFAULT_REMOTE_DIR"
mode="$DEFAULT_MODE"
use_cd=1
dry_run=0
preset=""

print_help() {
  cat <<'USAGE'
Usage:
  ./sshcmd.sh [options] -- <command...>
  ./sshcmd.sh [options] <command...>
  ./sshcmd.sh [options] --test|--run|--status|--ls

Options:
  -H, --host <alias>      SSH host alias from ~/.ssh/config (default: v850s)
  -D, --dir <path>        Remote project path
  -m, --mode <cmd|bash>   Remote shell mode (default: cmd)
      --no-cd             Do not prepend "cd" to remote command
      --dry-run           Print final SSH command without executing
  -h, --help              Show this help

Presets:
      --ls                Run "dir" (cmd) or "ls -la" (bash)
      --status            Run "git status"
      --test              Run unittest discovery
      --run               Run application entry (python main.py)

Examples:
  ./sshcmd.sh --ls
  ./sshcmd.sh --status
  ./sshcmd.sh --test
  ./sshcmd.sh "uv run python -m unittest tests.test_services -v"
  ./sshcmd.sh -H v850s -D "D:\\CODE\\...\\PY_h5-data-ui" -- "uv run python main.py"
USAGE
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    -H|--host)
      host="${2:-}"
      shift 2
      ;;
    -D|--dir)
      remote_dir="${2:-}"
      shift 2
      ;;
    -m|--mode)
      mode="${2:-}"
      shift 2
      ;;
    --no-cd)
      use_cd=0
      shift
      ;;
    --dry-run)
      dry_run=1
      shift
      ;;
    --ls)
      preset="ls"
      shift
      ;;
    --status)
      preset="status"
      shift
      ;;
    --test)
      preset="test"
      shift
      ;;
    --run)
      preset="run"
      shift
      ;;
    -h|--help)
      print_help
      exit 0
      ;;
    --)
      shift
      break
      ;;
    -*)
      echo "Unknown option: $1" >&2
      print_help >&2
      exit 2
      ;;
    *)
      break
      ;;
  esac
done

if [[ "$mode" != "cmd" && "$mode" != "bash" ]]; then
  echo "Unsupported mode: $mode (expected: cmd|bash)" >&2
  exit 2
fi

if [[ -n "$preset" && $# -gt 0 ]]; then
  echo "Preset options cannot be combined with custom command arguments." >&2
  exit 2
fi

if [[ -n "$preset" ]]; then
  case "$preset" in
    ls)
      if [[ "$mode" == "cmd" ]]; then
        user_cmd='dir'
      else
        user_cmd='ls -la'
      fi
      ;;
    status)
      user_cmd='git status'
      ;;
    test)
      user_cmd='uv run python -m unittest discover -s tests -v'
      ;;
    run)
      user_cmd='uv run python main.py'
      ;;
    *)
      echo "Unsupported preset: $preset" >&2
      exit 2
      ;;
  esac
else
  if [[ $# -eq 0 ]]; then
    echo "No command provided." >&2
    print_help >&2
    exit 2
  fi
  user_cmd="$*"
fi

if [[ "$mode" == "cmd" ]]; then
  if [[ $use_cd -eq 1 ]]; then
    remote_cmd="cd /d \"$remote_dir\" && $user_cmd"
  else
    remote_cmd="$user_cmd"
  fi
else
  if [[ $use_cd -eq 1 ]]; then
    remote_cmd="cd \"$remote_dir\" && $user_cmd"
  else
    remote_cmd="$user_cmd"
  fi
fi

if [[ $dry_run -eq 1 ]]; then
  printf 'ssh %q %q\n' "$host" "$remote_cmd"
  exit 0
fi

exec ssh "$host" "$remote_cmd"
