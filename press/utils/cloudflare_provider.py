# press/press/utils/cloudflare_provider.py

from __future__ import annotations
import time
import CloudFlare
from .dns_provider import DNSProvider, DNSProviderError

class CloudflareProvider(DNSProvider):
    def __init__(self, api_token: str):
        self.cf = CloudFlare.CloudFlare(token=api_token)

    def create_txt(self, zone_id: str, name: str, value: str) -> None:
        try:
            self.cf.zones.dns_records.post(zone_id, data={
                'type': 'TXT',
                'name': name,
                'content': value,
                'ttl': 120
            })
        except Exception as e:
            raise DNSProviderError(f"Error creating TXT record {name}: {e}")

    def delete_txt(self, zone_id: str, name: str, value: str) -> None:
        try:
            records = self.cf.zones.dns_records.get(zone_id, params={'type': 'TXT', 'name': name})
            for rec in records:
                if rec['content'] == value:
                    self.cf.zones.dns_records.delete(zone_id, rec['id'])
        except Exception as e:
            raise DNSProviderError(f"Error deleting TXT record {name}: {e}")

    def wait_for_txt(self, zone_id: str, name: str, value: str, timeout: int = 60) -> bool:
        """Poll until TXT record is visible."""
        start = time.time()
        while time.time() - start < timeout:
            records = self.cf.zones.dns_records.get(zone_id, params={'type': 'TXT', 'name': name})
            if any(rec['content'] == value for rec in records):
                return True
            time.sleep(5)
        raise DNSProviderError(f"TXT record {name} not found after {timeout} seconds")
