#!/bin/sh
# Сборка боевого сайта: v5 становится главной, черновые варианты 2 и 3 не публикуются.
# Пути вида ../assets работают и из корня: браузер не поднимается выше «/».
set -eu
cd "$(dirname "$0")/.."
rm -rf dist
mkdir dist
cp -R v5/. dist/
cp -R assets dist/assets
printf '/v5/* /:splat 301\n' > dist/_redirects
node tools/build_i18n.mjs
