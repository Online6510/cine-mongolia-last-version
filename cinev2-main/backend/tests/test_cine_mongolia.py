"""CINE MONGOLIA backend regression tests (pytest)."""
import os
import uuid
import pytest
import requests

BASE_URL = os.environ.get("REACT_APP_BACKEND_URL", "https://cinema-3d-mongolia.preview.emergentagent.com").rstrip("/")
API = f"{BASE_URL}/api"

ADMIN_EMAIL = "admin@cinemongolia.mn"
ADMIN_PASSWORD = "Admin@123"


# ---------- Fixtures ----------
@pytest.fixture(scope="session")
def session():
    s = requests.Session()
    s.headers.update({"Content-Type": "application/json"})
    return s


@pytest.fixture(scope="session")
def admin_token(session):
    r = session.post(f"{API}/auth/login", json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD})
    assert r.status_code == 200, f"admin login failed: {r.status_code} {r.text}"
    data = r.json()
    assert data["user"]["role"] == "admin"
    return data["token"]


@pytest.fixture(scope="session")
def user_creds():
    return {
        "email": f"TEST_user_{uuid.uuid4().hex[:8]}@cinemongolia.mn",
        "password": "User@123",
        "name": "TEST User",
    }


@pytest.fixture(scope="session")
def user_token(session, user_creds):
    r = session.post(f"{API}/auth/register", json=user_creds)
    assert r.status_code == 200, r.text
    data = r.json()
    assert data["user"]["role"] == "user"
    assert data["user"]["is_premium"] is False
    return data["token"]


def hdr(token):
    return {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}


# ---------- Health ----------
def test_health(session):
    r = session.get(f"{API}/")
    assert r.status_code == 200
    assert r.json().get("ok") is True


# ---------- Auth ----------
class TestAuth:
    def test_register_returns_user_and_token(self, session):
        creds = {"email": f"TEST_reg_{uuid.uuid4().hex[:8]}@x.mn", "password": "Pass@123", "name": "Reg"}
        r = session.post(f"{API}/auth/register", json=creds)
        assert r.status_code == 200
        d = r.json()
        assert d["user"]["email"] == creds["email"].lower()
        assert d["user"]["role"] == "user"
        assert isinstance(d["token"], str) and len(d["token"]) > 20

    def test_register_duplicate_400(self, session, user_creds, user_token):
        r = session.post(f"{API}/auth/register", json=user_creds)
        assert r.status_code == 400

    def test_admin_login_role(self, session):
        r = session.post(f"{API}/auth/login", json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD})
        assert r.status_code == 200
        assert r.json()["user"]["role"] == "admin"

    def test_login_invalid(self, session):
        r = session.post(f"{API}/auth/login", json={"email": ADMIN_EMAIL, "password": "wrong"})
        assert r.status_code == 401

    def test_me_with_token(self, session, admin_token):
        r = session.get(f"{API}/auth/me", headers=hdr(admin_token))
        assert r.status_code == 200
        assert r.json()["email"] == ADMIN_EMAIL

    def test_me_without_token_401(self, session):
        r = requests.get(f"{API}/auth/me")
        assert r.status_code == 401


# ---------- Movies CRUD ----------
class TestMovies:
    movie_id = None
    premium_id = None

    def test_admin_create_movie(self, session, admin_token):
        payload = {
            "title": "TEST_Mongol_Free", "title_mn": "Монгол",
            "description": "Test free movie", "year": 2024, "duration": 120,
            "rating": 8.0, "genres": ["Drama", "Action"], "country": "Mongolia",
            "language": "Mongolian", "type": "movie", "is_premium": False,
            "video_url": "https://example.com/v.mp4",
        }
        r = session.post(f"{API}/movies", json=payload, headers=hdr(admin_token))
        assert r.status_code == 200, r.text
        d = r.json()
        assert d["title"] == payload["title"]
        assert "id" in d
        TestMovies.movie_id = d["id"]

        # GET to verify persistence
        g = session.get(f"{API}/movies/{d['id']}")
        assert g.status_code == 200
        assert g.json()["title"] == payload["title"]

    def test_admin_create_premium_movie(self, session, admin_token):
        payload = {
            "title": "TEST_Premium_Saga", "description": "premium", "year": 2024,
            "genres": ["Drama"], "is_premium": True, "type": "movie",
            "video_url": "https://example.com/p.mp4",
        }
        r = session.post(f"{API}/movies", json=payload, headers=hdr(admin_token))
        assert r.status_code == 200
        TestMovies.premium_id = r.json()["id"]

    def test_non_admin_create_403(self, session, user_token):
        r = session.post(f"{API}/movies", json={"title": "no"}, headers=hdr(user_token))
        assert r.status_code == 403

    def test_list_movies(self, session):
        r = session.get(f"{API}/movies")
        assert r.status_code == 200
        assert isinstance(r.json(), list)
        assert len(r.json()) >= 2

    def test_filter_by_genre(self, session):
        r = session.get(f"{API}/movies", params={"genre": "Drama"})
        assert r.status_code == 200
        for m in r.json():
            assert "Drama" in m["genres"]

    def test_filter_by_premium(self, session):
        r = session.get(f"{API}/movies", params={"is_premium": "true"})
        assert r.status_code == 200
        for m in r.json():
            assert m["is_premium"] is True

    def test_filter_by_type(self, session):
        r = session.get(f"{API}/movies", params={"type": "movie"})
        assert r.status_code == 200
        for m in r.json():
            assert m["type"] == "movie"

    def test_update_movie(self, session, admin_token):
        payload = {
            "title": "TEST_Mongol_Free_Updated", "description": "upd", "year": 2025,
            "genres": ["Drama"], "is_premium": False, "type": "movie",
        }
        r = session.put(f"{API}/movies/{TestMovies.movie_id}", json=payload, headers=hdr(admin_token))
        assert r.status_code == 200
        # verify
        g = session.get(f"{API}/movies/{TestMovies.movie_id}")
        assert g.json()["title"] == "TEST_Mongol_Free_Updated"

    def test_meta_options(self, session):
        r = session.get(f"{API}/movies/meta/options")
        assert r.status_code == 200
        d = r.json()
        for k in ("genres", "years", "countries", "languages"):
            assert k in d


