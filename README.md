# SBG — сайт Shirin Business Group

Статичная вёрстка главной по макету Figma «Новый Адам Студио», страница «SBG group», вариант 3 (фрейм 1434:509).

- `index.html` — главная (вариант 3), фон первого экрана — зацикленное видео `assets/video/sbg-hero-v4-*` (autoplay, muted, loop, playsinline; 720p на мобильных, постер до загрузки и при «уменьшить движение»).
- Логотип — `assets/logos/sbg-logo.svg`, собран из утверждённых векторов `SBG_logo_elements` (пчела + соты S/B/G, без GROUP).
- Заголовки: Druk Text Wide Cyr Medium. Шрифт коммерческий и в репозиторий не входит: положите `DrukTextWideCyr-Medium.woff2` в `assets/fonts/` — до этого используется запасной Unbounded.

Запуск локально: `python3 -m http.server` в корне и открыть http://localhost:8000.

## Варианты главной

| Страница | Макет в Figma | Папка |
|---|---|---|
| `/` | Вариант 3 (balchug-racing), фрейм 1434:509 | `index.html`, `assets/` |
| `/v2/` | Вариант 2 (naftagaz), фрейм 1428:509 | `v2/` |
| `/v5/` | Вариант 5 (zra × techline), фрейм 1473:1081 | `v5/` |

Все три используют одно фоновое видео из `assets/video/` и общие фото и логотипы из `assets/`.
В варианте 5 в макете стояли контакты-заглушки (+996 (312)…, info@sbg.kg, Бишкек) — на сайте подставлены реальные: +996 880 722 722, shirinbg@mail.ru, г. Ош.

## Публикация на Cloudflare

`tools/build_site.sh` собирает папку `dist/`: `/v5/` становится главной, черновые варианты 2 и 3 не публикуются. Настройки — `wrangler.jsonc`, деплой — `npx wrangler deploy` (Cloudflare запускает его сам при пуше в `main`).
