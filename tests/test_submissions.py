import pytest

from app.main import create_app

VALID = {
    "student_name": "Abeera",
    "registration_number": "FA23-BSE-012",
    "assignment_title": "DevOps Assignment 3",
    "submission_url": "https://github.com/abeera/assignment-portal",
}


@pytest.fixture
def client(tmp_path):
    app = create_app(data_file=str(tmp_path / "submissions.json"))
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c, app.config["STORE"]


def test_valid_submission_is_saved(client):
    c, store = client
    resp = c.post("/", data=VALID, follow_redirects=True)
    assert resp.status_code == 200
    assert b"Submission saved successfully." in resp.data
    saved = store.all()
    assert len(saved) == 1
    assert saved[0]["registration_number"] == "FA23-BSE-012"


def test_missing_registration_number_is_rejected(client):
    c, store = client
    data = dict(VALID, registration_number="")
    resp = c.post("/", data=data)
    assert resp.status_code == 400
    assert b"Registration Number is required." in resp.data
    assert store.all() == []


def test_invalid_submission_url_is_rejected_and_not_saved(client):
    c, store = client
    data = dict(VALID, submission_url="not-a-valid-url")
    resp = c.post("/", data=data)
    assert resp.status_code == 400
    assert b"Submission URL must be a valid http or https URL." in resp.data
    assert store.all() == []