# ---------- Premium watch lock ----------
class TestWatchLock:
    def test_user_free_movie_200(self, session, user_token):
        r = session.get(f"{API}/movies/{TestMovies.movie_id}/watch", headers=hdr(user_token))
        assert r.status_code == 200

    def test_user_premium_movie_402(self, session, user_token):
        r = session.get(f"{API}/movies/{TestMovies.premium_id}/watch", headers=hdr(user_token))
        assert r.status_code == 402

    def test_admin_premium_movie_200(self, session, admin_token):
        r = session.get(f"{API}/movies/{TestMovies.premium_id}/watch", headers=hdr(admin_token))
        assert r.status_code == 200


# ---------- Watchlist ----------
class TestWatchlist:
    def test_add_list_remove(self, session, user_token):
        mid = TestMovies.movie_id
        r = session.post(f"{API}/watchlist/{mid}", headers=hdr(user_token))
        assert r.status_code == 200
        r = session.get(f"{API}/watchlist", headers=hdr(user_token))
        assert r.status_code == 200
        assert any(m["id"] == mid for m in r.json())
        r = session.delete(f"{API}/watchlist/{mid}", headers=hdr(user_token))
        assert r.status_code == 200
        r = session.get(f"{API}/watchlist", headers=hdr(user_token))
        assert not any(m["id"] == mid for m in r.json())


# ---------- History ----------
class TestHistory:
    def test_post_and_list(self, session, user_token):
        r = session.post(f"{API}/history",
                         json={"movie_id": TestMovies.movie_id, "progress": 30.0, "duration": 120.0},
                         headers=hdr(user_token))
        assert r.status_code == 200
        r = session.get(f"{API}/history", headers=hdr(user_token))
        assert r.status_code == 200
        items = r.json()
        match = [i for i in items if i["id"] == TestMovies.movie_id]
        assert match and match[0]["progress"] == 30.0


# ---------- Reviews ----------
class TestReviews:
    def test_add_and_list(self, session, user_token):
        r = session.post(f"{API}/movies/{TestMovies.movie_id}/reviews",
                         json={"rating": 9, "comment": "Сайхан кино"},
                         headers=hdr(user_token))
        assert r.status_code == 200
        assert r.json()["rating"] == 9
        r = session.get(f"{API}/movies/{TestMovies.movie_id}/reviews")
        assert r.status_code == 200
        assert any(rv["rating"] == 9 for rv in r.json())


# ---------- Subscriptions ----------
class TestSubscriptions:
    session_id = None

    def test_packages(self, session):
        r = session.get(f"{API}/subscriptions/packages")
        assert r.status_code == 200
        d = r.json()
        for k in ("monthly", "quarterly", "yearly"):
            assert k in d
            assert "amount" in d[k] and "days" in d[k]

    def test_checkout_returns_url(self, session, user_token):
        r = session.post(f"{API}/subscriptions/checkout",
                         json={"package_id": "monthly", "origin_url": BASE_URL},
                         headers=hdr(user_token))
        assert r.status_code == 200, r.text
        d = r.json()
        assert d.get("url", "").startswith("http")
        assert d.get("session_id")
        TestSubscriptions.session_id = d["session_id"]

    def test_checkout_status(self, session, user_token):
        if not TestSubscriptions.session_id:
            pytest.skip("no session id")
        r = session.get(f"{API}/subscriptions/status/{TestSubscriptions.session_id}",
                        headers=hdr(user_token))
        assert r.status_code == 200
        d = r.json()
        assert "status" in d and "payment_status" in d


# ---------- Admin ----------
class TestAdmin:
    def test_stats_admin(self, session, admin_token):
        r = session.get(f"{API}/admin/stats", headers=hdr(admin_token))
        assert r.status_code == 200
        d = r.json()
        for k in ("users", "movies", "subscriptions", "paid_transactions", "revenue", "total_views"):
            assert k in d

    def test_stats_non_admin_403(self, session, user_token):
        r = session.get(f"{API}/admin/stats", headers=hdr(user_token))
        assert r.status_code == 403


# ---------- Cleanup ----------
class TestZCleanup:
    def test_admin_delete_movies(self, session, admin_token):
        for mid in (TestMovies.movie_id, TestMovies.premium_id):
            if mid:
                r = session.delete(f"{API}/movies/{mid}", headers=hdr(admin_token))
                assert r.status_code == 200
                g = session.get(f"{API}/movies/{mid}")
                assert g.status_code == 404

    def test_non_admin_delete_403(self, session, user_token):
        r = session.delete(f"{API}/movies/nonexistent", headers=hdr(user_token))
        assert r.status_code == 403
