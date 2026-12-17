"""Unit tests for `src.database.mongodb_client` and `src.database` exports."""

from __future__ import annotations

import os
import subprocess
import sys
import unittest
from io import StringIO
from pathlib import Path
from unittest.mock import MagicMock, patch

from pymongo.errors import (
    ConfigurationError,
    ConnectionFailure,
    InvalidURI,
    OperationFailure,
    PyMongoError,
    ServerSelectionTimeoutError,
)

import src.database as database_pkg
from src.database import mongodb_client


class MongoDBClientTests(unittest.TestCase):
    """Verify client caching, collection accessors, and safe error handling."""

    SECRET_URI = "mongodb+srv://secret_user:super_secret_pass@cluster0.example.mongodb.net/?retryWrites=true&w=majority"

    def setUp(self) -> None:
        mongodb_client.close_mongo_client()

    def tearDown(self) -> None:
        mongodb_client.close_mongo_client()

    def test_package_exports(self) -> None:
        expected_exports = {
            "COLLECTION_LEGAL_DOCUMENTS",
            "COLLECTION_LEGAL_SECTIONS",
            "COLLECTION_DOCUMENT_CHUNKS",
            "VECTOR_EMBEDDING_FIELD",
            "MongoDBConnectionError",
            "get_mongo_client",
            "close_mongo_client",
            "get_database",
            "get_collection",
            "get_legal_documents_collection",
            "get_legal_sections_collection",
            "get_document_chunks_collection",
            "verify_connection",
        }
        self.assertEqual(set(database_pkg.__all__), expected_exports)
        for name in expected_exports:
            self.assertIs(getattr(database_pkg, name), getattr(mongodb_client, name))
        with self.assertRaises(AttributeError):
            _ = database_pkg.nonexistent_symbol

    def test_missing_or_blank_uri_raises_value_error(self) -> None:
        for uri_value in ("", "   "):
            with patch.dict(os.environ, {"MONGODB_URI": uri_value}, clear=False):
                with self.assertRaises(ValueError) as ctx:
                    mongodb_client.get_mongo_client()
                self.assertIn("MONGODB_URI", str(ctx.exception))

    def test_invalid_uri_raises_connection_error_without_leaking_secrets(self) -> None:
        with patch.dict(os.environ, {"MONGODB_URI": self.SECRET_URI}, clear=False):
            with patch(
                "src.database.mongodb_client.MongoClient",
                side_effect=InvalidURI(f"Bad URI: {self.SECRET_URI}"),
            ):
                with self.assertRaises(mongodb_client.MongoDBConnectionError) as ctx:
                    mongodb_client.get_mongo_client()
        message = str(ctx.exception)
        self.assertIn("Invalid MONGODB_URI configuration", message)
        self.assertNotIn("secret_user", message)
        self.assertNotIn("super_secret_pass", message)

    def test_srv_dns_failure_raises_actionable_error_without_leaking_secrets(self) -> None:
        with patch.dict(os.environ, {"MONGODB_URI": self.SECRET_URI}, clear=False):
            with patch(
                "src.database.mongodb_client.MongoClient",
                side_effect=ConfigurationError(
                    "All nameservers failed to answer the query _mongodb._tcp.cluster0.example.mongodb.net. IN SRV"
                ),
            ):
                with self.assertRaises(mongodb_client.MongoDBConnectionError) as ctx:
                    mongodb_client.get_mongo_client()
        message = str(ctx.exception)
        self.assertIn("SRV DNS resolution failed", message)
        self.assertNotIn("secret_user", message)
        self.assertNotIn("super_secret_pass", message)

    def test_get_mongo_client_reuses_cached_instance_and_closes_cleanly(self) -> None:
        first_mock_client = MagicMock()
        second_mock_client = MagicMock()
        with patch.dict(
            os.environ,
            {"MONGODB_URI": self.SECRET_URI, "MONGODB_DATABASE": ""},
            clear=False,
        ):
            with patch(
                "src.database.mongodb_client.MongoClient",
                side_effect=[first_mock_client, second_mock_client],
            ) as mongo_cls:
                c1 = mongodb_client.get_mongo_client()
                c2 = mongodb_client.get_mongo_client()
                self.assertIs(c1, first_mock_client)
                self.assertIs(c2, first_mock_client)
                mongo_cls.assert_called_once_with(
                    self.SECRET_URI, serverSelectionTimeoutMS=5000
                )

                mongodb_client.close_mongo_client()
                first_mock_client.close.assert_called_once()

                c3 = mongodb_client.get_mongo_client(server_selection_timeout_ms=2500)
                self.assertIs(c3, second_mock_client)
                self.assertEqual(mongo_cls.call_count, 2)
                mongo_cls.assert_called_with(
                    self.SECRET_URI, serverSelectionTimeoutMS=2500
                )

    def test_database_and_collection_accessors(self) -> None:
        mock_client = MagicMock()
        mock_db = MagicMock()
        mock_client.__getitem__.return_value = mock_db

        with patch.dict(
            os.environ,
            {"MONGODB_URI": self.SECRET_URI, "MONGODB_DATABASE": ""},
            clear=False,
        ):
            with patch(
                "src.database.mongodb_client.MongoClient", return_value=mock_client
            ):
                db = mongodb_client.get_database()
                self.assertIs(db, mock_db)
                mock_client.__getitem__.assert_called_with("citizen_rights_guide")

                mongodb_client.get_database("   ")
                mock_client.__getitem__.assert_called_with("citizen_rights_guide")

                docs_col = mongodb_client.get_legal_documents_collection()
                sections_col = mongodb_client.get_legal_sections_collection()
                chunks_col = mongodb_client.get_document_chunks_collection()

                self.assertIs(docs_col, mock_db["legal_documents"])
                self.assertIs(sections_col, mock_db["legal_sections"])
                self.assertIs(chunks_col, mock_db["document_chunks"])

                with self.assertRaises(ValueError) as ctx:
                    mongodb_client.get_collection("unknown_collection")
                self.assertIn("Unknown collection", str(ctx.exception))

        self.assertEqual(mongodb_client.VECTOR_EMBEDDING_FIELD, "embedding")
        self.assertIn(
            "Atlas Vector Search index",
            mongodb_client.get_document_chunks_collection.__doc__ or "",
        )

    def test_verify_connection_success_and_error_handling(self) -> None:
        mock_client = MagicMock()
        with patch.dict(
            os.environ,
            {
                "MONGODB_URI": self.SECRET_URI,
                "MONGODB_DATABASE": "custom_rights_db",
            },
            clear=False,
        ):
            with patch(
                "src.database.mongodb_client.MongoClient", return_value=mock_client
            ):
                mock_client.admin.command.return_value = {"ok": 1}
                self.assertTrue(mongodb_client.verify_connection())
                mock_client.admin.command.assert_called_with("ping")

                mock_client.admin.command.side_effect = OperationFailure(
                    f"bad auth for {self.SECRET_URI}"
                )
                with self.assertRaises(mongodb_client.MongoDBConnectionError) as ctx:
                    mongodb_client.verify_connection()
                self.assertIn("custom_rights_db", str(ctx.exception))
                self.assertNotIn("super_secret_pass", str(ctx.exception))

                for err in (
                    ServerSelectionTimeoutError("timed out"),
                    ConnectionFailure("connection refused"),
                ):
                    mock_client.admin.command.side_effect = err
                    with self.assertRaises(
                        mongodb_client.MongoDBConnectionError
                    ) as ctx:
                        mongodb_client.verify_connection()
                    self.assertIn("Unable to reach MongoDB Atlas cluster", str(ctx.exception))

                mock_client.admin.command.side_effect = ConfigurationError(
                    "SRV lookup failed"
                )
                with self.assertRaises(mongodb_client.MongoDBConnectionError) as ctx:
                    mongodb_client.verify_connection()
                self.assertIn("SRV DNS resolution failed", str(ctx.exception))

                mock_client.admin.command.side_effect = PyMongoError("unexpected")
                with self.assertRaises(mongodb_client.MongoDBConnectionError) as ctx:
                    mongodb_client.verify_connection()
                self.assertIn("Unexpected MongoDB error", str(ctx.exception))

    def test_cli_entrypoint_success_and_failure(self) -> None:
        mock_client = MagicMock()
        mock_client.admin.command.return_value = {"ok": 1}
        stdout = StringIO()
        stderr = StringIO()

        with patch.dict(
            os.environ,
            {"MONGODB_URI": self.SECRET_URI, "MONGODB_DATABASE": "citizen_rights_guide"},
            clear=False,
        ):
            with patch(
                "src.database.mongodb_client.MongoClient", return_value=mock_client
            ):
                with patch("sys.stdout", stdout), patch("sys.stderr", stderr):
                    exit_code = mongodb_client.main()
        self.assertEqual(exit_code, 0)
        self.assertIn("MongoDB Atlas connection verified", stdout.getvalue())
        self.assertEqual(stderr.getvalue(), "")
        mock_client.close.assert_called_once()

        stderr_fail = StringIO()
        with patch.dict(os.environ, {"MONGODB_URI": ""}, clear=False):
            with patch("sys.stderr", stderr_fail):
                exit_code = mongodb_client.main()
        self.assertEqual(exit_code, 1)
        self.assertIn("MONGODB_URI", stderr_fail.getvalue())

        repo_root = Path(__file__).resolve().parent.parent
        env = os.environ.copy()
        env["MONGODB_URI"] = ""
        result = subprocess.run(
            [sys.executable, "-W", "error", "-m", "src.database.mongodb_client"],
            cwd=repo_root,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("MONGODB_URI", result.stderr)
        self.assertNotIn("RuntimeWarning", result.stderr)


if __name__ == "__main__":
    unittest.main()
