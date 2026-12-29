# Rouver

A microframework for Python 3, based on werkzeug.

![Supported Python Versions](https://img.shields.io/pypi/pyversions/rouver)
[![GitHub](https://img.shields.io/github/release/srittau/rouver/all.svg)](https://github.com/srittau/rouver/releases/)
[![pypi](https://img.shields.io/pypi/v/rouver.svg)](https://pypi.python.org/pypi/rouver/)
[![MIT License](https://img.shields.io/github/license/srittau/rouver)](https://github.com/srittau/rouver/blob/main/LICENSE)
[![GitHub Workflow Status](https://img.shields.io/github/actions/workflow/status/srittau/rouver/test-and-lint.yml)](https://github.com/srittau/rouver/actions/workflows/test-and-lint.yml)

## Routing

```python
>>> from rouver.router import Router
>>> from rouver.response import respond_with_html, respond_with_json
>>> def get_index(environ, start_response):
...     return respond_with_html(start_response, "<div>Foo</div>")
>>> def get_count(environ, start_response):
...     return respond_with_json(start_response, {"count": 42})
>>> router = Router()
>>> router.add_routes([
...     ("", "GET", get_index),
...     ("count", "GET", get_count),
... ])
```

Routes with placeholders:

```python
>>> def get_addition(environ, start_response):
...     num1, num2 = environ["rouver.path_args"]
...     return response_with_json(start_response, {"result": num1 + num2})
>>> def numeric_arg(request, path, value):
...     return int(value)
>>> router.add_template_handler("numeric", numeric_arg)
>>> router.add_routes([
...     ("add/{numeric}/{numeric}", "GET", get_addition),
... ])
```

Routes with wildcards:

```python
>>> def get_wildcard(environ, start_response):
...     # environ["rouver.wildcard_path"] contains the remaining path
...     return respond(start_response)
>>> router.add_routes([
...     ("wild/*", "GET", get_wildcard),
... ])
```

Sub-routers:

```python
>>> def get_sub(environ, start_response):
...     return respond(start_response)
>>> sub_router = Router()
>>> sub_router.add_routes([
...     ("sub", "GET", get_sub),
... ])
>>> router.add_sub_router("parent", sub_router)
```

## Error responses

Routers return HTML error pages by default. To return JSON for an API while
keeping HTML for the rest of the site, give the API its own router.

```python
>>> from rouver.exceptions import format_exception_as_json
>>> from rouver.router import Router
>>> site = Router()
>>> api = Router(exception_formatter=format_exception_as_json)
>>> site.add_sub_router("api", api)
```

A request for a missing `/api/item` returns HTTP 404 with the following body.

```json
{"status": 404, "message": "Path '/item' not found."}
```

For `ArgumentsError`, the JSON also includes an `arguments` object mapping
each invalid field to its error message. Unexpected exceptions are logged
and formatted as a generic 500 error.

You can also assign a callable to `router.exception_formatter`. It receives
a Werkzeug `HTTPException` and returns `(content_type, body)`, where the
content type is a string and the body is bytes. Rouver sets the status,
calculates the content length, and preserves headers such as `Allow` and
`WWW-Authenticate`. If the formatter raises, the router logs the failure
and falls back to HTML. Setting `router.error_handling = False` lets
unexpected exceptions and formatter failures propagate.

## Argument Handling

```python
>>> from rouver.args import Multiplicity, parse_args
>>> from rouver.response import respond_with_json
>>> def get_count_with_args(request, path, start_response):
...     args = parse_args(request.environ, [
...         ("count", int, Multiplicity.REQUIRED),
...     ])
...     return respond_with_json({"count": args["count"]})
```

## WSGI Testing

```python
>>> from rouver.test import create_request, test_wsgi_app
>>> request = create_request("GET", "/my/path")
>>> response = test_wsgi_app(app, request)
>>> response.assert_status(HTTPStatus.OK)
```
