import pytest
from fastapi.testclient import TestClient
from src.app import app, get_activities_db, _default_activities


def _deep_copy_activities(activities: dict) -> dict:
    """Deep copy activities with all nested lists."""
    return {
        k: {
            "description": v["description"],
            "schedule": v["schedule"],
            "max_participants": v["max_participants"],
            "participants": v["participants"].copy()
        }
        for k, v in activities.items()
    }


@pytest.fixture
def client():
    """Provide a TestClient with fresh activities for each test."""
    # Create fresh activities for this test
    fresh_activities = _deep_copy_activities(_default_activities)
    
    # Override the dependency
    app.dependency_overrides[get_activities_db] = lambda: fresh_activities
    
    yield TestClient(app)
    
    # Clean up after test
    app.dependency_overrides.clear()


@pytest.fixture
def sample_activities():
    """Provide sample activity data for testing."""
    return {
        "Chess Club": {
            "description": "Learn strategies and compete in chess tournaments",
            "schedule": "Fridays, 3:30 PM - 5:00 PM",
            "max_participants": 12,
            "participants": ["michael@mergington.edu", "daniel@mergington.edu"]
        },
        "Programming Class": {
            "description": "Learn programming fundamentals and build software projects",
            "schedule": "Tuesdays and Thursdays, 3:30 PM - 4:30 PM",
            "max_participants": 20,
            "participants": ["emma@mergington.edu", "sophia@mergington.edu"]
        },
        "Tennis": {
            "description": "Learn tennis fundamentals and play matches",
            "schedule": "Tuesdays and Thursdays, 4:00 PM - 5:00 PM",
            "max_participants": 8,
            "participants": []
        }
    }


@pytest.fixture
def sample_participant():
    """Provide a sample participant email for testing."""
    return "newstudent@mergington.edu"


@pytest.fixture
def duplicate_participant():
    """Provide a participant already in an activity."""
    return "michael@mergington.edu"
