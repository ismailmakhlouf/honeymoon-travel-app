"""
Lakebase Service - Singleton database connection manager for Databricks Lakebase.

Provides a single connection that auto-refreshes after 59 minutes.
"""

import os
import time
import uuid
from typing import Any, List, Optional

import psycopg2
from databricks.sdk import WorkspaceClient


def _clean_env(value: str) -> str:
    """Remove surrounding quotes from environment variable values."""
    if value is None:
        return None
    value = value.strip()
    if (value.startswith("'") and value.endswith("'")) or \
       (value.startswith('"') and value.endswith('"')):
        return value[1:-1]
    return value


class Lakebase:
    """Singleton Lakebase service for database connectivity."""

    _instance: Optional["Lakebase"] = None
    _connection: Optional[Any] = None
    _connection_time: Optional[float] = None
    _CONNECTION_TIMEOUT_SECONDS = 59 * 60  # 59 minutes

    def __new__(cls) -> "Lakebase":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def _is_connection_expired(self) -> bool:
        """Check if the current connection has expired (>59 minutes old)."""
        if self._connection_time is None:
            return True
        elapsed = time.time() - self._connection_time
        return elapsed >= self._CONNECTION_TIMEOUT_SECONDS

    def _create_connection(self) -> Any:
        """Create a new database connection using Databricks SDK."""
        # Get and clean environment variables
        host = _clean_env(os.getenv("DATABRICKS_HOST"))
        client_id = _clean_env(os.getenv("DATABRICKS_CLIENT_ID"))
        client_secret = _clean_env(os.getenv("DATABRICKS_CLIENT_SECRET"))
        instance_name = _clean_env(os.getenv("LAKEBASE_INSTANCE_NAME"))
        db_name = _clean_env(os.getenv("LAKEBASE_DB_NAME"))
        db_user = "2025_vibe_coding"  # Hardcoded group name as per instructions

        # Initialize Databricks workspace client with host
        workspace_client = WorkspaceClient(
            host=host,
            client_id=client_id,
            client_secret=client_secret,
        )

        # Generate database credential
        cred = workspace_client.database.generate_database_credential(
            request_id=str(uuid.uuid4()),
            instance_names=[instance_name]
        )

        # Get instance details
        instance = workspace_client.database.get_database_instance(name=instance_name)

        # Create psycopg2 connection
        connection = psycopg2.connect(
            host=instance.read_write_dns,
            dbname=db_name,
            user=db_user,
            password=cred.token,
            sslmode="require",
        )

        return connection

    def _ensure_connection(self) -> None:
        """Ensure we have a valid, non-expired connection."""
        if self._connection is None or self._is_connection_expired():
            # Close existing connection if any
            if self._connection is not None:
                try:
                    self._connection.close()
                except Exception:
                    pass

            # Create new connection
            self._connection = self._create_connection()
            self._connection_time = time.time()

    @classmethod
    def query(cls, sql: str) -> List[Any]:
        """
        Execute a SQL query and return results.

        Args:
            sql: The SQL query string to execute.

        Returns:
            List of rows returned by the query.

        Raises:
            Exception: If the query fails.
        """
        instance = cls()
        instance._ensure_connection()

        try:
            with instance._connection.cursor() as cursor:
                cursor.execute(sql)
                
                # Try to fetch results, but handle queries that don't return rows
                # (like CREATE, DROP, etc.)
                try:
                    rows = cursor.fetchall()
                except Exception:
                    rows = []
                
                instance._connection.commit()
                return rows
        except Exception as e:
            # Rollback on error to reset transaction state
            instance._connection.rollback()
            raise e

    @classmethod
    def get_schema_name(cls) -> str:
        """
        Get the schema name derived from user email.

        Returns:
            Schema name based on MY_EMAIL environment variable.
        """
        email = _clean_env(os.getenv("MY_EMAIL", ""))
        # Extract username from email and replace dots/special chars with underscores
        if "@" in email:
            username = email.split("@")[0]
        else:
            username = email
        return username.replace(".", "_").replace("-", "_").lower()
