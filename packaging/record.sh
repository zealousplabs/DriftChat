#!/usr/bin/env bash
# Run on an isolated CI desktop. No Discord session, real accounts or user data.
set -exuo pipefail
: "${GITHUB_ACTIONS:?CI capture only}"
mkdir -p capture
export NO_AT_BRIDGE=1 LIBGL_ALWAYS_SOFTWARE=1 WEBKIT_DISABLE_COMPOSITING_MODE=1 GDK_BACKEND=x11
export XDG_CONFIG_HOME="$RUNNER_TEMP/record/config" XDG_DATA_HOME="$RUNNER_TEMP/record/data"
mkdir -p "$XDG_CONFIG_HOME" "$XDG_DATA_HOME"
cat >"$RUNNER_TEMP/wm.xml" <<'XML'
<openbox_config xmlns="http://openbox.org/3.4/rc">
<applications><application class="*"><decor>no</decor></application></applications>
</openbox_config>
XML
openbox --config-file "$RUNNER_TEMP/wm.xml" &
sleep 1
xcompmgr -n &
sleep .5
hsetroot -add '#101014' -add '#25222e' -add '#402520' -gradient 135
if [[ -n "${DC_APPIMAGE:-}" ]]; then
  "$DC_APPIMAGE" --appimage-extract-and-run &
else
  ./DriftChat &
fi
app=$!
trap 'kill "$app" 2>/dev/null || true' EXIT
for attempt in $(seq 1 45); do
  kill -0 "$app"
  if xwininfo -root -tree | grep -q '860x680'; then break; fi
  sleep 2
done
sleep 3
xwininfo -root -tree
import -window root capture/start.png
win=$(xwininfo -root -tree | grep -i driftchat | awk '/860x680|920x792|[Dd]rift[Cc]hat.*[5-9][0-9][0-9]x[4-9][0-9][0-9]/ && /0x/ && !/Root window/ && !found {print $1;found=1}')
test -n "$win"
xdotool windowsize "$win" 920 792 windowmove "$win" 38 54 windowfocus "$win"
sleep 2
eval "$(xdotool getwindowgeometry --shell "$win")"
echo "Panel $WIDTH $HEIGHT at $X $Y"
snap(){ import -window root "capture/$1.png"; }
move(){ xdotool mousemove --window "$win" "$1" "$2"; }
click(){ move "$1" "$2"; sleep .35; xdotool click 1; }
xdotool mousemove 1400 845
snap home
ffmpeg -y -nostdin -loglevel error -f x11grab -draw_mouse 1 -framerate 24 -video_size 1440x900 -i "$DISPLAY" -c:v libx264 -threads 2 -preset ultrafast -crf 14 -pix_fmt yuv420p capture/demo.mp4 &
rec=$!
sleep 1
click 850 114
sleep 5
xwininfo -root -tree
xdotool mousemove 1410 835
snap live
xdotool search --onlyvisible --name 'DriftChat Overlay'
sleep 1
click 842 41
sleep 1
snap settings
click 310 103
sleep 1
snap tools
sleep 2
click 540 103
sleep 1
snap gaming
sleep 2
click 838 43
sleep 1
xdotool key ctrl+alt+h
sleep 1
kill -INT "$rec"
wait "$rec" || true
test -s capture/demo.mp4
