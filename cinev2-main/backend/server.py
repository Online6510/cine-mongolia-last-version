from dotenv import load_dotenv
from pathlib import Path

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / ".env")

import os
import re
import uuid
import jwt
import bcrypt
import logging
from datetime import datetime, timezone, timedelta
from typing import Any, Dict, List, Optional, Literal
from urllib.parse import urlparse

from fastapi import FastAPI, APIRouter, HTTPException, Depends, Request, Query
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
from pydantic import BaseModel, Field, EmailStr, ConfigDict

try:
    from emergentintegrations.payments.stripe.checkout import (
        StripeCheckout,
        CheckoutSessionResponse,
        CheckoutStatusResponse,
        CheckoutSessionRequest,
    )
except Exception:  # pragma: no cover - keeps app bootable when optional package is unavailable locally
    StripeCheckout = None
    CheckoutSessionResponse = None
    CheckoutStatusResponse = None
    CheckoutSessionRequest = None

from seed_data import SEED_MOVIES, to_movie_doc

# ----- Config -----
MONGO_URL = os.environ.get("MONGO_URL", "mongodb://localhost:27017")
DB_NAME = os.environ.get("DB_NAME", "cine_mongolia")
JWT_ALGORITHM = "HS256"
JWT_SECRET = os.environ.get("JWT_SECRET", "change-this-jwt-secret-in-production")
STRIPE_API_KEY = os.environ.get("STRIPE_API_KEY", "").strip()
PAYMENT_PROVIDER = os.environ.get("PAYMENT_PROVIDER", "manual").strip().lower()
MANUAL_PAYMENT_ENABLED = os.environ.get("MANUAL_PAYMENT_ENABLED", "true").lower() == "true"
MANUAL_PAYMENT_BANK_NAME = os.environ.get("MANUAL_PAYMENT_BANK_NAME", "ХААН Банк")
MANUAL_PAYMENT_ACCOUNT = os.environ.get("MANUAL_PAYMENT_ACCOUNT", "minii dansnii dugaar bna")
MANUAL_PAYMENT_ACCOUNT_NAME = os.environ.get("MANUAL_PAYMENT_ACCOUNT_NAME", "Э.Тэмүүлэн")
MANUAL_PAYMENT_INSTRUCTIONS = os.environ.get(
    "MANUAL_PAYMENT_INSTRUCTIONS",
    "Гүйлгээний утга дээр Order ID кодыг заавал бичнэ үү. Төлбөр төлсний дараа screenshot оруулна. Админ шалгасны дараа эрх идэвхжинэ.",
)
MAX_SCREENSHOT_DATA_URL_SIZE = int(os.environ.get("MAX_SCREENSHOT_DATA_URL_SIZE", "4500000"))

client = AsyncIOMotorClient(MONGO_URL)
db = client[DB_NAME]

# Server-side package prices. Never trust frontend amount.
SUBSCRIPTION_PACKAGES = {
    # MVP bank-transfer package. Amount is stored server-side; never trust frontend amount.
    "premium": {"name": "Premium", "amount": 19900, "currency": "mnt", "days": 30, "label": "Premium", "recommended": True},
    # Backward-compatible aliases for older UI/tests. They grant the same Premium access.
    "monthly": {"name": "Premium", "amount": 19900, "currency": "mnt", "days": 30, "label": "Premium", "recommended": False, "hidden": True},
    "quarterly": {"name": "Premium", "amount": 19900, "currency": "mnt", "days": 30, "label": "Premium", "recommended": False, "hidden": True},
    "yearly": {"name": "Premium", "amount": 19900, "currency": "mnt", "days": 30, "label": "Premium", "recommended": False, "hidden": True},
}

# ----- App -----
app = FastAPI(title="CINE MONGOLIA API", version="2.0.0")
api = APIRouter(prefix="/api")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("cine")

# ----- Helpers -----
def now_dt() -> datetime:
    return datetime.now(timezone.utc)


def now_iso() -> str:
    return now_dt().isoformat()


def parse_iso(value: Optional[str]) -> Optional[datetime]:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except Exception:
        return None


