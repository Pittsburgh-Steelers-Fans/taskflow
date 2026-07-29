"""LDAP/AD authentication provider for taskflow."""

import os
from typing import Optional

from taskflow.auth import AuthProvider


class LDAPAuthProvider(AuthProvider):
    """Authenticates against LDAP/Active Directory using ldap3.

    Set TASKFLOW_LDAP_BIND_PASSWORD in the environment rather than
    embedding the bind password in config files.
    """

    def __init__(
        self,
        server: str,
        base_dn: str,
        bind_dn: str,
        bind_password: Optional[str] = None,
        user_filter: str = "(uid={username})",
        timeout: int = 10,
    ) -> None:
        try:
            import ldap3  # noqa: F401
        except ImportError as exc:
            raise RuntimeError(
                "ldap3 is required for LDAP auth. Install: pip install ldap3"
            ) from exc

        self.server = server
        self.base_dn = base_dn
        self.bind_dn = bind_dn
        self.bind_password = bind_password or os.environ.get(
            "TASKFLOW_LDAP_BIND_PASSWORD", ""
        )
        self.user_filter = user_filter
        self.timeout = timeout

    def _get_connection(self):
        import ldap3
        srv = ldap3.Server(self.server, connect_timeout=self.timeout)
        return ldap3.Connection(
            srv, user=self.bind_dn, password=self.bind_password,
            auto_bind=ldap3.AUTO_BIND_TLS_BEFORE_BIND,
        )

    def authenticate(self, username: str, password: str) -> bool:
        import ldap3
        conn = self._get_connection()
        conn.search(self.base_dn, self.user_filter.format(username=username), attributes=["dn"])
        if not conn.entries:
            return False
        try:
            user_conn = ldap3.Connection(
                ldap3.Server(self.server, connect_timeout=self.timeout),
                user=conn.entries[0].entry_dn,
                password=password,
                auto_bind=ldap3.AUTO_BIND_TLS_BEFORE_BIND,
            )
            return user_conn.bound
        except Exception:
            return False

    def get_display_name(self, username: str) -> Optional[str]:
        conn = self._get_connection()
        conn.search(self.base_dn, self.user_filter.format(username=username), attributes=["cn"])
        return str(conn.entries[0].cn) if conn.entries else None
