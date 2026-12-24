#!/bin/zsh
# Rebuilds the app explainer video (vertical and landscape) from the screen recording. Mac only, needs Xcode and Chrome.
set -e
cd "${0:A:h}"; R="${0:A:h:h:h}"
export DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer
F=$R/app/node_modules/@expo-google-fonts
cp $R/assets/img/logo-512.png logo.png; cp $F/oswald/500Medium/*.ttf oswald.ttf; cp $F/inter/400Regular/*.ttf inter.ttf
echo "<body style='margin:0;height:100vh;background:#fff url(file://$R/assets/img/contours.svg)'></body>" > bg.html
for s in 1080x1920 1920x1080; do
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless --disable-gpu --hide-scrollbars --user-data-dir=$PWD/chrome --window-size=${s/x/,} --screenshot=$PWD/bg-$s.png file://$PWD/bg.html 2>/dev/null
done
python3 -I edl.py; xcrun swiftc -O compose.swift -o compose
mkdir -p output; setopt null_glob
./compose v.json output/contour-app-explainer-vertical.mp4 & ./compose h.json output/contour-app-explainer-landscape.mp4 & wait; rm -f output/*.sb-*
