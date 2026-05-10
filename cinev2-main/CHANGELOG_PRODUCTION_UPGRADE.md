# Production upgrade changelog

## Дутуу байсан гол зүйлс

1. Payment key байхгүй үед backend crash болох эрсдэлтэй байсан.
2. Stripe payment key байхгүй үед хэрэглэгчид ойлгомжтой fallback байхгүй байсан.
3. Manual/bank transfer payment request, admin approve flow байхгүй байсан.
4. User payment history, subscription history харах page байхгүй байсан.
5. Movie metadata production түвшинд хүрээгүй: SEO, license, age rating explanation, quality, editorial flags дутуу байсан.
6. Admin CMS content quality score, missing content warning, license warning дутуу байсан.
7. Public movie collections/recommendation backend endpoint бүрэн биш байсан.
8. Admin payment list, subscription list, premium manual grant дутуу байсан.
9. 3D package dependencies үлдсэн байсан.
10. `REACT_APP_BACKEND_URL` байхгүй үед frontend API URL эвдэрч магадгүй байсан.

## Хийсэн засварууд

### Backend
- Added safe env defaults for `STRIPE_API_KEY` and payment config.
- Added `/api/subscriptions/config`.
- Added real Stripe checkout guard: no fake success when Stripe is missing.
- Added manual bank transfer request flow: `/api/subscriptions/manual-request`.
- Added user payment history: `/api/payments/me`.
- Added user subscription history: `/api/subscriptions/me`.
- Added admin payments: `/api/admin/payments`.
- Added admin subscriptions: `/api/admin/subscriptions`.
- Added admin premium grant: `/api/admin/users/{user_id}/premium`.
- Added advanced movie metadata fields.
- Added content quality score.
- Added license safety fields and private admin-only license data.
- Added `/api/admin/movies` including quality score.
- Added public curated movie collections.
- Added user recommendation endpoint.
- Added similar movies endpoint.
- Added soft archive delete for movies.
- Added audit logs for admin actions.

### Frontend
- Rebuilt Subscription page with Stripe configured/unconfigured state.
- Added manual payment request UI.
- Added Account page with payments and subscriptions.
- Upgraded Home page to use real backend collections.
- Upgraded Movies page filters: genre, year, country, language, type, premium, quality, rating, sort.
- Upgraded Movie Detail page: SEO, metadata, age rating, cast/director/writers/audio/subtitle, similar movies, admin shortcut.
- Rebuilt Admin dashboard tabs: movies, payments, users, subscriptions.
- Added admin content quality display and payment approval button.
- Removed 3D dependencies from `package.json`.
- Added `.env.example` files and production README.

## Payment behavior

- Stripe: Premium activates only when Stripe status/webhook returns `paid`.
- Manual transfer: Premium activates only when admin approves payment.
- Missing payment config: UI shows clear error; no fake success.

## MVP Bank Payment Upgrade

- Added Premium 19,900₮ bank-transfer payment package.
- Added automatic `CM-ORDER-####` generation.
- Added user payment page with bank details, transaction value, and screenshot upload.
- Added screenshot data validation for PNG/JPG/WebP under configured max size.
- Added admin payment approve endpoint.
- Added admin payment reject endpoint with rejection reason.
- Updated admin dashboard payment table with User, Package, Amount, Order ID, Screenshot, Pending status, Approve and Reject actions.
- Updated account payment history to show Order ID, status, amount, screenshot link, and rejection reason.
- Updated `.env.example` for ХААН Банк manual payment MVP.
