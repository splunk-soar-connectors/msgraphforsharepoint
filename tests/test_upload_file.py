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
"""Focused tests for SharePoint upload path and streaming behavior."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread

import httpx
import pytest

from src.actions.upload_file import (
    _ReplayableFileChunks,
    _file_chunks,
    _upload_endpoint,
)


def test_upload_endpoint_targets_default_drive_library_root() -> None:
    assert (
        _upload_endpoint("site-id", None, None, "report.pdf")
        == "/sites/site-id/drive/root:/report.pdf:/content"
    )


def test_upload_endpoint_targets_drive_and_encoded_folder_path() -> None:
    assert (
        _upload_endpoint(
            "site-id", "drive-id", "Shared Documents/Reports", "Q1 report.pdf"
        )
        == "/sites/site-id/drives/drive-id/root:/Shared%20Documents/Reports/Q1%20report.pdf:/content"
    )


@pytest.mark.parametrize(
    ("file_path", "file_name"),
    [
        ("../outside", "report.pdf"),
        ("Reports", "../report.pdf"),
        ("Reports", "bad/name.pdf"),
    ],
)
def test_upload_endpoint_rejects_traversal_and_path_delimiters(
    file_path: str, file_name: str
) -> None:
    with pytest.raises(ValueError, match="Invalid file path or name"):
        _upload_endpoint("site-id", None, file_path, file_name)


def test_upload_endpoint_rejects_drive_id_path_delimiters() -> None:
    with pytest.raises(ValueError, match="Invalid drive ID"):
        _upload_endpoint("site-id", "bad/drive-id", "Reports", "report.pdf")


def test_file_chunks_read_in_bounded_blocks() -> None:
    content = b"0123456789"
    chunks = list(_file_chunks(BytesIO(content), chunk_size=3))

    assert b"".join(chunks) == content
    assert [len(chunk) for chunk in chunks] == [3, 3, 3, 1]


def test_upload_body_can_be_replayed_after_unauthorized_response() -> None:
    content = b"file content split across chunks"
    received_bodies: list[bytes] = []

    class UnauthorizedThenSuccessHandler(BaseHTTPRequestHandler):
        def do_PUT(self) -> None:
            body_length = int(self.headers["Content-Length"])
            received_bodies.append(self.rfile.read(body_length))
            self.send_response(401 if len(received_bodies) == 1 else 200)
            self.send_header("Content-Length", "0")
            self.end_headers()

        def log_message(self, _format: str, *args: object) -> None:
            pass

    class RetryOnceAuth(httpx.Auth):
        def auth_flow(self, request: httpx.Request):
            response = yield request
            if response.status_code == 401:
                yield request

    with TemporaryDirectory() as directory:
        file_path = Path(directory) / "upload.bin"
        file_path.write_bytes(content)
        server = ThreadingHTTPServer(("127.0.0.1", 0), UnauthorizedThenSuccessHandler)
        server_thread = Thread(target=server.serve_forever)
        server_thread.start()
        try:
            with httpx.Client(auth=RetryOnceAuth()) as client:
                response = client.put(
                    f"http://127.0.0.1:{server.server_port}/upload",
                    headers={"Content-Length": str(len(content))},
                    content=_ReplayableFileChunks(
                        lambda: file_path.open("rb"), chunk_size=5
                    ),
                )
        finally:
            server.shutdown()
            server.server_close()
            server_thread.join()

    assert response.status_code == 200
    assert received_bodies == [content, content]
