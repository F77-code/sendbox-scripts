import pytest


@pytest.fixture
def sample_user() -> dict:
    return {"id": 1, "name": "Alice", "role": "admin"}


@pytest.fixture
def sample_users() -> list[dict]:
    return [
        {"id": 1, "name": "Alice", "role": "admin"},
        {"id": 2, "name": "Bob", "role": "user"},
    ]


def test_user_name(sample_user):
    assert sample_user["name"] == "Alice"


def test_user_is_admin(sample_user):
    assert sample_user["role"] == "admin"


@pytest.fixture
def temp_db():
    db = {"users": {}, "posts": {}}
    print("\n[setup] db created")
    yield db
    db.clear()
    print("\n[teardown] db cleared")


def test_add_to_db(temp_db):
    temp_db["users"][1] = {"name": "Alice"}
    assert len(temp_db["users"]) == 1


@pytest.fixture(scope="module")
def expensive_resource():
    print("\n[setup] expensive resource (once per module)")
    resource = {"conn": "db-connection", "calls": 0}
    yield resource
    print("\n[teardown] expensive resource")


def test_resource_first(expensive_resource):
    expensive_resource["calls"] += 1
    assert expensive_resource["conn"] == "db-connection"


def test_resource_second(expensive_resource):
    expensive_resource["calls"] += 1
    assert expensive_resource["calls"] == 2


@pytest.fixture(params=["sqlite", "postgres", "mysql"])
def db_engine(request):
    return request.param


def test_db_connection(db_engine):
    assert db_engine in {"sqlite", "postgres", "mysql"}


@pytest.fixture(autouse=True)
def reset_counter():
    # применяется ко всем тестам в модуле без явного вызова
    yield
    # cleanup после каждого теста


@pytest.fixture
def auth_headers(sample_user) -> dict:
    token = f"fake-token-for-{sample_user['name'].lower()}"
    return {"Authorization": f"Bearer {token}"}


def test_auth_header(auth_headers):
    assert "Bearer" in auth_headers["Authorization"]
    assert "alice" in auth_headers["Authorization"]


def test_write_file(tmp_path):
    p = tmp_path / "output.txt"
    p.write_text("hello world")
    assert p.read_text() == "hello world"


import os


def get_env_value():
    return os.environ.get("MY_VAR", "default")


def test_monkeypatch(monkeypatch):
    monkeypatch.setenv("MY_VAR", "overridden")
    assert get_env_value() == "overridden"


def test_monkeypatch_attr(monkeypatch):
    import time

    monkeypatch.setattr(time, "sleep", lambda _: None)
    start = time.time()
    time.sleep(9999)
    assert time.time() - start < 1
