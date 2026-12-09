from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

from .repository import Address, normalize_address

Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, strict=True)]
DoorNumber = Annotated[
    str, StringConstraints(strip_whitespace=True, pattern=r"^[0-9]+$", strict=True)
]


class AddressQuery(BaseModel):
    model_config = ConfigDict(extra="forbid")

    calle: Text
    numero: DoorNumber
    localidad: Text

    @property
    def address(self) -> Address:
        return normalize_address(self.calle, self.numero, self.localidad)


class SupplyQuery(BaseModel):
    model_config = ConfigDict(extra="forbid")

    nro_suministro: Text


class CombinedQuery(AddressQuery, SupplyQuery):
    pass


Consultation = AddressQuery | SupplyQuery | CombinedQuery


class CutResponse(BaseModel):
    corte_id: str
    estado: str
    eta_restitucion: str | None
    actualizado_en: str


class ConsultationResponse(BaseModel):
    resultado: str
    zona_id: str | None
    corte: CutResponse | None
    mensaje: str


class ErrorResponse(BaseModel):
    error: str
    mensaje: str
