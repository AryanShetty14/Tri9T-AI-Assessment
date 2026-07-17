from pydantic import BaseModel


class VersionDiffResponse(BaseModel):

    path: str
    status: str

    old_hash: str | None = None
    new_hash: str | None = None