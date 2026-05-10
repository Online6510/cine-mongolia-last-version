# CINE MONGOLIA v2 — production-oriented streaming platform

This version removes 3D and focuses on a real premium streaming system: movie CMS, premium catalog UX, recommendation logic, admin content quality score, license safety fields, Stripe checkout, manual payment review, subscriptions, and audit logs.

## What is included

- React CRA frontend with Tailwind, Framer Motion, Inter Tight + Inter style
- FastAPI backend with MongoDB
- JWT authentication and admin protected routes
- Movie catalog, detail page, watchlist, reviews, watch history
- Advanced movie metadata and admin CMS fields
- Admin-only content quality score
- License ownership and expiration fields
- Public curated collections and recommendation endpoints
- Stripe checkout flow when `STRIPE_API_KEY` is configured
- Manual bank transfer payment request flow when Stripe is not configured or not desired
- Admin payment approval that grants Premium without fake success states
- Payment history and subscription history for users

## Local setup

### Windows easiest method

Open PowerShell in the `cinev2-main` folder and run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\START_ALL_WINDOWS.ps1
```

This opens backend and frontend in separate PowerShell windows.

### Backend manually on Windows

```powershell
cd C:\Users\Dell\Downloads\cine_mongolia_mvp_payment_fixed\cinev2-main\backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m uvicorn server:app --host 0.0.0.0 --port 8001 --reload
```

### Frontend manually on Windows

Open a second PowerShell window:

```powershell
cd C:\Users\Dell\Downloads\cine_mongolia_mvp_payment_fixed\cinev2-main\frontend
npm install --legacy-peer-deps
npm start
```

Do not paste markdown fences like ```bash into PowerShell. Paste only the commands.

### macOS/Linux

```bash
cd backend
cp .env.example .env
python -m pip install -r requirements.txt
python -m uvicorn server:app --host 0.0.0.0 --port 8001 --reload
```

```bash
cd frontend
cp .env.example .env
npm install --legacy-peer-deps
npm start
```

Default admin is created from `.env`:

```txt
ADMIN_EMAIL=admin@cinemongolia.mn
ADMIN_PASSWORD=Admin@123
```

Change these before production.

## Payment setup

### Stripe online payment

1. Create a Stripe account.
2. Put your real/test secret key into backend `.env`:

```txt
PAYMENT_PROVIDER=stripe
STRIPE_API_KEY=sk_test_or_live_xxx
```

3. The frontend calls `/api/subscriptions/checkout`.
4. The backend creates the Stripe Checkout session using server-side package prices.
5. Premium is granted only when Stripe status/webhook says `paid`.

No fake success is used. If Stripe key is missing, the UI shows that Stripe is not configured.

### Manual bank transfer payment

Manual payment is enabled by:

```txt
MANUAL_PAYMENT_ENABLED=true
MANUAL_PAYMENT_BANK_NAME=Хаан банк
MANUAL_PAYMENT_ACCOUNT=0000000000
MANUAL_PAYMENT_ACCOUNT_NAME=CINE MONGOLIA
```

Flow:

1. User chooses a plan.
2. User transfers payment to the bank account.
3. User submits a manual payment request.
4. Admin reviews the payment request in Admin Dashboard > Payments.
5. Admin clicks approve.
6. Backend grants Premium and stores a subscription record.

This is production-oriented for offline/local transfer use because it never activates Premium until admin approval.

## Important production notes

Before real launch:

- Replace all test/admin credentials.
- Use a strong `JWT_SECRET`.
- Use real licensed movie content only.
- Configure image/video storage and CDN.
- Configure Stripe webhook on your real backend URL.
- Restrict `CORS_ORIGINS` to your domain.
- Put backend behind HTTPS.
- Add database backups and monitoring.
- Review license fields for every movie.

## Main API additions

- `GET /api/subscriptions/config`
- `POST /api/subscriptions/manual-order`
- `POST /api/subscriptions/manual-order/{payment_id}/screenshot`
- `POST /api/subscriptions/manual-request`
- `GET /api/payments/me`
- `GET /api/subscriptions/me`
- `GET /api/admin/payments`
- `POST /api/admin/users/{user_id}/premium`
- `GET /api/admin/movies`
- `GET /api/movies/collections`
- `GET /api/movies/{movie_id}/similar`
- `GET /api/recommendations/me`



## Frontend AJV error fix
If frontend shows: Cannot find module 'ajv/dist/compile/codegen', run this from cinev2-main:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\FIX_FRONTEND_AJV_WINDOWS.ps1
```

This cleans node_modules/package-lock and installs ajv@8.17.1 + ajv-keywords@5.1.0, which fixes the CRA/CRACO dependency mismatch on Windows/Node 22.
