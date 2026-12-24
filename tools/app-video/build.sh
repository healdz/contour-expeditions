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
xcrun swiftc -O mux.swift -o mux
# music.py needs numpy; set PY to a Python that has it
${PY:-/opt/homebrew/bin/python3} -I music.py music.wav; afconvert -f m4af -d aac -b 192000 music.wav music.m4a
mkdir -p output; setopt null_glob
for k in v:vertical h:landscape; do (./compose ${k%:*}.json silent-${k%:*}.mp4 && ./mux silent-${k%:*}.mp4 music.m4a output/contour-app-explainer-${k#*:}.mp4) & done; wait
# Smaller copies for the website: landscape on Unguided Adventures, vertical for the link in the app. Same names = same links.
W=$R/assets/video; mkdir -p $W
for k in v:vertical h:landscape; do (BITRATE=2000000 ./compose ${k%:*}.json silent-web-${k%:*}.mp4 && ./mux silent-web-${k%:*}.mp4 music.m4a $W/contour-app-${k#*:}.mp4) & done; wait
./compose h.json poster 14.5; sips -s format jpeg -s formatOptions 72 -Z 1600 poster-14.5.png --out $R/assets/img/photos/app-video-poster.jpg >/dev/null
rm -f $W/*.sb-*; rm -f *.sb-* output/*.sb-*
