#!/bin/zsh
# one.sh <id> [drape]: (drape,) dress, look: four sides at 2.35 m and three faces at .62 m
D="${0:A:h}"; w="$1"; cd "$D/.."; [ "$2" = drape ] && { cast/drape.sh $w || exit 1; }
cast/dress.sh $w 2>&1 | grep "raw\|PACKED\|Error\|FAILED\|ROUND 3\|KB" | cut -c1-900
cast/go.sh $w b_look.py $w look.jpg 480x720 day:idle:0:0:2.35:1.5:.9:50 day:idle:0:90:2.35:1.5:.9:50 day:walk:.4:-35:2.35:1.5:.9:50 day:idle:0:180:2.35:1.5:.9:50 lamp:idle:3:-25:2.35:1.5:.9:50 day:idle:0:0:.66:1.60:1.585:52 day:idle:0:55:.66:1.60:1.585:52 lamp:idle:3:-15:.66:1.60:1.585:52 2>&1 | grep "SHEET\|Error\|line [0-9]" | sed 's#.*/cast/#cast/#'
