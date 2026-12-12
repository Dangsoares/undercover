from fastapi.routing import APIRoute

from backend.main import app


def test_every_operation_has_an_id_and_a_one_line_docstring():
    routes = [route for route in app.routes if isinstance(route, APIRoute)]
    for route in routes:
        assert route.operation_id, route.path
        assert route.description, route.path
        assert "\n" not in route.description.strip(), route.path


def test_no_operation_has_optional_inputs():
    schema = app.openapi()
    models = schema["components"]["schemas"]
    for path, operations in schema["paths"].items():
        for operation in operations.values():
            for parameter in operation.get("parameters", []):
                assert parameter["required"], (path, parameter["name"])
            if "requestBody" in operation:
                assert operation["requestBody"]["required"], path
                ref = operation["requestBody"]["content"]["application/json"]
                model = models[ref["schema"]["$ref"].split("/")[-1]]
                assert set(model["properties"]) == set(model["required"]), path
