import src.app as activity_app
from fastapi.testclient import TestClient
import pytest


ACTIVITY_NAME = "Test Activity"
REGISTERED_EMAIL = "registered@example.com"


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(
        activity_app,
        "activities",
        {
            ACTIVITY_NAME: {
                "description": "A test activity",
                "schedule": "Mondays",
                "max_participants": 10,
                "participants": [REGISTERED_EMAIL],
            }
        },
    )
    return TestClient(activity_app.app)


def test_get_activities_returns_activity_data(client):
    # Arrange
    expected = {
        ACTIVITY_NAME: {
            "description": "A test activity",
            "schedule": "Mondays",
            "max_participants": 10,
            "participants": [REGISTERED_EMAIL],
        }
    }

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert response.json() == expected


def test_signup_adds_participant(client):
    # Arrange
    email = "new-student@example.com"

    # Act
    response = client.post(
        f"/activities/{ACTIVITY_NAME}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": f"Signed up {email} for {ACTIVITY_NAME}"}
    assert activity_app.activities[ACTIVITY_NAME]["participants"] == [
        REGISTERED_EMAIL,
        email,
    ]


def test_signup_rejects_unknown_activity(client):
    # Arrange
    unknown_activity = "Unknown Activity"

    # Act
    response = client.post(
        f"/activities/{unknown_activity}/signup",
        params={"email": "new-student@example.com"},
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_signup_rejects_duplicate_participant(client):
    # Arrange
    email = REGISTERED_EMAIL

    # Act
    response = client.post(
        f"/activities/{ACTIVITY_NAME}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 400
    assert response.json()["detail"] == "Student is already signed up for this activity"
    assert activity_app.activities[ACTIVITY_NAME]["participants"] == [REGISTERED_EMAIL]


def test_unregister_removes_participant(client):
    # Arrange
    email = REGISTERED_EMAIL

    # Act
    response = client.delete(
        f"/activities/{ACTIVITY_NAME}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": f"Unregistered {email} from {ACTIVITY_NAME}"}
    assert activity_app.activities[ACTIVITY_NAME]["participants"] == []


def test_unregister_rejects_unknown_activity(client):
    # Arrange
    unknown_activity = "Unknown Activity"

    # Act
    response = client.delete(
        f"/activities/{unknown_activity}/signup",
        params={"email": REGISTERED_EMAIL},
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_unregister_rejects_unregistered_participant(client):
    # Arrange
    email = "missing@example.com"

    # Act
    response = client.delete(
        f"/activities/{ACTIVITY_NAME}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Student is not signed up for this activity"
