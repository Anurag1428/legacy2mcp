"""A WSDL that cannot be fetched is an AdapterError naming the URL, not a
raw requests/zeep exception that reaches the user as a traceback (#745)."""

from __future__ import annotations

import pytest

from legacy2mcp.adapters.base import AdapterError
from legacy2mcp.adapters.soap.adapter import SoapAdapter
from legacy2mcp.config import SoapAdapterSettings


def test_unreachable_wsdl_raises_adapter_error_naming_the_url():
    # Port 9 is the discard port: nothing listens, so the connection is
    # refused without any network access.
    adapter = SoapAdapter("s", SoapAdapterSettings(wsdl_url="http://127.0.0.1:9/x?wsdl"))
    try:
        with pytest.raises(AdapterError) as excinfo:
            adapter.discover_tools()
    finally:
        adapter.close()

    message = str(excinfo.value)
    assert "Could not load the WSDL" in message
    assert "http://127.0.0.1:9/x?wsdl" in message


def test_unreachable_wsdl_message_hides_url_userinfo():
    adapter = SoapAdapter(
        "s", SoapAdapterSettings(wsdl_url="http://user:secret@127.0.0.1:9/x?wsdl")
    )
    try:
        with pytest.raises(AdapterError) as excinfo:
            adapter.discover_tools()
    finally:
        adapter.close()

    message = str(excinfo.value)
    assert "secret" not in message
    assert "127.0.0.1:9" in message


def test_unparseable_wsdl_raises_adapter_error(tmp_path):
    bad = tmp_path / "bad.wsdl"
    bad.write_text("this is not a WSDL", encoding="utf-8")
    adapter = SoapAdapter("s", SoapAdapterSettings(wsdl_url=str(bad)))
    try:
        with pytest.raises(AdapterError) as excinfo:
            adapter.discover_tools()
    finally:
        adapter.close()

    assert "Could not load the WSDL" in str(excinfo.value)
    assert "bad.wsdl" in str(excinfo.value)
