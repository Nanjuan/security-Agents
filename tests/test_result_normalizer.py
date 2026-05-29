"""Result normalizer tests."""

from pathlib import Path

from app.mcp_servers import result_normalizer_mcp
from app.utils.validation import is_valid


NMAP_XML = """<?xml version="1.0"?>
<nmaprun>
  <host>
    <address addr="192.168.1.10" addrtype="ipv4"/>
    <ports>
      <port protocol="tcp" portid="22">
        <state state="open"/>
        <service name="ssh"/>
      </port>
    </ports>
  </host>
</nmaprun>
"""


def test_normalize_nmap_result(tmp_path):
    artifact = tmp_path / "scan.xml"
    artifact.write_text(NMAP_XML)
    result = result_normalizer_mcp.normalize_nmap_result("tech_org", "192.168.1.10", str(artifact))
    assert result["project_id"] == "tech_org"
    assert result["tool"]["name"] == "nmap"
    assert len(result["findings"]) >= 1
    assert result["findings"][0]["evidence"]["port"] == 22


def test_normalize_recon_result():
    result = result_normalizer_mcp.normalize_recon_result("tech_org", "example.com", "1.2.3.4", "dig")
    assert result["target"]["value"] == "example.com"
    assert len(result["findings"]) == 1


def test_normalized_result_schema():
    result = result_normalizer_mcp.normalize_generic_result("tech_org", "curl", "https://example.com", "ok")
    assert is_valid("normalized_result.schema.json", result)
