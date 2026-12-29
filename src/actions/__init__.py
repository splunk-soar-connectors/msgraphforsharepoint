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
"""Explicit registration for ordinary SharePoint connector actions."""

from soar_sdk.app import App

from .add_item import ListItemSummary as AddItemSummary
from .add_item import add_item
from .copy_drive_item import copy_drive_item
from .create_folder import create_folder
from .drive_children import DriveChildrenSummary, list_drive_children
from .drives import DrivesSummary, list_drives
from .folder_items import FolderItemsSummary, list_folder_items
from .get_file import GetFileSummary, get_file
from .get_list import GetListSummary, get_list
from .list_lists import ListListsSummary, list_lists
from .make_request import make_request
from .remove_file import remove_file
from .remove_folder import remove_folder
from .sites import SitesSummary, list_sites
from .update_item import ListItemSummary as UpdateItemSummary
from .update_item import update_item
from .upload_file import UploadFileSummary, upload_file


def register_actions(app: App) -> App:
    app.register_action(
        action=copy_drive_item,
        description="Using SharePoint Site ID app config value, and given source_drive_id, copy source_item_id into a folder identified with dest values",
        action_type="generic",
        read_only=False,
        render_as="table",
        verbose="While copying the file if file_name is provided without file extension, the copied file will not have any extension.",
    )
    app.register_action(
        action=create_folder,
        description="Create new Drive item Folder using SharePoint site in asset config and provided Parent Item ID",
        action_type="generic",
        read_only=False,
        render_as="table",
    )
    app.register_action(
        action=list_folder_items,
        description="List items in a folder",
        action_type="investigate",
        read_only=True,
        render_as="table",
        verbose="List all direct children in a folder.",
        summary_type=FolderItemsSummary,
    )
    app.register_action(
        action=list_drives,
        description="Fetch the available drives (libraries) under a SharePoint site",
        action_type="investigate",
        read_only=True,
        render_as="table",
        verbose="The 'limit' parameter controls the number of records to return. Leave the parameter value blank in order to fetch all the records.",
        summary_type=DrivesSummary,
    )
    app.register_action(
        action=list_drive_children,
        description="List the items in a drive folder by drive ID or search for a specific file name if provided",
        action_type="investigate",
        read_only=True,
        render_as="table",
        summary_type=DriveChildrenSummary,
    )
    app.register_action(
        action=list_sites,
        description="Fetch the details of the SharePoint sites",
        action_type="investigate",
        read_only=True,
        render_as="table",
        verbose="The 'limit' parameter controls the number of records to return. Leave the parameter value blank in order to fetch all the records.",
        summary_type=SitesSummary,
    )
    app.register_action(
        action=list_lists,
        description="Fetch the available lists under a SharePoint site",
        action_type="investigate",
        read_only=True,
        render_as="table",
        verbose="The 'limit' parameter controls the number of records to return. Leave the parameter value blank in order to fetch all the records.",
        summary_type=ListListsSummary,
    )
    app.register_action(
        action=get_list,
        description="Retrieves a list from a SharePoint Site",
        action_type="investigate",
        read_only=True,
        render_as="table",
        verbose="The 'limit' parameter controls the number of records to return. Leave the parameter value blank in order to fetch all the records.",
        summary_type=GetListSummary,
    )
    app.register_action(
        action=add_item,
        description="Add an item to a list on a SharePoint Site",
        action_type="generic",
        read_only=False,
        render_as="table",
        summary_type=AddItemSummary,
    )
    app.register_action(
        action=update_item,
        description="Update an item in a list on a SharePoint Site",
        action_type="generic",
        read_only=False,
        render_as="table",
        summary_type=UpdateItemSummary,
    )
    app.register_action(
        action=get_file,
        description="Retrieves a file from a SharePoint site",
        action_type="generic",
        read_only=False,
        render_as="table",
        verbose="The 'file path' parameter will be considered from the <b>Shared Document</b> library in the configured Site. If the file is available under the <b>Shared Document</b> library itself, then provide only the '/' value in the 'file path' parameter.",
        summary_type=GetFileSummary,
    )
    app.register_action(
        action=upload_file,
        description="Uploads a file from the SOAR vault to a SharePoint document library",
        action_type="generic",
        read_only=False,
        render_as="table",
        summary_type=UploadFileSummary,
    )
    app.register_action(
        action=remove_file,
        description="Removes a file from a SharePoint site",
        action_type="generic",
        read_only=False,
        render_as="table",
        verbose="The 'file path' parameter will be considered from the <b>Shared Document</b> library in the configured Site. If the file is available under the <b>Shared Document</b> library itself, then provide only the '/' value in the 'file path' parameter.",
    )
    app.register_action(
        action=remove_folder,
        description="Removes a folder from a SharePoint site",
        action_type="generic",
        read_only=False,
        render_as="table",
        verbose="The 'folder path' parameter will be considered from the root of the document library specified in drive_id.",
    )
    app.make_request()(make_request)
    return app
