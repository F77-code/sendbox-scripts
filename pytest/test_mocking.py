from unittest.mock import ANY, AsyncMock, MagicMock, call, patch

import requests

import pytest


def fetch_user(user_id: int) -> dict:
    resp = requests.get(f"https://api.example.com/users/{user_id}")
    resp.raise_for_status()
    return resp.json()


def send_notification(user: dict, message: str) -> bool:
    resp = requests.post(
        "https://api.example.com/notify",
        json={
            "user_id": user["id"],
            "message": message,
        },
    )
    return resp.status_code == 200


@patch("requests.get")
def test_fetch_user(mock_get):
    mock_get.return_value.json.return_value = {"id": 1, "name": "Alice"}
    mock_get.return_value.status_code = 200

    user = fetch_user(1)
    assert user["name"] == "Alice"
    mock_get.assert_called_once_with("https://api.example.com/users/1")


def test_fetch_user_context():
    with patch("requests.get") as mock_get:
        mock_get.return_value.json.return_value = {"id": 2, "name": "Bob"}
        user = fetch_user(2)
    assert user["id"] == 2


@patch("requests.get")
def test_fetch_user_error(mock_get):
    mock_get.return_value.raise_for_status.side_effect = requests.HTTPError("404")
    with pytest.raises(requests.HTTPError):
        fetch_user(999)


@patch("requests.get")
def test_multiple_calls(mock_get):
    mock_get.return_value.json.side_effect = [
        {"id": 1, "name": "Alice"},
        {"id": 2, "name": "Bob"},
    ]
    mock_get.return_value.status_code = 200

    u1 = fetch_user(1)
    u2 = fetch_user(2)
    assert u1["name"] == "Alice"
    assert u2["name"] == "Bob"
    assert mock_get.call_count == 2


@patch("requests.post")
def test_send_notification(mock_post):
    mock_post.return_value.status_code = 200
    user = {"id": 7, "name": "Eve"}

    result = send_notification(user, "Hello!")
    assert result is True

    mock_post.assert_called_once_with(
        "https://api.example.com/notify",
        json={"user_id": 7, "message": "Hello!"},
    )


def process_data(service, items: list) -> list:
    validated = service.validate(items)
    return service.transform(validated)


def test_service_mock():
    mock_svc = MagicMock()
    mock_svc.validate.return_value = [1, 2, 3]
    mock_svc.transform.return_value = [10, 20, 30]

    result = process_data(mock_svc, [1, 2, 3])
    assert result == [10, 20, 30]
    mock_svc.validate.assert_called_once_with([1, 2, 3])
    mock_svc.transform.assert_called_once_with([1, 2, 3])


import asyncio


async def async_fetch(client, url: str) -> dict:
    return await client.get(url)


@pytest.mark.asyncio
async def test_async_mock():
    mock_client = AsyncMock()
    mock_client.get.return_value = {"data": "ok"}

    result = await async_fetch(mock_client, "https://api.test/v1")
    assert result["data"] == "ok"
    mock_client.get.assert_awaited_once_with("https://api.test/v1")


from unittest.mock import spy_open  # noqa


def compute(x: int, y: int) -> int:
    return x * y + x


def test_spy_with_wraps():
    original = compute
    with patch("__main__.compute", wraps=original) as spy:
        result = compute(3, 4)
        assert result == 15
        spy.assert_called_once_with(3, 4)
