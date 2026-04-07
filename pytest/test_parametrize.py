import pytest


def add(a: int, b: int) -> int:
    return a + b


@pytest.mark.parametrize(
    "a,b,expected",
    [
        (1, 2, 3),
        (0, 0, 0),
        (-1, 1, 0),
        (100, -50, 50),
    ],
)
def test_add(a, b, expected):
    assert add(a, b) == expected


def is_palindrome(s: str) -> bool:
    s = s.lower().replace(" ", "")
    return s == s[::-1]


@pytest.mark.parametrize(
    "text,expected",
    [
        ("racecar", True),
        ("hello", False),
        ("A man a plan a canal Panama", True),
        ("", True),
    ],
    ids=["palindrome", "not-palindrome", "phrase", "empty"],
)
def test_palindrome(text, expected):
    assert is_palindrome(text) == expected


@pytest.mark.parametrize("db_type", ["sqlite", "postgres"])
@pytest.mark.parametrize("env", ["dev", "prod"])
def test_connection_string(db_type, env):
    conn = f"{db_type}://host/{env}_db"
    assert db_type in conn
    assert env in conn


def divide(a: float, b: float) -> float:
    return a / b


@pytest.mark.parametrize(
    "a,b,expected",
    [
        (10, 2, 5.0),
        (9, 3, 3.0),
        pytest.param(1, 0, None, marks=pytest.mark.xfail(raises=ZeroDivisionError)),
        pytest.param(1, 0.001, 1000, marks=pytest.mark.skip(reason="precision issue")),
    ],
)
def test_divide(a, b, expected):
    assert divide(a, b) == expected


@pytest.fixture
def db_connection(request):
    return {"engine": request.param, "connected": True}


@pytest.mark.parametrize(
    "db_connection", ["sqlite", "postgres", "mysql"], indirect=True
)
def test_db_engine(db_connection):
    assert db_connection["connected"] is True
    assert db_connection["engine"] in {"sqlite", "postgres", "mysql"}


import math


@pytest.mark.parametrize(
    "x,expected",
    [
        (0, 1.0),
        (math.pi / 2, 0.0),
        (math.pi, -1.0),
    ],
)
def test_cos(x, expected):
    assert math.cos(x) == pytest.approx(expected, abs=1e-9)


USERS = [
    {"name": "Alice", "age": 30, "is_adult": True},
    {"name": "Bob", "age": 16, "is_adult": False},
    {"name": "Carol", "age": 18, "is_adult": True},
]


def is_adult(age: int) -> bool:
    return age >= 18


@pytest.mark.parametrize("user", USERS, ids=lambda u: u["name"])
def test_is_adult(user):
    assert is_adult(user["age"]) == user["is_adult"]
