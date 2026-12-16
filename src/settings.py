from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Read the registration table and model from BOOKING_ variables."""

    model_config = SettingsConfigDict(env_prefix="BOOKING_", str_strip_whitespace=True)

    table_name: str = Field(min_length=1)
    model_id: str = Field(min_length=1)
