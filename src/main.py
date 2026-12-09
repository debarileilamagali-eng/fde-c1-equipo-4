from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, Request
from fastapi.exception_handlers import http_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from starlette.exceptions import HTTPException

from .config import PROJECT_ROOT, SCENARIO_FILES, load_scenario
from .repository import Repository, SourceUnavailable, load_repository
from .schemas import Consultation, ConsultationResponse, ErrorResponse
from .service import consult

PUBLIC_ERRORS = {
    422: ErrorResponse(error="entrada_invalida", mensaje="La entrada no es válida."),
    500: ErrorResponse(error="error_interno", mensaje="Ocurrió un error interno."),
    503: ErrorResponse(
        error="fuente_no_disponible", mensaje="No fue posible consultar la información."
    ),
}


class HealthResponse(BaseModel):
    status: Literal["ok"] = "ok"


def public_error(status: int) -> JSONResponse:
    return JSONResponse(status_code=status, content=PUBLIC_ERRORS[status].model_dump())


def create_app(
    data_dir: Path = PROJECT_ROOT / "data", dotenv_path: Path = PROJECT_ROOT / ".env"
) -> FastAPI:
    @asynccontextmanager
    async def lifespan(application: FastAPI):
        scenario = load_scenario(dotenv_path)
        try:
            application.state.repository = load_repository(data_dir, SCENARIO_FILES[scenario])
        except SourceUnavailable:
            application.state.repository = None
        yield

    application = FastAPI(title="Energía del Litoral", lifespan=lifespan)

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

    @application.post(
        "/api/v1/cortes/consulta",
        response_model=ConsultationResponse,
        responses={status: {"model": ErrorResponse} for status in (422, 500, 503)},
    )
    def consultation(query: Consultation, request: Request):
        repository: Repository | None = request.app.state.repository
        if repository is None:
            return public_error(503)
        return consult(query, repository)

    return application


app = create_app()
