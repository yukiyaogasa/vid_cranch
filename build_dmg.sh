#!/bin/bash
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

APP_NAME="VidCrunch"
DIST_DIR="dist"

echo "=== Building $APP_NAME ==="

# Clean previous build
rm -rf build "$DIST_DIR"

# Get tkinterdnd2 path
DND_PATH=$(python -c "import tkinterdnd2; print(tkinterdnd2.__path__[0])")

echo "Building .app bundle..."
pyinstaller --windowed \
    --name "$APP_NAME" \
    --icon "VidCrunch.icns" \
    --add-data "$DND_PATH:tkinterdnd2" \
    --collect-all tkinterdnd2 \
    vidcrunch_ui.py

echo "Creating .dmg..."
hdiutil create \
    -volname "$APP_NAME" \
    -srcfolder "$DIST_DIR/$APP_NAME.app" \
    -ov \
    -format UDZO \
    "$DIST_DIR/$APP_NAME.dmg"

echo ""
echo "=== Build complete ==="
echo "DMG: $DIST_DIR/$APP_NAME.dmg"
ls -lh "$DIST_DIR/$APP_NAME.dmg"
