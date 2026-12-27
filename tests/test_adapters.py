from types import SimpleNamespace

import requests.adapters
from requests.adapters import HTTPAdapter


def test_request_url_handles_leading_path_separators():
    """See also https://github.com/psf/requests/issues/6643."""
    a = requests.adapters.HTTPAdapter()
    p = requests.Request(method="GET", url="http://127.0.0.1:10000//v:h").prepare()
    assert "//v:h" == a.request_url(p, {})


def test_pathlike_verify_file_included_in_pool_key(tmp_path):
    ca_bundle = tmp_path / "ca.crt"
    ca_bundle.touch()
    request = requests.PreparedRequest()
    request.prepare(method="GET", url="https://example.com/")

    _, pool_kwargs = HTTPAdapter().build_connection_pool_key_attributes(
        request, verify=ca_bundle
    )

    assert pool_kwargs["ca_certs"] == str(ca_bundle)


def test_pathlike_verify_directory_included_in_pool_key(tmp_path):
    request = requests.PreparedRequest()
    request.prepare(method="GET", url="https://example.com/")

    _, pool_kwargs = HTTPAdapter().build_connection_pool_key_attributes(
        request, verify=tmp_path
    )

    assert pool_kwargs["ca_cert_dir"] == str(tmp_path)


def test_cert_verify_accepts_pathlike_ca_bundle(tmp_path):
    ca_bundle = tmp_path / "ca.crt"
    ca_bundle.touch()
    conn = SimpleNamespace(ca_cert_dir=None)

    HTTPAdapter().cert_verify(conn, "https://example.com/", verify=ca_bundle, cert=None)

    assert conn.ca_certs == str(ca_bundle)
    assert conn.ca_cert_dir is None
