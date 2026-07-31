"""
app/utils/errors.py
Custom exception hierarchy for Smart Logistics API.

Design: Every business error is an APIError subclass.
  - Routes raise the appropriate subclass.
  - A single @app.errorhandler(APIError) converts it to a standardized JSON response.
  - Unknown errors (500) are caught separately and logged with full tracebacks.

No Flask imports here — pure Python exception definitions.
"""


class APIError(Exception):
    """
    Base class for all application-level errors.

    Attributes:
        message:     Human-readable error description (safe to expose to clients).
        code:        Machine-readable error code string (e.g. "MISSING_PARAMETER").
        status_code: HTTP status code to return.
    """
    status_code: int = 400
    code: str = "API_ERROR"

    def __init__(self, message: str, code: str = None, status_code: int = None):
        super().__init__(message)
        self.message = message
        if code is not None:
            self.code = code
        if status_code is not None:
            self.status_code = status_code


class MissingParameterError(APIError):
    """
    Raised when a required request parameter is absent or null.
    HTTP 400.
    """
    status_code = 400
    code = "MISSING_PARAMETER"


class InvalidDimensionsError(APIError):
    """
    Raised when a dimension or weight value is invalid
    (e.g. negative, zero, non-numeric).
    HTTP 400.
    """
    status_code = 400
    code = "INVALID_DIMENSIONS"


class OutOfZoneError(APIError):
    """
    Raised when the requested zone_id does not exist in the database
    or has no active carriers configured.
    HTTP 404.
    """
    status_code = 404
    code = "OUT_OF_ZONE"


class CarrierNotFoundError(APIError):
    """
    Raised when no eligible carrier can be found for the given
    shipment parameters (weight, zone).
    HTTP 404.
    """
    status_code = 404
    code = "CARRIER_NOT_FOUND"
