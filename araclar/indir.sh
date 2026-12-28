# indir.sh RUN id...   : bitmesini bekler, indirir, denetler
cd /home/claude/instagram; R=mmustafakelebek/instagram; run=$1; shift
for i in $(seq 1 50); do s=$(gh run view $run -R $R --json status,conclusion -q '.status+" "+.conclusion'); case "$s" in completed*) break;; esac; sleep 10; done; echo "$s"
git fetch -q origin videolar 2>/dev/null
for i in "$@"; do git show FETCH_HEAD:videolar/$i.mp4 > ../teslim/$i.mp4 || continue; echo "$i $(ffprobe -v error -show_entries format=duration -of csv=p=0 ../teslim/$i.mp4) $(ffmpeg -hide_banner -i ../teslim/$i.mp4 -af volumedetect -vn -f null - 2>&1 | grep -o 'mean_volume.*') $(curl -s -o /dev/null -w %{http_code} -I https://raw.githubusercontent.com/$R/videolar/videolar/$i.mp4)"; done
git show FETCH_HEAD:videolar/rapor.txt | awk -F'|' '/^[01]\./{split($1,a," "); if(a[1]<0.97) print a[1]" |"$2"|"$3"|"$5}'
