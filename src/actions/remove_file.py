# Copyright (c) 2026 Splunk Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
"""SDK action boundary for the SharePoint remove_file action."""

from soar_sdk.params import Params, Param
from soar_sdk.abstract import SOARClient
from soar_sdk.action_results import ActionOutput, ActionResult
from soar_sdk.exceptions import ActionFailure
from ..auth import get_graph_client
from ._graph import _request_graph
from ._paths import encode_path, encode_path_segment
from .drives import drive_root_endpoint
from ..asset import Asset


class RemoveFileParams(Params):
    file_name: str = Param(description="File name to remove")
    file_path: str = Param(description="Folder path on site")
    drive_id: str | None = Param(
        description="The file is searched in this drive. If no drive is specified, the default drive will be used",
        cef_types=["sharepoint drive id"],
    )


def _file_endpoint(
    site_id: str, drive_id: str | None, file_path: str, file_name: str
) -> tuple[str, str]:
    try:
        encoded_path = encode_path(file_path, allow_empty=True)
        encoded_name = encode_path_segment(file_name)
    except ValueError as exc:
        raise ValueError(f"Invalid file path: {exc}") from exc
    if drive_id:
        try:
            encode_path_segment(drive_id)
        except ValueError as exc:
            raise ValueError(f"Invalid drive id: {exc}") from exc
    metadata_endpoint = (
        f"{drive_root_endpoint(site_id, drive_id)}/root:/{encoded_path}/{encoded_name}"
    )
    return metadata_endpoint, encoded_name


def remove_file(
    params: RemoveFileParams, soar: SOARClient, asset: Asset
) -> list[ActionOutput]:
    """Delete a file using the legacy metadata endpoint and success message."""
    if not asset.site_id:
        return ActionResult(
            False,
            "The asset configuration parameter 'Sharepoint Site ID' is required "
            "for removing a file from specific site",
            params.model_dump(by_alias=True),
        )

    try:
        metadata_endpoint, _ = _file_endpoint(
            asset.site_id, params.drive_id, params.file_path, params.file_name
        )
    except ValueError as exc:
        return ActionResult(False, str(exc), params.model_dump(by_alias=True))
    try:
        with get_graph_client(asset) as graph:
            _request_graph(graph, "DELETE", metadata_endpoint)
    except ActionFailure as exc:
        exc.set_action_name("remove_file")
        return ActionResult(False, str(exc), params.model_dump(by_alias=True))

    soar.set_message("Successfully deleted file")
    return []
