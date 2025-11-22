"""
DNS Manager for Press

Provides a unified interface to DNS providers (Cloudflare, Route53, etc.)
based on the configuration in the Root Domain document.
"""

from __future__ import annotations
import frappe

from .dns_provider import DNSProvider, DNSProviderError
from .cloudflare_provider import CloudflareProvider

# Optional: import your Route53 wrapper if you implement it
# from .route53_provider import Route53Provider

class DNSManagerError(Exception):
    pass

class DNSManager:
    """Factory and helper to return DNSProvider instances."""

    @staticmethod
    def for_domain(root_domain_doc: frappe._dict | dict | str) -> DNSProvider:
        """
        Returns a DNSProvider instance based on Root Domain configuration.

        :param root_domain_doc: Root Domain name (str) or document (dict/frappe._dict)
        :return: DNSProvider instance
        """
        # Fetch document if only name provided
        if isinstance(root_domain_doc, str):
            root_domain_doc = frappe.get_doc("Root Domain", root_domain_doc)
        elif isinstance(root_domain_doc, dict):
            root_domain_doc = frappe._dict(root_domain_doc)

        provider_type = getattr(root_domain_doc, "dns_provider", None)
        if not provider_type:
            raise DNSManagerError(f"Root Domain {root_domain_doc.name} has no dns_provider set")

        if provider_type.lower() == "cloudflare":
            api_token = getattr(root_domain_doc, "cloudflare_api_token", None)
            if not api_token:
                raise DNSManagerError("Cloudflare API token not set in Root Domain")
            return CloudflareProvider(api_token=api_token)

        elif provider_type.lower() == "route53":
            # Ensure you implement route53_provider.py
            from .route53_provider import Route53Provider
            aws_access_key = getattr(root_domain_doc, "aws_access_key_id", None)
            aws_secret_key = getattr(root_domain_doc, "aws_secret_access_key", None)
            region_name = getattr(root_domain_doc, "aws_region", "us-east-1")
            if not aws_access_key or not aws_secret_key:
                raise DNSManagerError("Route53 AWS credentials not set in Root Domain")
            return Route53Provider(
                aws_access_key_id=aws_access_key,
                aws_secret_access_key=aws_secret_key,
                region_name=region_name
            )

        else:
            raise DNSManagerError(f"Unsupported dns_provider '{provider_type}' for domain {root_domain_doc.name}")

