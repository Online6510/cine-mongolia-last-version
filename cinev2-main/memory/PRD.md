# CINE MONGOLIA — Product Requirements Document

## Original Problem Statement
Build CINE MONGOLIA, a premium cinematic streaming platform for Mongolia. After initial 3D-immersive build, user requested redirection to a Netflix-style site (NOT 3D-heavy) with higher production quality than Netflix, populated with real public-domain / open-movie content from an uploaded zip (18 titles).

## User Choices (verbatim)
- "engiin netflixshig kino site hiitsgeey gehdee netflixees ondor tovshinii" → simple Netflix-like, higher quality than Netflix
- "bas kinonuud bairshuulii" → place real movies (used the 18 from uploaded zip)
- Stripe for subscriptions; admin admin@cinemongolia.mn / Admin@123

## Tech Stack
- Frontend: React 19 (CRA), Tailwind, Framer Motion, lucide-react (no R3F/Three.js after redesign)
- Backend: FastAPI + Motor (async MongoDB), JWT (PyJWT), bcrypt, emergentintegrations Stripe Checkout
- DB: MongoDB collections: users, movies, watchlist, watch_history, reviews, subscriptions, payment_transactions

## Architecture
- Auto-rotating Netflix-style hero (cinematic backdrop + Үзэх / Дэлгэрэнгүй CTAs).
- Horizontal MovieRow carousels grouped by genre + Top Rated + Continue Watching, with hover popover preview.
- Landscape (16:9) movie cards everywhere instead of portrait posters; HD badge.
- Movie detail page: backdrop hero + Үзэх (Play) + Жагсаалт + premium lock; player opens in full-screen modal, supports YouTube and Archive.org embed iframes (autoplay=1) and direct mp4 video.
- Backend auto-seeds 18 public-domain / open-movie titles on first startup (idempotent). Admin can re-trigger via `/api/admin/seed-movies`.
- All other backend functionality unchanged: JWT auth, movies CRUD, watchlist, history, reviews, Stripe subscriptions with idempotent premium grant.

## What's Implemented (Iteration 3 — Netflix redesign)
### Backend
- Same as iteration-2 (auth, CRUD, watchlist, history, reviews, Stripe, admin stats) — 29/29 pytest passing.
- Added `seed_data.py` with 18 real movies (Sintel, Big Buck Bunny, Tears of Steel, Spring, Sprite Fright, CHARGE, WING IT!, Coffee Run, HERO, Agent 327, Daily Dweebs, Caminandes 2/3, Elephants Dream, Night of the Living Dead [premium], The General, Nosferatu [premium], A Trip to the Moon).
- Auto-seed on first startup if movies collection empty.
- Admin endpoint `POST /api/admin/seed-movies` upserts the catalog idempotently.

### Frontend
- `NetflixHero.jsx` — auto-rotating featured backdrop with framer-motion fade transitions, side-dot navigator, white/grey Netflix-style Play+Info CTAs.
- `MovieRow.jsx` — horizontal scrollable row with hover popover (HoverCard) showing extended movie info, scroll arrows that fade in on hover.
- `HomePage.jsx` — 8 dynamic genre rows (Хүүхэлдэйн, Шинжлэх ухаан, Сонгодог, Адал явдалт, Уран зөгнөлт, Инээдмийн, Аймшгийн) + Top Rated + Continue Watching + Premium banner.
- `MoviesPage.jsx` — landscape grid (16:9) with 6 filters (genre/year/country/language/type/price).
- `MovieDetailPage.jsx` — backdrop hero, Netflix-style buttons, modal player with YouTube/Archive iframe support and auto-open via `?play=1` query param.
- `AdminDashboardPage.jsx` — "Жинхэнэ кино импортлох" button (data-testid=seed-real-btn) calls /admin/seed-movies for one-click catalog reseed.
- `WatchlistPage.jsx` — landscape cards.
- `Navbar.jsx` — glassmorphism, mobile slide menu, search.
- Removed: 3D Hero, FloatingPosters, CinemaRoom, Tilt MovieCard. Kept: ErrorBoundary, Skeleton.

## Validation
- Backend: 29/29 pytest pass (auth, movies CRUD, premium lock, watchlist, history, reviews, subscriptions, admin).
- Frontend (testing agent iteration_3): 14/14 review-request flows PASS:
  - Home loads with 0 page errors, 8 rows render
  - Hero rotation + dots
  - Hover popover after ~600ms
  - Modal player opens with YouTube/Archive iframe (autoplay=1)
  - Premium gating shows correct copy with /subscription link
  - /movies grid shows all 18 seeded movies
  - Subscription page 3 packages + Stripe redirect
  - Admin seed-real-btn works idempotently (count stays 18)
  - Mobile 390x844 responsive

## Backlog
### P1
- Pagination/infinite scroll on /movies
- Forgot password flow
- Email notifications on subscription events
- Dashboard charts (Recharts) for revenue / users over time
### P2
- Multi-language toggle (Mongolian/English)
- Continue-watching auto-update from player time events
- Recommendations based on watch history
- Mobile UI polish (touch swipe gestures on rows)
- Admin batch-import CSV / TMDB integration

## Test Credentials (see /app/memory/test_credentials.md)
- Admin: admin@cinemongolia.mn / Admin@123
- Test user: register on the fly

## Endpoints Summary
- Auth: POST /api/auth/{register,login}; GET /api/auth/me
- Movies: GET/POST /api/movies; GET/PUT/DELETE /api/movies/{id}; POST /api/movies/{id}/view; GET /api/movies/{id}/watch; GET /api/movies/meta/options
- Watchlist: POST/DELETE /api/watchlist/{id}; GET /api/watchlist
- History: POST/GET /api/history
- Reviews: POST/GET /api/movies/{id}/reviews
- Subscriptions: GET /api/subscriptions/packages; POST /api/subscriptions/checkout; GET /api/subscriptions/status/{sid}; POST /api/webhook/stripe
- Admin: GET /api/admin/stats; GET /api/admin/users; POST /api/admin/seed-movies
