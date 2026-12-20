from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


# Base for all DTOs: snake_case in Python <-> camelCase in JSON; can be built from SQLAlchemy objects.
# str_strip_whitespace: every text field is trimmed
class CamelModel(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel, populate_by_name=True, from_attributes=True, str_strip_whitespace=True
    )
