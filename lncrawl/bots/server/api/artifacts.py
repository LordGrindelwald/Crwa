# lncrawl/bots/server/api/artifacts.py

from fastapi import APIRouter, Depends, Query
from starlette.responses import FileResponse

from ..context import ServerContext
from ..models._base import Artifact
from ..security import get_current_user

router = APIRouter(
    prefix="/artifacts",
    tags=["Artifacts"],
    dependencies=[Depends(get_current_user)],
)


@router.get(
    "/{artifact_id}",
    response_model=Artifact,
    summary="Get artifact details",
)
async def get_artifact(
    artifact_id: int,
    context: ServerContext = Depends(),
):
    return await context.artifacts.get_artifact(artifact_id)


@router.get(
    "/{artifact_id}/download",
    response_class=FileResponse,
    summary="Download artifact",
)
async def download_artifact(
    artifact_id: int,
    context: ServerContext = Depends(),
):
    path = await context.artifacts.get_artifact_path(artifact_id)
    return FileResponse(path, filename=path.name)

