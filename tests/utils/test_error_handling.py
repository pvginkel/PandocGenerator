"""Tests for error handling utilities."""

import json

from pydantic import BaseModel

from app.exceptions import (
    ConversionFailedException,
    FileNotFoundException,
    InvalidFileTypeException,
    InvalidOperationException,
    RecordNotFoundException,
)
from app.utils.error_handling import handle_api_errors


class TestErrorHandlingDecorator:
    """Tests for handle_api_errors decorator."""

    def test_successful_execution(self, app):
        """Test that decorator allows successful execution."""

        @handle_api_errors
        def success_endpoint():
            return {"result": "success"}, 200

        with app.app_context():
            result = success_endpoint()
            # When successful, the decorator returns the result directly
            response, status = result
            assert status == 200
            assert response == {"result": "success"}

    def test_validation_error(self, app, client):
        """Test that ValidationError is handled correctly."""

        class TestSchema(BaseModel):
            field: int

        @handle_api_errors
        def validation_error_endpoint():
            # Trigger validation error
            TestSchema(field="not_an_int")
            return {"result": "success"}, 200

        with app.app_context():
            response, status = validation_error_endpoint()
            assert status == 400

            data = json.loads(response.data)
            assert data["error"] == "Validation failed"
            assert "errors" in data["details"]

    def test_record_not_found_exception(self, app, client):
        """Test that RecordNotFoundException is handled correctly."""

        @handle_api_errors
        def not_found_endpoint():
            raise RecordNotFoundException("Document", "test.pdf")

        with app.app_context():
            response, status = not_found_endpoint()
            assert status == 404

            data = json.loads(response.data)
            assert data["error"] == "Document test.pdf was not found"
            assert data["code"] == "RECORD_NOT_FOUND"

    def test_file_not_found_exception(self, app, client):
        """Test that FileNotFoundException is handled correctly."""

        @handle_api_errors
        def file_not_found_endpoint():
            raise FileNotFoundException("missing.txt")

        with app.app_context():
            response, status = file_not_found_endpoint()
            assert status == 404

            data = json.loads(response.data)
            assert data["error"] == "File missing.txt was not found"
            assert data["code"] == "FILE_NOT_FOUND"

    def test_invalid_file_type_exception(self, app, client):
        """Test that InvalidFileTypeException is handled correctly."""

        @handle_api_errors
        def invalid_type_endpoint():
            raise InvalidFileTypeException(".exe")

        with app.app_context():
            response, status = invalid_type_endpoint()
            assert status == 400

            data = json.loads(response.data)
            assert data["error"] == "File type .exe is not supported"
            assert data["code"] == "INVALID_FILE_TYPE"

    def test_conversion_failed_exception(self, app, client):
        """Test that ConversionFailedException is handled correctly."""

        @handle_api_errors
        def conversion_failed_endpoint():
            raise ConversionFailedException("Pandoc exited with error")

        with app.app_context():
            response, status = conversion_failed_endpoint()
            assert status == 500

            data = json.loads(response.data)
            assert "Conversion failed" in data["error"]
            assert data["code"] == "CONVERSION_FAILED"

    def test_invalid_operation_exception(self, app, client):
        """Test that InvalidOperationException is handled correctly."""

        @handle_api_errors
        def invalid_operation_endpoint():
            raise InvalidOperationException("delete file", "file is locked")

        with app.app_context():
            response, status = invalid_operation_endpoint()
            assert status == 409

            data = json.loads(response.data)
            assert "Cannot delete file" in data["error"]
            assert data["code"] == "INVALID_OPERATION"

    def test_generic_exception(self, app, client):
        """Test that generic Exception is handled correctly."""

        @handle_api_errors
        def generic_error_endpoint():
            raise Exception("Something went wrong")

        with app.app_context():
            response, status = generic_error_endpoint()
            assert status == 500

            data = json.loads(response.data)
            assert data["error"] == "Internal server error"
            assert "Something went wrong" in data["details"]["message"]
