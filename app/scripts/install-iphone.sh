#!/bin/zsh
# Build the app in Release mode and install it on the plugged-in iPhone.
# Free Apple ID installs stop opening after 7 days: run this again to refresh.
# Usage (from the app folder): ./scripts/install-iphone.sh
set -e -o pipefail
cd "${0:A:h}/.."
export LANG=en_US.UTF-8
export DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer

[ -d node_modules ] || npm install
# Regenerate the native iOS project (not committed; Expo makes it from app.json).
npx expo prebuild --platform ios --no-install
(cd ios && pod install)
# Use Node through its stable Homebrew link, so a Node update doesn't break the build (prebuild writes the versioned path).
echo "export NODE_BINARY=$(command -v node)" > ios/.xcode.env.local

# Xcode's script sandbox blocks React Native's bundling step, so it is turned off here.
xcodebuild -workspace ios/ContourExpeditions.xcworkspace -scheme ContourExpeditions \
  -configuration Release -destination 'generic/platform=iOS' -derivedDataPath ios/build \
  -allowProvisioningUpdates ENABLE_USER_SCRIPT_SANDBOXING=NO build | grep -E "error:|\*\* BUILD"

APP=ios/build/Build/Products/Release-iphoneos/ContourExpeditions.app
DEVICE=$(xcrun devicectl list devices 2>/dev/null | awk '/connected|available/ && /physical/ && /iPhone/ {for(i=1;i<=NF;i++) if ($i ~ /^[0-9A-F]{8}-[0-9A-F]{16}$/) print $i; exit}')
if [ -z "$DEVICE" ]; then echo "No iPhone found: plug it in, unlock it and try again."; exit 1; fi
xcrun devicectl device install app --device "$DEVICE" "$APP"
echo "Installed on the iPhone."
