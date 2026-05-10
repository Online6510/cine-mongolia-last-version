# CINE MONGOLIA MVP Payment Flow

Implemented MVP payment:

**Bank transfer + Order ID + Screenshot upload + Admin Approve / Reject**

## User flow

1. User opens `/subscription`.
2. Backend automatically creates or reuses a pending Order ID.
3. Payment page shows:
   - CINE MONGOLIA — Төлбөр төлөх
   - Багц: Premium
   - Дүн: 19,900₮
   - Төлөх банк: ХААН Банк
   - Дансны дугаар: configured by `.env`
   - Данс эзэмшигч: Э.Тэмүүлэн
   - Гүйлгээний утга: `CM-ORDER-####`
4. User sends bank transfer using Order ID as transaction value.
5. User uploads screenshot.
6. Payment status becomes `pending_review`.
7. Admin approves or rejects.

## Admin flow

Admin Dashboard → Төлбөр:

- Хэрэглэгч
- Багц
- Дүн
- Order ID
- Screenshot харах
- Төлөв
- Approve / Reject

Approve activates Premium. Reject does not activate Premium.

## API endpoints

### User

`POST /api/subscriptions/manual-order`

Creates or reuses a pending payment order.

```json
{ "package_id": "premium" }
```

`POST /api/subscriptions/manual-order/{payment_id}/screenshot`

Uploads payment screenshot.

```json
{
  "payer_name": "User name",
  "phone": "99999999",
  "screenshot_data_url": "data:image/png;base64,...",
  "note": "optional"
}
```

### Admin

`POST /api/admin/payments/{payment_id}/approve`

Approves the payment and activates Premium.

`POST /api/admin/payments/{payment_id}/reject`

Rejects the payment.

```json
{ "reason": "Screenshot / дүн / Order ID тохирохгүй байна" }
```

## Environment variables

```env
PAYMENT_PROVIDER=manual
MANUAL_PAYMENT_ENABLED=true
MANUAL_PAYMENT_BANK_NAME=ХААН Банк
MANUAL_PAYMENT_ACCOUNT=minii dansnii dugaar bna
MANUAL_PAYMENT_ACCOUNT_NAME=Э.Тэмүүлэн
MANUAL_PAYMENT_INSTRUCTIONS=Гүйлгээний утга дээр Order ID кодыг заавал бичнэ үү. Төлбөр төлсний дараа screenshot оруулна. Админ шалгасны дараа эрх идэвхжинэ.
MAX_SCREENSHOT_DATA_URL_SIZE=4500000
```

## Security note

Do not show or request card number, CVV, banking app PIN, OTP, or password. Only show:

- Bank name
- Account number
- Account holder name
- Amount
- Order ID / transaction value
