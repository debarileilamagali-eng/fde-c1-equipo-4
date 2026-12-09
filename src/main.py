from contextlib import asynccontextmanager
from pathlib import Path
from secrets import compare_digest
from typing import Literal

from fastapi import APIRouter, FastAPI, Request, Security
from fastapi.exception_handlers import http_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.routing import APIRoute
from fastapi.security import APIKeyHeader
from pydantic import BaseModel
from starlette.exceptions import HTTPException

from .config import PROJECT_ROOT, SCENARIO_FILES, load_api_key, load_scenario
from .repository import Repository, SourceUnavailable, load_repository
from .schemas import Consultation, ConsultationResponse, ErrorResponse
from .service import consult

PUBLIC_ERRORS = {
    401: ErrorResponse(error="no_autorizado", mensaje="Credenciales no válidas."),
    422: ErrorResponse(error="entrada_invalida", mensaje="La entrada no es válida."),
    500: ErrorResponse(error="error_interno", mensaje="Ocurrió un error interno."),
    503: ErrorResponse(
        error="fuente_no_disponible", mensaje="No fue posible consultar la información."
    ),
}
API_KEY_HEADER = APIKeyHeader(name="X-API-Key", auto_error=False)


class HealthResponse(BaseModel):
    status: Literal["ok"] = "ok"


def public_error(status: int) -> JSONResponse:
    return JSONResponse(status_code=status, content=PUBLIC_ERRORS[status].model_dump())


class AuthenticatedConsultationRoute(APIRoute):
    def get_route_handler(self):
        handle_request = super().get_route_handler()

        async def authenticate(request: Request):
            key = await API_KEY_HEADER(request)
            expected_key = request.app.state.api_key
            if key is None or expected_key is None or not compare_digest(
                key.encode("utf-8"), expected_key
            ):
                response = public_error(401)
                response.headers["WWW-Authenticate"] = "APIKey"
                return response

            return await handle_request(request)

        return authenticate


def create_app(
    data_dir: Path = PROJECT_ROOT / "data", dotenv_path: Path = PROJECT_ROOT / ".env"
) -> FastAPI:
    @asynccontextmanager
    async def lifespan(application: FastAPI):
        scenario = load_scenario(dotenv_path)
        application.state.api_key = load_api_key(dotenv_path)
        try:
            application.state.repository = load_repository(data_dir, SCENARIO_FILES[scenario])
        except SourceUnavailable:
            application.state.repository = None
        yield

    application = FastAPI(title="Energía del Litoral", lifespan=lifespan)
    consultation_router = APIRouter(route_class=AuthenticatedConsultationRoute)

    @application.exception_handler(RequestValidationError)
    async def invalid_input(_request: Request, _error: RequestValidationError):
        return public_error(422)

    @application.exception_handler(HTTPException)
    async def invalid_body(request: Request, error: HTTPException):
        if error.status_code == 400 and request.scope.get("endpoint") is consultation:
            return public_error(422)
        return await http_exception_handler(request, error)

    @application.exception_handler(Exception)
    async def unexpected_error(_request: Request, _error: Exception):
        return public_error(500)

    @application.get(
        "/health",
        response_model=HealthResponse,
        responses={503: {"model": ErrorResponse}},
    )
    def health(request: Request):
        if request.app.state.repository is None:
            return public_error(503)
        return HealthResponse()

    @consultation_router.post(
        "/api/v1/cortes/consulta",
        response_model=ConsultationResponse,
        responses={status: {"model": ErrorResponse} for status in (401, 422, 500, 503)},
        dependencies=[Security(API_KEY_HEADER)],
    )
    def consultation(query: Consultation, request: Request):
        repository: Repository | None = request.app.state.repository
        if repository is None:
            return public_error(503)
        return consult(query, repository)

    application.include_router(consultation_router)
    return application


app = create_app()
