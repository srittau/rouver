from http import HTTPStatus
from json import dumps

from werkzeug.exceptions import BadRequest, HTTPException

from rouver.html import bad_arguments_page, http_status_page
from rouver.types import BadArgumentsDict


class ArgumentsError(BadRequest):
    """One or more CGI or JSON arguments were invalid.

    Requires a dictionary as argument, where keys are the argument names or
    JSON paths that have errors, and the values are messages describing the
    problem.

    >>> error = ArgumentsError({
    ...     "foo": "argument missing",
    ...     "bar": "int required, got 'baz'",
    ... })
    >>> len(error.arguments)
    2

    """

    def __init__(self, arguments: BadArgumentsDict) -> None:
        super().__init__("invalid arguments")
        self.arguments = dict(arguments)


def format_exception_as_html(error: HTTPException) -> tuple[str, bytes]:
    """Return the content type and body of the default HTML error page."""
    if isinstance(error, ArgumentsError):
        page = bad_arguments_page(error.arguments)
    else:
        assert error.code is not None
        page = http_status_page(
            HTTPStatus(error.code), message=error.description or ""
        )
    return "text/html; charset=utf-8", page.encode("utf-8")


def format_exception_as_json(error: HTTPException) -> tuple[str, bytes]:
    """Return a JSON error, including field errors for invalid arguments."""
    data: dict[str, object] = {
        "status": error.code,
        "message": error.description or "",
    }
    if isinstance(error, ArgumentsError):
        data["arguments"] = error.arguments
    return "application/json; charset=utf-8", dumps(data).encode("utf-8")
