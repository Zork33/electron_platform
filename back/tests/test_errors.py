from system.errors import (
    ApplicationError,
    AttemptsExceededError,
    AuthenticationError,
    EmailSendingError,
    ExpiredError,
    ForbiddenError,
    InternalError,
    NotFoundError,
    ProviderPermanentError,
    ProviderTemporaryError,
    RateLimitError,
    ResourceConflictError,
    ValidationError,
)


def test_application_error_defaults():
    err = ApplicationError()

    assert err.message == "ApplicationError"
    assert err.error_code == "APPLICATION_ERROR"
    assert err.http_status == 500
    assert err.meta is None


def test_application_error_overrides():
    err = ApplicationError(message="boom", error_code="CUSTOM", meta={"a": 1})

    assert err.message == "boom"
    assert err.error_code == "CUSTOM"
    assert err.meta == {"a": 1}


def test_error_subclasses_expose_codes_and_statuses():
    cases = [
        (ValidationError, "VALIDATION_ERROR", 422),
        (ResourceConflictError, "RESOURCE_CONFLICT", 409),
        (RateLimitError, "RATE_LIMIT", 429),
        (NotFoundError, "NOT_FOUND", 404),
        (ForbiddenError, "FORBIDDEN", 403),
        (ProviderTemporaryError, "PROVIDER_TEMPORARY_ERROR", 503),
        (ProviderPermanentError, "PROVIDER_PERMANENT_ERROR", 400),
        (InternalError, "INTERNAL_ERROR", 500),
        (EmailSendingError, "EMAIL_SENDING_ERROR", 500),
        (AuthenticationError, "AUTHENTICATION_ERROR", 401),
        (ExpiredError, "EXPIRED", 410),
        (AttemptsExceededError, "ATTEMPTS_EXCEEDED", 429),
    ]

    for error_cls, error_code, status in cases:
        err = error_cls()
        assert err.error_code == error_code
        assert err.http_status == status
