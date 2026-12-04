#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
APP_DIR="$ROOT_DIR/app"

if ! command -v flutter >/dev/null 2>&1; then
  echo "Flutter non è installato o non è disponibile nel PATH." >&2
  exit 1
fi

if [[ "$(uname -s)" != "Darwin" ]]; then
  echo "La generazione e compilazione iOS richiedono macOS e Xcode." >&2
  exit 1
fi

if ! command -v xcodebuild >/dev/null 2>&1; then
  echo "Xcode non è installato o xcodebuild non è disponibile." >&2
  exit 1
fi

cd "$APP_DIR"
flutter create --platforms=ios --project-name ressai .
flutter pub get
flutter build ios --release --no-codesign

echo
echo "Build iOS non firmata creata in app/build/ios/iphoneos/Runner.app"
echo "Per installarla su iPhone serviranno firma, profilo di provisioning e distribuzione."