def hash_password(p: str) -> str:
    return bcrypt.hashpw(p.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(p: str, h: str) -> bool:
    try:
        return bcrypt.checkpw(p.encode("utf-8"), h.encode("utf-8"))
    except Exception:
        return False


def create_access_token(user_id: str, email: str, role: str) -> str:
    payload = {
        "sub": user_id,
        "email": email,
        "role": role,
        "exp": now_dt() + timedelta(days=7),
        "type": "access",
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def slugify(text: str) -> str:
    value = (text or "movie").strip().lower()
    value = re.sub(r"[^\w\u0400-\u04FF\s-]", "", value, flags=re.UNICODE)
    value = re.sub(r"[\s_]+", "-", value)
    value = re.sub(r"-+", "-", value).strip("-")
    return value or f"movie-{uuid.uuid4().hex[:8]}"


def format_mnt(amount: int | float) -> str:
    try:
        return f"{int(amount):,}₮"
    except Exception:
        return f"{amount}₮"


def make_bank_info(order_id: str, pkg: dict) -> dict:
    return {
        "title": "CINE MONGOLIA — Төлбөр төлөх",
        "package": pkg.get("name", "Premium"),
        "amount": pkg.get("amount"),
        "amount_display": format_mnt(pkg.get("amount", 0)),
        "currency": pkg.get("currency", "mnt"),
        "bank_name": MANUAL_PAYMENT_BANK_NAME,
        "account": MANUAL_PAYMENT_ACCOUNT,
        "account_name": MANUAL_PAYMENT_ACCOUNT_NAME,
        "order_id": order_id,
        "transaction_value": order_id,
        "warning": [
            "Гүйлгээний утга дээр дээрх кодыг заавал бичнэ үү.",
            "Төлбөр төлсний дараа screenshot оруулна уу.",
            "Админ шалгасны дараа таны эрх идэвхжинэ.",
        ],
        "safe_notice": "Зөвхөн банкны нэр, дансны дугаар, данс эзэмшигч, төлөх дүн, гүйлгээний утга харуулна. Картын дугаар, CVV, банкны аппын код шаардахгүй.",
    }


def validate_screenshot_data_url(value: str) -> str:
    data = (value or "").strip()
    if not data:
        raise HTTPException(status_code=400, detail="Төлбөрийн screenshot заавал оруулна уу")
    if len(data) > MAX_SCREENSHOT_DATA_URL_SIZE:
        raise HTTPException(status_code=400, detail="Screenshot файл хэт том байна. 3MB-аас бага зураг оруулна уу")
    if not re.match(r"^data:image/(png|jpeg|jpg|webp);base64,", data, flags=re.IGNORECASE):
        raise HTTPException(status_code=400, detail="Screenshot зөвхөн PNG/JPG/WebP зураг байх ёстой")
    return data


async def generate_order_id() -> str:
    for _ in range(30):
        code = f"CM-ORDER-{uuid.uuid4().int % 10000:04d}"
        if not await db.payment_transactions.find_one({"order_id": code}):
            return code
    return f"CM-ORDER-{uuid.uuid4().hex[:8].upper()}"


def is_active_premium(user: dict) -> bool:
    exp = parse_iso(user.get("premium_expires_at"))
    return bool(exp and exp > now_dt())


def quality_score(movie: dict) -> dict:
    checks = [
        ("poster", bool(movie.get("poster_url"))),
        ("backdrop", bool(movie.get("backdrop_url"))),
        ("trailer", bool(movie.get("trailer_url"))),
        ("description", len(movie.get("description") or movie.get("full_description") or "") >= 120),
        ("genres", bool(movie.get("genres"))),
        ("cast", bool(movie.get("cast"))),
        ("director", bool(movie.get("director"))),
        ("duration", bool(movie.get("duration"))),
        ("age_rating", bool(movie.get("age_rating"))),
        ("seo", bool(movie.get("seo_title") and movie.get("seo_description"))),
        ("video", bool(movie.get("video_url"))),
        ("subtitle", bool(movie.get("subtitle_languages") or movie.get("subtitle_files"))),
    ]
    passed = [name for name, ok in checks if ok]
    missing = [name for name, ok in checks if not ok]
    percent = round((len(passed) / len(checks)) * 100)
    if percent >= 90:
        label = "Excellent"
    elif percent >= 70:
        label = "Good"
    elif percent >= 45:
        label = "Needs improvement"
    else:
        label = "Incomplete"
    return {"percent": percent, "label": label, "passed": passed, "missing": missing}


def normalize_movie_doc(doc: dict, *, include_admin: bool = False) -> dict:
    doc = dict(doc or {})
    doc.pop("_id", None)
    title = doc.get("title") or doc.get("title_mn") or "Untitled"
    doc.setdefault("id", str(uuid.uuid4()))
    doc.setdefault("title", title)
    doc.setdefault("title_mn", doc.get("title"))
    doc.setdefault("title_en", doc.get("title", ""))
    doc.setdefault("slug", slugify(doc.get("title_mn") or doc.get("title")))
    doc.setdefault("description", doc.get("short_description") or doc.get("full_description") or "")
    doc.setdefault("short_description", (doc.get("description") or "")[:180])
    doc.setdefault("full_description", doc.get("description") or "")
    doc.setdefault("poster_url", "")
    doc.setdefault("backdrop_url", doc.get("poster_url", ""))
    doc.setdefault("mobile_backdrop_url", doc.get("backdrop_url", ""))
    doc.setdefault("trailer_url", "")
    doc.setdefault("teaser_url", "")
    doc.setdefault("video_url", "")
    doc.setdefault("year", 2024)
    doc.setdefault("release_year", doc.get("year", 2024))
    doc.setdefault("duration", 0)
    doc.setdefault("duration_minutes", doc.get("duration", 0))
    doc.setdefault("rating", 0.0)
    doc.setdefault("age_rating", "13+")
    doc.setdefault("age_rating_explanation", "Насны ангиллыг админ баталгаажуулна.")
    doc.setdefault("genres", [])
    doc.setdefault("subgenres", [])
    doc.setdefault("country", "Mongolia")
    doc.setdefault("language", "Mongolian")
    doc.setdefault("type", "movie")
    doc.setdefault("is_premium", False)
    doc.setdefault("subscription_plan_required", "premium")
    doc.setdefault("featured", False)
    doc.setdefault("is_trending", False)
    doc.setdefault("is_new_release", False)
    doc.setdefault("is_editors_pick", False)
    doc.setdefault("is_mongolian_classic", False)
    doc.setdefault("is_family_friendly", False)
    doc.setdefault("is_hidden_gem", False)
    doc.setdefault("is_coming_soon", False)
    doc.setdefault("recommended_for_weekend", False)
    doc.setdefault("top_rated", False)
    doc.setdefault("cast", [])
    doc.setdefault("director", "")
    doc.setdefault("writers", [])
    doc.setdefault("production_company", "")
    doc.setdefault("quality", "HD")
    doc.setdefault("audio_languages", [doc.get("language", "Mongolian")])
    doc.setdefault("subtitle_languages", [])
    doc.setdefault("subtitle_files", [])
    doc.setdefault("thumbnail_gallery", [])
    doc.setdefault("vertical_poster_url", doc.get("poster_url", ""))
    doc.setdefault("horizontal_poster_url", doc.get("backdrop_url", ""))
    doc.setdefault("is_downloadable", False)
    doc.setdefault("is_mongolian", doc.get("country") == "Mongolia")
    doc.setdefault("status", "published")
    doc.setdefault("publish_status", doc.get("status", "published"))
    doc.setdefault("publish_at", None)
    doc.setdefault("release_status", "released")
    doc.setdefault("views", 0)
    doc.setdefault("completion_rate", 0.0)
    doc.setdefault("seo_title", f"{doc.get('title_mn') or doc.get('title')} · CINE MONGOLIA")
    doc.setdefault("seo_description", (doc.get("description") or "")[:155])
    doc.setdefault("seo_keywords", [])
    doc.setdefault("opengraph_image", doc.get("backdrop_url") or doc.get("poster_url", ""))
    doc.setdefault("canonical_slug", doc.get("slug"))
    doc.setdefault("created_at", now_iso())
    doc.setdefault("updated_at", doc.get("created_at"))
    if include_admin:
        doc.setdefault("license_status", "unknown")
        doc.setdefault("license_owner", "")
        doc.setdefault("license_start_date", None)
        doc.setdefault("license_end_date", None)
        doc.setdefault("distribution_rights_note", "")
        doc.setdefault("internal_admin_notes", "")
        doc["content_quality"] = quality_score(doc)
    else:
        for key in [
            "license_status", "license_owner", "license_start_date", "license_end_date",
            "distribution_rights_note", "internal_admin_notes",
        ]:
            doc.pop(key, None)
    return doc


def prepare_movie_for_db(payload: dict, existing: Optional[dict] = None) -> dict:
    doc = dict(payload or {})
    title = doc.get("title") or doc.get("title_mn") or (existing or {}).get("title") or "Untitled"
    doc["title"] = title
    doc["title_mn"] = doc.get("title_mn") or title
    doc["slug"] = doc.get("slug") or slugify(doc.get("title_mn") or title)
    doc["year"] = int(doc.get("year") or doc.get("release_year") or 2024)
    doc["release_year"] = doc.get("release_year") or doc["year"]
    doc["duration"] = int(doc.get("duration") or doc.get("duration_minutes") or 0)
    doc["duration_minutes"] = doc.get("duration_minutes") or doc["duration"]
    doc["rating"] = float(doc.get("rating") or 0)
    doc["genres"] = [g for g in (doc.get("genres") or []) if g]
    doc["cast"] = [c for c in (doc.get("cast") or []) if c]
    doc["writers"] = [w for w in (doc.get("writers") or []) if w]
    doc["updated_at"] = now_iso()
    return normalize_movie_doc(doc, include_admin=True)


def public_movie_query() -> dict:
    # Existing seeded movies without status stay visible.
    return {
        "$and": [
            {"$or": [{"status": {"$exists": False}}, {"status": "published"}, {"publish_status": "published"}]},
            {"$or": [{"license_status": {"$exists": False}}, {"license_status": {"$ne": "expired"}}]},
        ]
    }


async def audit_log(admin: dict, action: str, entity_type: str, entity_id: str, details: Optional[dict] = None):
    if not admin:
        return
    await db.audit_logs.insert_one({
        "id": str(uuid.uuid4()),
        "admin_id": admin.get("id"),
        "admin_email": admin.get("email"),
        "action": action,
        "entity_type": entity_type,
        "entity_id": entity_id,
        "details": details or {},
        "created_at": now_iso(),
    })


async def grant_premium(user_id: str, package_id: str, *, source: str, payment_id: Optional[str] = None, admin_id: Optional[str] = None) -> dict:
    pkg = SUBSCRIPTION_PACKAGES.get(package_id)
    if not pkg:
        raise HTTPException(status_code=400, detail="Багц олдсонгүй")
    user_doc = await db.users.find_one({"id": user_id})
    if not user_doc:
        raise HTTPException(status_code=404, detail="Хэрэглэгч олдсонгүй")
    current = parse_iso(user_doc.get("premium_expires_at"))
    base_dt = current if current and current > now_dt() else now_dt()
    new_expiry = (base_dt + timedelta(days=int(pkg["days"]))).isoformat()
    await db.users.update_one({"id": user_id}, {"$set": {"premium_expires_at": new_expiry}})
    sub = {
        "id": str(uuid.uuid4()),
        "user_id": user_id,
        "package_id": package_id,
        "amount": pkg["amount"],
        "currency": pkg["currency"],
        "source": source,
        "payment_id": payment_id,
        "admin_id": admin_id,
        "starts_at": now_iso(),
        "expires_at": new_expiry,
        "created_at": now_iso(),
    }
    await db.subscriptions.insert_one(sub)
    return {"premium_expires_at": new_expiry, "subscription": sub}


# ----- Models -----
class UserRegister(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)
    name: str = Field(min_length=1)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserPublic(BaseModel):
    id: str
    email: EmailStr
    name: str
    role: str
    is_premium: bool = False
    premium_expires_at: Optional[str] = None
    created_at: str


class AuthResponse(BaseModel):
    user: UserPublic
    token: str


class MovieIn(BaseModel):
    model_config = ConfigDict(extra="allow")

    title: str = ""
    title_mn: Optional[str] = None
    title_en: Optional[str] = ""
    slug: Optional[str] = None
    description: str = ""
    short_description: str = ""
    full_description: str = ""
    poster_url: str = ""
    backdrop_url: str = ""
    mobile_backdrop_url: str = ""
    trailer_url: str = ""
    teaser_url: str = ""
    video_url: str = ""
    year: int = 2024
    release_year: Optional[int] = None
    duration: int = 0
    duration_minutes: Optional[int] = None
    rating: float = 0.0
    age_rating: str = "13+"
    age_rating_explanation: str = ""
    genres: List[str] = []
    subgenres: List[str] = []
    country: str = "Mongolia"
    language: str = "Mongolian"
    type: Literal["movie", "series"] = "movie"
    is_premium: bool = False
    subscription_plan_required: str = "premium"
    featured: bool = False
    is_trending: bool = False
    is_new_release: bool = False
    is_editors_pick: bool = False
    is_mongolian_classic: bool = False
    is_family_friendly: bool = False
    is_hidden_gem: bool = False
    is_coming_soon: bool = False
    recommended_for_weekend: bool = False
    top_rated: bool = False
    cast: List[str] = []
    director: str = ""
    writers: List[str] = []
    production_company: str = ""
    quality: str = "HD"
    audio_languages: List[str] = []
    subtitle_languages: List[str] = []
    subtitle_files: List[dict] = []
    thumbnail_gallery: List[str] = []
    vertical_poster_url: str = ""
    horizontal_poster_url: str = ""
    is_downloadable: bool = False
    is_mongolian: bool = False
    status: Literal["draft", "scheduled", "published", "archived"] = "published"
    publish_status: Optional[str] = None
    publish_at: Optional[str] = None
    release_status: str = "released"
    seo_title: str = ""
    seo_description: str = ""
    seo_keywords: List[str] = []
    opengraph_image: str = ""
    canonical_slug: str = ""
    license_status: str = "unknown"
    license_owner: str = ""
    license_start_date: Optional[str] = None
    license_end_date: Optional[str] = None
    distribution_rights_note: str = ""
    internal_admin_notes: str = ""


class ReviewIn(BaseModel):
    rating: int = Field(ge=1, le=10)
    comment: str = ""


class WatchHistoryIn(BaseModel):
    movie_id: str
    progress: float = 0.0
    duration: float = 0.0


class CheckoutRequest(BaseModel):
    package_id: str = "premium"
    origin_url: str


class ManualOrderRequest(BaseModel):
    package_id: str = "premium"


class ManualPaymentRequest(BaseModel):
    package_id: str = "premium"
    payer_name: str = Field(min_length=1)
    phone: Optional[str] = ""
    payment_reference: Optional[str] = ""
    screenshot_data_url: Optional[str] = ""
    note: Optional[str] = ""


class ManualScreenshotUploadRequest(BaseModel):
    payer_name: str = Field(min_length=1)
    phone: Optional[str] = ""
    screenshot_data_url: str
    note: Optional[str] = ""


class PaymentRejectRequest(BaseModel):
    reason: Optional[str] = ""


class PremiumGrantRequest(BaseModel):
    package_id: str = "premium"
    payment_id: Optional[str] = None
    note: Optional[str] = ""


class RoleUpdateRequest(BaseModel):
    role: Literal["user", "admin"]


# ----- Auth dependency -----
async def get_current_user(request: Request) -> dict:
    token = None
    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        token = auth_header[7:]
    if not token:
        token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(status_code=401, detail="Нэвтрэх шаардлагатай")
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token хугацаа дууссан")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Token буруу")
    user = await db.users.find_one({"id": payload["sub"]}, {"_id": 0, "password_hash": 0})
    if not user:
        raise HTTPException(status_code=401, detail="Хэрэглэгч олдсонгүй")
    user["is_premium"] = is_active_premium(user)
    return user


async def require_admin(user: dict = Depends(get_current_user)) -> dict:
    if user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Админ эрх шаардлагатай")
    return user


async def get_optional_user(request: Request) -> Optional[dict]:
    try:
        return await get_current_user(request)
    except HTTPException:
        return None


def to_public_user(u: dict) -> UserPublic:
    return UserPublic(
        id=u["id"],
        email=u["email"],
        name=u["name"],
        role=u["role"],
        is_premium=is_active_premium(u),
        premium_expires_at=u.get("premium_expires_at"),
        created_at=u["created_at"],
    )


# ----- Auth endpoints -----
@api.post("/auth/register", response_model=AuthResponse)
async def register(payload: UserRegister):
    email = payload.email.lower()
    if await db.users.find_one({"email": email}):
        raise HTTPException(status_code=400, detail="И-мэйл бүртгэгдсэн байна")
    user_doc = {
        "id": str(uuid.uuid4()),
        "email": email,
        "name": payload.name,
        "password_hash": hash_password(payload.password),
        "role": "user",
        "premium_expires_at": None,
        "created_at": now_iso(),
    }
    await db.users.insert_one(user_doc)
    user_doc.pop("_id", None)
    user_doc.pop("password_hash", None)
    token = create_access_token(user_doc["id"], email, "user")
    return AuthResponse(user=to_public_user(user_doc), token=token)


@api.post("/auth/login", response_model=AuthResponse)
async def login(payload: UserLogin):
    email = payload.email.lower()
    user = await db.users.find_one({"email": email})
    if not user or not verify_password(payload.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="И-мэйл эсвэл нууц үг буруу")
    token = create_access_token(user["id"], email, user["role"])
    user.pop("_id", None)
    user.pop("password_hash", None)
    return AuthResponse(user=to_public_user(user), token=token)


@api.get("/auth/me", response_model=UserPublic)
async def me(user: dict = Depends(get_current_user)):
    return to_public_user(user)


# ----- Public movie/meta endpoints -----
@api.get("/movies/meta/options")
async def filter_options():
    base = public_movie_query()
    genres = await db.movies.distinct("genres", base)
    years = await db.movies.distinct("year", base)
    countries = await db.movies.distinct("country", base)
    languages = await db.movies.distinct("language", base)
    qualities = await db.movies.distinct("quality", base)
    return {
        "genres": sorted([g for g in genres if g]),
        "years": sorted([y for y in years if y], reverse=True),
        "countries": sorted([c for c in countries if c]),
        "languages": sorted([l for l in languages if l]),
        "qualities": sorted([q for q in qualities if q]),
    }


@api.get("/search/suggest")
async def search_suggest(q: str = Query(..., min_length=1), limit: int = 8):
    search = {"$or": [
        {"title": {"$regex": q, "$options": "i"}},
        {"title_mn": {"$regex": q, "$options": "i"}},
        {"director": {"$regex": q, "$options": "i"}},
        {"cast": {"$regex": q, "$options": "i"}},
    ]}
    query = {"$and": [public_movie_query(), search]}
    docs = await db.movies.find(query, {"_id": 0}).sort("views", -1).limit(limit).to_list(limit)
    return [normalize_movie_doc(d) for d in docs]


@api.get("/movies/collections")
async def movie_collections(limit: int = 12, user: Optional[dict] = Depends(get_optional_user)):
    return await build_collections(user=user, limit=limit)


@api.get("/public/movies/collections")
async def public_movie_collections(limit: int = 12):
    return await build_collections(user=None, limit=limit)


async def build_collections(user: Optional[dict] = None, limit: int = 12):
    base = public_movie_query()

    async def find(extra: dict = None, sort=None):
        q = {"$and": [base, extra or {}]}
        cursor = db.movies.find(q, {"_id": 0})
        if sort:
            cursor = cursor.sort(sort)
        else:
            cursor = cursor.sort("created_at", -1)
        return [normalize_movie_doc(d) for d in await cursor.limit(limit).to_list(limit)]

    out = {
        "new_releases": await find({"$or": [{"is_new_release": True}, {"year": {"$gte": now_dt().year - 2}}]}, [("year", -1), ("created_at", -1)]),
        "trending": await find({}, [("views", -1), ("rating", -1)]),
        "mongolian": await find({"$or": [{"is_mongolian": True}, {"country": {"$regex": "Mongolia|Монгол", "$options": "i"}}]}),
        "premium": await find({"is_premium": True}),
        "family": await find({"$or": [{"is_family_friendly": True}, {"age_rating": {"$in": ["G", "PG", "6+", "8+", "13+"]}}]}),
        "classics": await find({"$or": [{"is_mongolian_classic": True}, {"genres": "Сонгодог"}, {"year": {"$lte": 1980}}]}, [("year", 1)]),
        "weekend": await find({"$or": [{"recommended_for_weekend": True}, {"genres": {"$in": ["Адал явдалт", "Инээдмийн", "Уран зөгнөлт"]}}]}),
        "top_rated": await find({}, [("rating", -1), ("views", -1)]),
        "coming_soon": await find({"$or": [{"is_coming_soon": True}, {"release_status": "coming_soon"}]}),
    }
    if user:
        out["continue_watching"] = await get_user_history_movies(user["id"], limit=limit)
        out["recommended"] = await recommend_for_user(user["id"], limit=limit)
    else:
        out["continue_watching"] = []
        out["recommended"] = out["top_rated"][:limit]
    return out


@api.get("/movies")
async def list_movies(
    q: Optional[str] = None,
    genre: Optional[str] = None,
    year: Optional[int] = None,
    country: Optional[str] = None,
    language: Optional[str] = None,
    type: Optional[str] = None,
    is_premium: Optional[bool] = None,
    featured: Optional[bool] = None,
    quality: Optional[str] = None,
    rating_min: Optional[float] = None,
    sort: str = "newest",
    skip: int = 0,
    limit: int = 60,
):
    filters: List[dict] = [public_movie_query()]
    if q:
        filters.append({"$or": [
            {"title": {"$regex": q, "$options": "i"}},
            {"title_mn": {"$regex": q, "$options": "i"}},
            {"director": {"$regex": q, "$options": "i"}},
            {"cast": {"$regex": q, "$options": "i"}},
            {"genres": {"$regex": q, "$options": "i"}},
        ]})
    if genre:
        filters.append({"genres": genre})
    if year:
        filters.append({"year": year})
    if country:
        filters.append({"country": country})
    if language:
        filters.append({"language": language})
    if type:
        filters.append({"type": type})
    if is_premium is not None:
        filters.append({"is_premium": is_premium})
    if featured is not None:
        filters.append({"featured": featured})
    if quality:
        filters.append({"quality": quality})
    if rating_min is not None:
        filters.append({"rating": {"$gte": rating_min}})
    query = {"$and": filters}
    sort_map = {
        "newest": [("created_at", -1)],
        "year": [("year", -1)],
        "trending": [("views", -1), ("rating", -1)],
        "top_rated": [("rating", -1), ("views", -1)],
        "most_watched": [("views", -1)],
        "recommended": [("featured", -1), ("rating", -1), ("views", -1)],
    }
    cursor = db.movies.find(query, {"_id": 0}).sort(sort_map.get(sort, sort_map["newest"])).skip(max(skip, 0)).limit(min(limit, 200))
    docs = await cursor.to_list(min(limit, 200))
    return [normalize_movie_doc(d) for d in docs]


@api.get("/movies/{movie_id}/similar")
async def similar_movies(movie_id: str, limit: int = 12):
    movie = await db.movies.find_one({"id": movie_id}, {"_id": 0})
    if not movie:
        raise HTTPException(status_code=404, detail="Кино олдсонгүй")
    filters = [{"id": {"$ne": movie_id}}, public_movie_query()]
    ors = []
    if movie.get("genres"):
        ors.append({"genres": {"$in": movie.get("genres", [])}})
    if movie.get("director"):
        ors.append({"director": movie["director"]})
    if movie.get("cast"):
        ors.append({"cast": {"$in": movie.get("cast", [])}})
    if ors:
        filters.append({"$or": ors})
    docs = await db.movies.find({"$and": filters}, {"_id": 0}).sort([("rating", -1), ("views", -1)]).limit(limit).to_list(limit)
    return [normalize_movie_doc(d) for d in docs]


@api.get("/movies/{movie_id}")
async def get_movie(movie_id: str):
    doc = await db.movies.find_one({"id": movie_id}, {"_id": 0})
    if not doc:
        raise HTTPException(status_code=404, detail="Кино олдсонгүй")
    if normalize_movie_doc(doc).get("status") not in (None, "published"):
        raise HTTPException(status_code=404, detail="Кино нийтлэгдээгүй байна")
    return normalize_movie_doc(doc)


@api.post("/movies/{movie_id}/view")
async def record_view(movie_id: str):
    await db.movies.update_one({"id": movie_id}, {"$inc": {"views": 1}, "$set": {"last_viewed_at": now_iso()}})
    return {"ok": True}


# ----- Watch with premium lock -----
@api.get("/movies/{movie_id}/watch")
async def watch_movie(movie_id: str, user: dict = Depends(get_current_user)):
    doc = await db.movies.find_one({"id": movie_id}, {"_id": 0})
    if not doc:
        raise HTTPException(status_code=404, detail="Кино олдсонгүй")
    doc = normalize_movie_doc(doc)
    if doc.get("status") != "published" and user.get("role") != "admin":
        raise HTTPException(status_code=404, detail="Кино нийтлэгдээгүй байна")
    if doc.get("is_premium") and not user.get("is_premium") and user.get("role") != "admin":
        raise HTTPException(status_code=402, detail="Premium захиалга шаардлагатай")
    await db.movies.update_one({"id": movie_id}, {"$inc": {"views": 1}})
    await db.watch_history.update_one(
        {"user_id": user["id"], "movie_id": movie_id},
        {"$set": {"user_id": user["id"], "movie_id": movie_id, "progress": 0, "duration": doc.get("duration", 0), "updated_at": now_iso()}},
        upsert=True,
    )
    return {"video_url": doc.get("video_url", ""), "title": doc.get("title_mn") or doc.get("title")}


# ----- Watchlist/history/reviews -----
@api.post("/watchlist/{movie_id}")
async def add_watchlist(movie_id: str, user: dict = Depends(get_current_user)):
    movie = await db.movies.find_one({"id": movie_id}, {"_id": 0})
    if not movie:
        raise HTTPException(status_code=404, detail="Кино олдсонгүй")
    await db.watchlist.update_one(
        {"user_id": user["id"], "movie_id": movie_id},
        {"$set": {"user_id": user["id"], "movie_id": movie_id, "added_at": now_iso()}},
        upsert=True,
    )
    return {"ok": True}


@api.delete("/watchlist/{movie_id}")
async def remove_watchlist(movie_id: str, user: dict = Depends(get_current_user)):
    await db.watchlist.delete_one({"user_id": user["id"], "movie_id": movie_id})
    return {"ok": True}


@api.get("/watchlist")
async def get_watchlist(user: dict = Depends(get_current_user)):
    items = await db.watchlist.find({"user_id": user["id"]}, {"_id": 0}).sort("added_at", -1).to_list(200)
    movie_ids = [i["movie_id"] for i in items]
    if not movie_ids:
        return []
    docs = await db.movies.find({"$and": [public_movie_query(), {"id": {"$in": movie_ids}}]}, {"_id": 0}).to_list(200)
    by_id = {m["id"]: normalize_movie_doc(m) for m in docs}
    return [by_id[mid] for mid in movie_ids if mid in by_id]


@api.post("/history")
async def update_history(payload: WatchHistoryIn, user: dict = Depends(get_current_user)):
    await db.watch_history.update_one(
        {"user_id": user["id"], "movie_id": payload.movie_id},
        {"$set": {
            "user_id": user["id"],
            "movie_id": payload.movie_id,
            "progress": payload.progress,
            "duration": payload.duration,
            "completed": bool(payload.duration and payload.progress >= payload.duration * 0.9),
            "updated_at": now_iso(),
        }},
        upsert=True,
    )
    return {"ok": True}


async def get_user_history_movies(user_id: str, limit: int = 50):
    items = await db.watch_history.find({"user_id": user_id}, {"_id": 0}).sort("updated_at", -1).limit(limit).to_list(limit)
    movie_ids = [i["movie_id"] for i in items]
    if not movie_ids:
        return []
    movies = await db.movies.find({"id": {"$in": movie_ids}}, {"_id": 0}).to_list(limit)
    movies_by_id = {m["id"]: normalize_movie_doc(m) for m in movies}
    out = []
    for it in items:
        m = movies_by_id.get(it["movie_id"])
        if m:
            out.append({**m, "progress": it.get("progress", 0), "duration_watched": it.get("duration", 0), "updated_at": it.get("updated_at")})
    return out


@api.get("/history")
async def get_history(user: dict = Depends(get_current_user)):
    return await get_user_history_movies(user["id"], limit=50)


async def recommend_for_user(user_id: str, limit: int = 12):
    history = await db.watch_history.find({"user_id": user_id}, {"_id": 0}).sort("updated_at", -1).limit(50).to_list(50)
    watchlist = await db.watchlist.find({"user_id": user_id}, {"_id": 0}).limit(100).to_list(100)
    seen_ids = list({*[h["movie_id"] for h in history], *[w["movie_id"] for w in watchlist]})
    seen_movies = await db.movies.find({"id": {"$in": seen_ids}}, {"_id": 0}).to_list(100) if seen_ids else []
    preferred_genres = []
    preferred_cast = []
    directors = []
    for m in seen_movies:
        preferred_genres.extend(m.get("genres", []))
        preferred_cast.extend(m.get("cast", []))
        if m.get("director"):
            directors.append(m["director"])
    ors = []
    if preferred_genres:
        ors.append({"genres": {"$in": list(set(preferred_genres))}})
    if preferred_cast:
        ors.append({"cast": {"$in": list(set(preferred_cast))}})
    if directors:
        ors.append({"director": {"$in": list(set(directors))}})
    filters = [public_movie_query(), {"id": {"$nin": seen_ids}}]
    if ors:
        filters.append({"$or": ors})
    docs = await db.movies.find({"$and": filters}, {"_id": 0}).sort([("rating", -1), ("views", -1)]).limit(limit).to_list(limit)
    if len(docs) < limit:
        more = await db.movies.find({"$and": [public_movie_query(), {"id": {"$nin": seen_ids + [d["id"] for d in docs]}}]}, {"_id": 0}).sort([("views", -1), ("rating", -1)]).limit(limit - len(docs)).to_list(limit - len(docs))
        docs.extend(more)
    return [normalize_movie_doc(d) for d in docs]


@api.get("/recommendations/me")
async def recommendations_me(limit: int = 12, user: dict = Depends(get_current_user)):
    return await recommend_for_user(user["id"], limit=limit)


@api.post("/movies/{movie_id}/reviews")
async def add_review(movie_id: str, payload: ReviewIn, user: dict = Depends(get_current_user)):
    movie = await db.movies.find_one({"id": movie_id})
    if not movie:
        raise HTTPException(status_code=404, detail="Кино олдсонгүй")
    doc = {
        "id": str(uuid.uuid4()),
        "movie_id": movie_id,
        "user_id": user["id"],
        "user_name": user["name"],
        "rating": payload.rating,
        "comment": payload.comment,
        "status": "published",
        "created_at": now_iso(),
    }
    await db.reviews.insert_one(doc)
    doc.pop("_id", None)
    ratings = await db.reviews.aggregate([
        {"$match": {"movie_id": movie_id, "status": "published"}},
        {"$group": {"_id": None, "avg": {"$avg": "$rating"}, "count": {"$sum": 1}}},
    ]).to_list(1)
    if ratings:
        await db.movies.update_one({"id": movie_id}, {"$set": {"rating": round(float(ratings[0]["avg"]), 1), "review_count": ratings[0]["count"]}})
    return doc


@api.get("/movies/{movie_id}/reviews")
async def list_reviews(movie_id: str):
    docs = await db.reviews.find({"movie_id": movie_id, "status": {"$ne": "hidden"}}, {"_id": 0}).sort("created_at", -1).to_list(100)
    return docs


# ----- Subscriptions / Payments -----
@api.get("/subscriptions/config")
async def subscriptions_config():
    return {
        "packages": SUBSCRIPTION_PACKAGES,
        "provider": PAYMENT_PROVIDER,
        "stripe_configured": bool(STRIPE_API_KEY),
        "manual_payment_enabled": MANUAL_PAYMENT_ENABLED,
        "manual_payment": {
            "bank_name": MANUAL_PAYMENT_BANK_NAME,
            "account": MANUAL_PAYMENT_ACCOUNT,
            "account_name": MANUAL_PAYMENT_ACCOUNT_NAME,
            "instructions": MANUAL_PAYMENT_INSTRUCTIONS,
        } if MANUAL_PAYMENT_ENABLED else None,
    }


@api.get("/subscriptions/packages")
async def get_packages():
    return SUBSCRIPTION_PACKAGES


def ensure_stripe_ready():
    if PAYMENT_PROVIDER != "stripe":
        raise HTTPException(status_code=503, detail="Stripe payment provider идэвхгүй байна")
    if not STRIPE_API_KEY or not StripeCheckout or not CheckoutSessionRequest:
        raise HTTPException(status_code=503, detail="Stripe тохиргоо дутуу байна. STRIPE_API_KEY тохируулна уу.")


@api.post("/subscriptions/checkout")
async def create_checkout(payload: CheckoutRequest, request: Request, user: dict = Depends(get_current_user)):
    ensure_stripe_ready()
    parsed_origin = urlparse(payload.origin_url)
    if parsed_origin.scheme not in {"http", "https"}:
        raise HTTPException(status_code=400, detail="origin_url буруу байна")
    pkg = SUBSCRIPTION_PACKAGES.get(payload.package_id)
    if not pkg:
        raise HTTPException(status_code=400, detail="Багц олдсонгүй")
    host_url = str(request.base_url)
    webhook_url = f"{host_url}api/webhook/stripe"
    stripe_checkout = StripeCheckout(api_key=STRIPE_API_KEY, webhook_url=webhook_url)
    success_url = f"{payload.origin_url.rstrip('/')}/subscription/success?session_id={{CHECKOUT_SESSION_ID}}"
    cancel_url = f"{payload.origin_url.rstrip('/')}/subscription"
    metadata = {"user_id": user["id"], "email": user["email"], "package_id": payload.package_id, "days": str(pkg["days"])}
    req = CheckoutSessionRequest(
        amount=float(pkg["amount"]),
        currency=pkg["currency"],
        success_url=success_url,
        cancel_url=cancel_url,
        metadata=metadata,
    )
    session: CheckoutSessionResponse = await stripe_checkout.create_checkout_session(req)
    tx = {
        "id": str(uuid.uuid4()),
        "session_id": session.session_id,
        "provider": "stripe",
        "user_id": user["id"],
        "email": user["email"],
        "package_id": payload.package_id,
        "amount": pkg["amount"],
        "currency": pkg["currency"],
        "metadata": metadata,
        "payment_status": "initiated",
        "status": "open",
        "created_at": now_iso(),
        "updated_at": now_iso(),
    }
    await db.payment_transactions.insert_one(tx)
    return {"url": session.url, "session_id": session.session_id, "configured": True}


@api.post("/subscriptions/manual-order")
async def create_manual_order(payload: ManualOrderRequest, user: dict = Depends(get_current_user)):
    if not MANUAL_PAYMENT_ENABLED:
        raise HTTPException(status_code=503, detail="Manual payment идэвхгүй байна")
    pkg = SUBSCRIPTION_PACKAGES.get(payload.package_id)
    if not pkg:
        raise HTTPException(status_code=400, detail="Багц олдсонгүй")

    existing = await db.payment_transactions.find_one(
        {
            "provider": "manual",
            "user_id": user["id"],
            "package_id": payload.package_id,
            "payment_status": {"$in": ["awaiting_screenshot", "pending_review"]},
        },
        {"_id": 0},
    )
    if existing:
        return {"ok": True, "transaction": existing, "bank_info": make_bank_info(existing["order_id"], pkg), "reused": True}

    order_id = await generate_order_id()
    tx = {
        "id": str(uuid.uuid4()),
        "order_id": order_id,
        "provider": "manual",
        "user_id": user["id"],
        "email": user["email"],
        "user_name": user.get("name"),
        "package_id": payload.package_id,
        "package_name": pkg["name"],
        "amount": pkg["amount"],
        "currency": pkg["currency"],
        "bank_name": MANUAL_PAYMENT_BANK_NAME,
        "bank_account": MANUAL_PAYMENT_ACCOUNT,
        "bank_account_name": MANUAL_PAYMENT_ACCOUNT_NAME,
        "payment_reference": order_id,
        "payment_status": "awaiting_screenshot",
        "status": "waiting_for_user_screenshot",
        "created_at": now_iso(),
        "updated_at": now_iso(),
    }
    await db.payment_transactions.insert_one(tx)
    tx.pop("_id", None)
    return {"ok": True, "transaction": tx, "bank_info": make_bank_info(order_id, pkg), "reused": False}


@api.post("/subscriptions/manual-order/{payment_id}/screenshot")
async def upload_manual_screenshot(payment_id: str, payload: ManualScreenshotUploadRequest, user: dict = Depends(get_current_user)):
    tx = await db.payment_transactions.find_one({"id": payment_id, "provider": "manual"})
    if not tx:
        raise HTTPException(status_code=404, detail="Төлбөрийн order олдсонгүй")
    if tx.get("user_id") != user["id"]:
        raise HTTPException(status_code=403, detail="Энэ order дээр screenshot оруулах эрхгүй")
    if tx.get("payment_status") == "paid":
        raise HTTPException(status_code=400, detail="Энэ төлбөр аль хэдийн баталгаажсан байна")
    screenshot = validate_screenshot_data_url(payload.screenshot_data_url)
    update = {
        "payer_name": payload.payer_name,
        "phone": payload.phone,
        "screenshot_data_url": screenshot,
        "note": payload.note,
        "payment_status": "pending_review",
        "status": "pending_admin_approval",
        "submitted_at": now_iso(),
        "updated_at": now_iso(),
    }
    await db.payment_transactions.update_one({"id": payment_id}, {"$set": update})
    updated = await db.payment_transactions.find_one({"id": payment_id}, {"_id": 0})
    return {"ok": True, "transaction": updated, "message": "Screenshot илгээгдлээ. Админ шалгасны дараа таны эрх идэвхжинэ."}


@api.post("/subscriptions/manual-request")
async def manual_payment_request(payload: ManualPaymentRequest, user: dict = Depends(get_current_user)):
    # Backward-compatible one-step request. New UI uses /manual-order + /screenshot.
    if not MANUAL_PAYMENT_ENABLED:
        raise HTTPException(status_code=503, detail="Manual payment идэвхгүй байна")
    pkg = SUBSCRIPTION_PACKAGES.get(payload.package_id)
    if not pkg:
        raise HTTPException(status_code=400, detail="Багц олдсонгүй")
    order_id = await generate_order_id()
    screenshot = validate_screenshot_data_url(payload.screenshot_data_url or "") if payload.screenshot_data_url else ""
    tx = {
        "id": str(uuid.uuid4()),
        "order_id": order_id,
        "provider": "manual",
        "user_id": user["id"],
        "email": user["email"],
        "user_name": user.get("name"),
        "package_id": payload.package_id,
        "package_name": pkg["name"],
        "amount": pkg["amount"],
        "currency": pkg["currency"],
        "bank_name": MANUAL_PAYMENT_BANK_NAME,
        "bank_account": MANUAL_PAYMENT_ACCOUNT,
        "bank_account_name": MANUAL_PAYMENT_ACCOUNT_NAME,
        "payer_name": payload.payer_name,
        "phone": payload.phone,
        "payment_reference": order_id,
        "screenshot_data_url": screenshot,
        "note": payload.note,
        "payment_status": "pending_review" if screenshot else "awaiting_screenshot",
        "status": "pending_admin_approval" if screenshot else "waiting_for_user_screenshot",
        "created_at": now_iso(),
        "submitted_at": now_iso() if screenshot else None,
        "updated_at": now_iso(),
    }
    await db.payment_transactions.insert_one(tx)
    tx.pop("_id", None)
    return {"ok": True, "transaction": tx, "bank_info": make_bank_info(order_id, pkg), "message": "Төлбөрийн хүсэлт илгээгдлээ. Админ баталгаажуулсны дараа Premium идэвхжинэ."}


@api.get("/payments/me")
async def my_payments(user: dict = Depends(get_current_user)):
    docs = await db.payment_transactions.find({"user_id": user["id"]}, {"_id": 0}).sort("created_at", -1).to_list(100)
    return docs


@api.get("/subscriptions/me")
async def my_subscriptions(user: dict = Depends(get_current_user)):
    docs = await db.subscriptions.find({"user_id": user["id"]}, {"_id": 0}).sort("created_at", -1).to_list(100)
    return {"is_premium": user.get("is_premium"), "premium_expires_at": user.get("premium_expires_at"), "subscriptions": docs}


@api.get("/subscriptions/status/{session_id}")
async def checkout_status(session_id: str, request: Request, user: dict = Depends(get_current_user)):
    tx = await db.payment_transactions.find_one({"session_id": session_id}, {"_id": 0})
    if not tx:
        raise HTTPException(status_code=404, detail="Гүйлгээ олдсонгүй")
    if tx.get("user_id") != user["id"] and user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Энэ гүйлгээг харах эрхгүй")
    if tx.get("payment_status") == "paid":
        return {"status": tx.get("status"), "payment_status": "paid", "premium_expires_at": user.get("premium_expires_at")}
    ensure_stripe_ready()
    host_url = str(request.base_url)
    webhook_url = f"{host_url}api/webhook/stripe"
    stripe_checkout = StripeCheckout(api_key=STRIPE_API_KEY, webhook_url=webhook_url)
    try:
        status: CheckoutStatusResponse = await stripe_checkout.get_checkout_status(session_id)
    except Exception as e:
        logger.warning(f"Stripe status fetch failed for {session_id}: {e}")
        return {"status": tx.get("status", "open"), "payment_status": tx.get("payment_status", "initiated")}
    update = {"status": status.status, "payment_status": status.payment_status, "updated_at": now_iso()}
    await db.payment_transactions.update_one({"session_id": session_id}, {"$set": update})
    if status.payment_status == "paid" and tx.get("payment_status") != "paid":
        await grant_premium(tx["user_id"], tx["package_id"], source="stripe", payment_id=tx.get("id"))
    return {"status": status.status, "payment_status": status.payment_status}


@api.post("/webhook/stripe")
async def stripe_webhook(request: Request):
    ensure_stripe_ready()
    body = await request.body()
    sig = request.headers.get("Stripe-Signature", "")
    host_url = str(request.base_url)
    webhook_url = f"{host_url}api/webhook/stripe"
    stripe_checkout = StripeCheckout(api_key=STRIPE_API_KEY, webhook_url=webhook_url)
    try:
        evt = await stripe_checkout.handle_webhook(body, sig)
    except Exception as e:
        logger.warning(f"Webhook error: {e}")
        raise HTTPException(status_code=400, detail="Webhook баталгаажуулалт амжилтгүй")
    if evt.payment_status == "paid" and evt.session_id:
        tx = await db.payment_transactions.find_one({"session_id": evt.session_id})
        if tx and tx.get("payment_status") != "paid":
            await db.payment_transactions.update_one(
                {"session_id": evt.session_id},
                {"$set": {"payment_status": "paid", "status": "complete", "updated_at": now_iso()}},
            )
            await grant_premium(tx["user_id"], tx["package_id"], source="stripe", payment_id=tx.get("id"))
    return {"received": True}


# ----- Admin movie CMS -----
@api.get("/admin/movies")
async def admin_movies(_: dict = Depends(require_admin), limit: int = 500):
    docs = await db.movies.find({}, {"_id": 0}).sort("created_at", -1).limit(min(limit, 1000)).to_list(min(limit, 1000))
    return [normalize_movie_doc(d, include_admin=True) for d in docs]


@api.post("/movies")
async def create_movie(payload: MovieIn, admin: dict = Depends(require_admin)):
    doc = prepare_movie_for_db(payload.model_dump())
    doc.update({"id": str(uuid.uuid4()), "created_at": now_iso(), "views": 0})
    await db.movies.insert_one(doc)
    await audit_log(admin, "create", "movie", doc["id"], {"title": doc.get("title")})
    return normalize_movie_doc(doc, include_admin=True)


@api.put("/movies/{movie_id}")
async def update_movie(movie_id: str, payload: MovieIn, admin: dict = Depends(require_admin)):
    existing = await db.movies.find_one({"id": movie_id})
    if not existing:
        raise HTTPException(status_code=404, detail="Кино олдсонгүй")
    doc = prepare_movie_for_db(payload.model_dump(), existing=existing)
    doc.pop("id", None)
    doc.pop("created_at", None)
    doc.pop("views", None)
    await db.movies.update_one({"id": movie_id}, {"$set": doc})
    updated = await db.movies.find_one({"id": movie_id}, {"_id": 0})
    await audit_log(admin, "update", "movie", movie_id, {"title": doc.get("title")})
    return normalize_movie_doc(updated, include_admin=True)


@api.delete("/movies/{movie_id}")
async def delete_movie(movie_id: str, hard: bool = False, admin: dict = Depends(require_admin)):
    if hard:
        res = await db.movies.delete_one({"id": movie_id})
        if res.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Кино олдсонгүй")
        await audit_log(admin, "delete", "movie", movie_id)
        return {"ok": True, "mode": "deleted"}
    res = await db.movies.update_one({"id": movie_id}, {"$set": {"status": "archived", "publish_status": "archived", "updated_at": now_iso()}})
    if res.matched_count == 0:
        raise HTTPException(status_code=404, detail="Кино олдсонгүй")
    await audit_log(admin, "archive", "movie", movie_id)
    return {"ok": True, "mode": "archived"}


# ----- Admin users/stats/payments -----
@api.get("/admin/stats")
async def admin_stats(_: dict = Depends(require_admin)):
    users_count = await db.users.count_documents({})
    movies_count = await db.movies.count_documents({})
    published_movies = await db.movies.count_documents({"$or": [{"status": {"$exists": False}}, {"status": "published"}]})
    draft_movies = await db.movies.count_documents({"status": {"$in": ["draft", "scheduled", "archived"]}})
    active_premium = await db.users.count_documents({"premium_expires_at": {"$gt": now_iso()}})
    subs_count = await db.subscriptions.count_documents({})
    pending_payments = await db.payment_transactions.count_documents({"payment_status": {"$in": ["awaiting_screenshot", "pending_review"]}})
    paid_tx = await db.payment_transactions.count_documents({"payment_status": "paid"})
    revenue_pipeline = [{"$match": {"payment_status": "paid"}}, {"$group": {"_id": None, "total": {"$sum": "$amount"}}}]
    revenue_doc = await db.payment_transactions.aggregate(revenue_pipeline).to_list(1)
    revenue = revenue_doc[0]["total"] if revenue_doc else 0
    views_pipeline = [{"$group": {"_id": None, "total": {"$sum": "$views"}}}]
    views_doc = await db.movies.aggregate(views_pipeline).to_list(1)
    views = views_doc[0]["total"] if views_doc else 0
    return {
        "users": users_count,
        "movies": movies_count,
        "published_movies": published_movies,
        "draft_movies": draft_movies,
        "active_premium_users": active_premium,
        "subscriptions": subs_count,
        "pending_payments": pending_payments,
        "paid_transactions": paid_tx,
        "revenue": revenue,
        "total_views": views,
        "stripe_configured": bool(STRIPE_API_KEY),
        "manual_payment_enabled": MANUAL_PAYMENT_ENABLED,
    }


@api.get("/admin/users")
async def admin_list_users(_: dict = Depends(require_admin)):
    users = await db.users.find({}, {"_id": 0, "password_hash": 0}).sort("created_at", -1).to_list(500)
    for u in users:
        u["is_premium"] = is_active_premium(u)
    return users


@api.put("/admin/users/{user_id}/role")
async def admin_update_role(user_id: str, payload: RoleUpdateRequest, admin: dict = Depends(require_admin)):
    res = await db.users.update_one({"id": user_id}, {"$set": {"role": payload.role}})
    if res.matched_count == 0:
        raise HTTPException(status_code=404, detail="Хэрэглэгч олдсонгүй")
    await audit_log(admin, "update_role", "user", user_id, {"role": payload.role})
    return {"ok": True}


@api.post("/admin/users/{user_id}/premium")
async def admin_grant_premium(user_id: str, payload: PremiumGrantRequest, admin: dict = Depends(require_admin)):
    result = await grant_premium(user_id, payload.package_id, source="admin_manual", payment_id=payload.payment_id, admin_id=admin["id"])
    if payload.payment_id:
        await db.payment_transactions.update_one(
            {"id": payload.payment_id},
            {"$set": {"payment_status": "paid", "status": "manual_approved", "approved_by": admin["id"], "approved_at": now_iso(), "updated_at": now_iso()}},
        )
    await audit_log(admin, "grant_premium", "user", user_id, {"package_id": payload.package_id, "payment_id": payload.payment_id})
    return result


@api.post("/admin/payments/{payment_id}/approve")
async def admin_approve_payment(payment_id: str, admin: dict = Depends(require_admin)):
    tx = await db.payment_transactions.find_one({"id": payment_id, "provider": "manual"})
    if not tx:
        raise HTTPException(status_code=404, detail="Төлбөрийн хүсэлт олдсонгүй")
    if tx.get("payment_status") == "rejected":
        raise HTTPException(status_code=400, detail="Татгалзсан төлбөрийг батлах боломжгүй")
    if not tx.get("screenshot_data_url"):
        raise HTTPException(status_code=400, detail="Screenshot оруулаагүй төлбөрийг батлах боломжгүй")
    if tx.get("payment_status") == "paid":
        return {"ok": True, "message": "Энэ төлбөр өмнө нь баталгаажсан байна"}
    result = await grant_premium(tx["user_id"], tx.get("package_id", "premium"), source="manual_bank_transfer", payment_id=payment_id, admin_id=admin["id"])
    await db.payment_transactions.update_one(
        {"id": payment_id},
        {"$set": {
            "payment_status": "paid",
            "status": "manual_approved",
            "approved_by": admin["id"],
            "approved_by_email": admin.get("email"),
            "approved_at": now_iso(),
            "updated_at": now_iso(),
        }},
    )
    await audit_log(admin, "approve_payment", "payment", payment_id, {"order_id": tx.get("order_id"), "user_id": tx.get("user_id")})
    return {"ok": True, "message": "Төлбөр баталгаажиж Premium эрх идэвхжлээ", **result}


@api.post("/admin/payments/{payment_id}/reject")
async def admin_reject_payment(payment_id: str, payload: PaymentRejectRequest, admin: dict = Depends(require_admin)):
    tx = await db.payment_transactions.find_one({"id": payment_id, "provider": "manual"})
    if not tx:
        raise HTTPException(status_code=404, detail="Төлбөрийн хүсэлт олдсонгүй")
    if tx.get("payment_status") == "paid":
        raise HTTPException(status_code=400, detail="Баталгаажсан төлбөрийг татгалзах боломжгүй")
    await db.payment_transactions.update_one(
        {"id": payment_id},
        {"$set": {
            "payment_status": "rejected",
            "status": "manual_rejected",
            "rejection_reason": payload.reason or "Админ татгалзсан",
            "rejected_by": admin["id"],
            "rejected_by_email": admin.get("email"),
            "rejected_at": now_iso(),
            "updated_at": now_iso(),
        }},
    )
    await audit_log(admin, "reject_payment", "payment", payment_id, {"order_id": tx.get("order_id"), "reason": payload.reason})
    return {"ok": True, "message": "Төлбөрийн хүсэлтийг татгалзлаа"}


@api.get("/admin/payments")
async def admin_payments(_: dict = Depends(require_admin), limit: int = 500):
    docs = await db.payment_transactions.find({}, {"_id": 0}).sort("created_at", -1).limit(min(limit, 1000)).to_list(min(limit, 1000))
    return docs


@api.get("/admin/subscriptions")
async def admin_subscriptions(_: dict = Depends(require_admin), limit: int = 500):
    docs = await db.subscriptions.find({}, {"_id": 0}).sort("created_at", -1).limit(min(limit, 1000)).to_list(min(limit, 1000))
    return docs


@api.get("/admin/audit-logs")
async def admin_audit_logs(_: dict = Depends(require_admin), limit: int = 200):
    docs = await db.audit_logs.find({}, {"_id": 0}).sort("created_at", -1).limit(min(limit, 500)).to_list(min(limit, 500))
    return docs


@api.post("/admin/seed-movies")
async def admin_seed_movies(admin: dict = Depends(require_admin)):
    inserted = 0
    updated = 0
    for i, m in enumerate(SEED_MOVIES):
        doc = prepare_movie_for_db(to_movie_doc(m, featured=(i in (0, 3, 5))))
        existing = await db.movies.find_one({"title": doc["title"], "year": doc["year"]})
        if existing:
            await db.movies.update_one({"id": existing["id"]}, {"$set": doc})
            updated += 1
        else:
            doc.update({"id": str(uuid.uuid4()), "created_at": now_iso(), "views": 0})
            await db.movies.insert_one(doc)
            inserted += 1
    await audit_log(admin, "seed", "movie", "bulk", {"inserted": inserted, "updated": updated})
    return {"inserted": inserted, "updated": updated, "total": len(SEED_MOVIES)}


# ----- Health -----
@api.get("/")
async def root():
    return {
        "name": "CINE MONGOLIA API",
        "ok": True,
        "version": "2.0.0",
        "stripe_configured": bool(STRIPE_API_KEY),
        "manual_payment_enabled": MANUAL_PAYMENT_ENABLED,
    }


app.include_router(api)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get("CORS_ORIGINS", "*").split(","),
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def on_startup():
    await db.users.create_index("email", unique=True)
    await db.movies.create_index("created_at")
    await db.movies.create_index("genres")
    await db.movies.create_index("status")
    await db.movies.create_index("slug")
    await db.watchlist.create_index([("user_id", 1), ("movie_id", 1)], unique=True)
    await db.watch_history.create_index([("user_id", 1), ("movie_id", 1)], unique=True)
    await db.payment_transactions.create_index("session_id", unique=True, sparse=True)
    await db.payment_transactions.create_index("id", unique=True, sparse=True)
    await db.payment_transactions.create_index("order_id", unique=True, sparse=True)
    await db.subscriptions.create_index("user_id")
    await db.audit_logs.create_index("created_at")

    admin_email = os.environ.get("ADMIN_EMAIL", "admin@cinemongolia.mn").lower()
    admin_password = os.environ.get("ADMIN_PASSWORD", "Admin@123")
    existing = await db.users.find_one({"email": admin_email})
    if not existing:
        await db.users.insert_one({
            "id": str(uuid.uuid4()),
            "email": admin_email,
            "name": "CINE Админ",
            "password_hash": hash_password(admin_password),
            "role": "admin",
            "premium_expires_at": (now_dt() + timedelta(days=3650)).isoformat(),
            "created_at": now_iso(),
        })
        logger.info(f"Seeded admin: {admin_email}")
    else:
        updates = {"role": "admin"}
        if not verify_password(admin_password, existing["password_hash"]):
            updates["password_hash"] = hash_password(admin_password)
        await db.users.update_one({"email": admin_email}, {"$set": updates})

    movie_count = await db.movies.count_documents({})
    if movie_count == 0:
        logger.info("Seeding initial movie catalog...")
        for i, m in enumerate(SEED_MOVIES):
            doc = prepare_movie_for_db(to_movie_doc(m, featured=(i in (0, 3, 5))))
            doc.update({"id": str(uuid.uuid4()), "created_at": now_iso(), "views": 0})
            await db.movies.insert_one(doc)
        logger.info(f"Seeded {len(SEED_MOVIES)} movies")


@app.on_event("shutdown")
async def on_shutdown():
    client.close()
