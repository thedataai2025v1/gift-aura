import re
import uuid

from pydantic import BaseModel, ConfigDict, field_validator

PINCODE_RE = re.compile(r"^\d{6}$")


class AddressBase(BaseModel):
    first_name: str
    last_name: str
    phone: str
    line1: str
    line2: str | None = None
    city: str
    state: str
    pincode: str
    country: str = "India"
    is_default: bool = False

    @field_validator("pincode")
    @classmethod
    def validate_pincode(cls, value: str) -> str:
        if not PINCODE_RE.match(value):
            raise ValueError("PIN code must be exactly 6 digits")
        return value


class AddressCreate(AddressBase):
    pass


class AddressUpdate(AddressBase):
    pass


class AddressRead(AddressBase):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
