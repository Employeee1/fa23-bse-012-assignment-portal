from urllib.parse import urlparse

REQUIRED_FIELDS = ["student_name", "registration_number", "assignment_title", "submission_url"]


def is_valid_url(url):
    parsed = urlparse(url.strip())
    return parsed.scheme in ("http", "https") and bool(parsed.netloc)


def validate_submission(data):
    """Return a list of error messages. An empty list means the submission is valid."""
    errors = []
    for field in REQUIRED_FIELDS:
        if not str(data.get(field, "")).strip():
            errors.append(f"{field.replace('_', ' ').title()} is required.")
    url = str(data.get("submission_url", "")).strip()
    if url and not is_valid_url(url):
        errors.append("Submission URL must be a valid http or https URL.")
    return errors
