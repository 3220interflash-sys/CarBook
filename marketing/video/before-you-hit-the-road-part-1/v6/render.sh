#!/bin/bash
# every clay scene at the timeline's length. Usage: render.sh <blender python> <frames dir> [width] [samples]      SKIP="nye|wipe" leaves those out
cd "$(dirname "$0")"; B=$1; O=$2; W=${3:-720}; Q=${4:-6}
len(){ python3 -c "import timeline as t; a,b=t.span('$1'); print(round(b-a+.1,2))"; }
{ for n in nye heat grooves wipe; do for p in 0 1; do echo "$n $(len $n) $n 30 $p/2 99"; done; done        # quick movement: every frame is real
  for n in bootpack:3.8 cal:3.5 hood:2.3 press:6.6 go:1.9 oil:2.9; do m=${n%:*}; echo "$m $(len $m) ${m}_mid 30 1/2 ${n#*:}"; done
  for n in beach cal bootpack go press engine hood oil hue away save; do for p in 0 1; do echo "$n $(len $n) $n 15 $p/2 99"; done; done; } | grep -vE "^(${SKIP:-none}) " | xargs -P2 -L1 sh -c "$B story.py \$0 \$1 $O/\$2 --fps \$3 --part \$4 --upto \$5 --w $W --s $Q --t 2 >/dev/null 2>>$O.err"
[ -n "$SKIP" ] || touch $O.done
