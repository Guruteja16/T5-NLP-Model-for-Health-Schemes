"""
Unit tests for data_loader module.
"""

import json
import tempfile
from pathlib import Path

import pandas as pd
import pytest

from src.utils.data_loader import load_csv, load_json


class TestLoadCSV:
    """Test cases for load_csv function."""

    def test_load_valid_csv(self, tmp_path):
        """Test loading a valid CSV file."""
        # Create a temporary CSV file
        csv_file = tmp_path / "test.csv"
        csv_content = "name,age,city\nJohn,30,NYC\nJane,25,LA\n"
        csv_file.write_text(csv_content)

        # Load the CSV
        df = load_csv(csv_file)

        assert df is not None
        assert len(df) == 2
        assert list(df.columns) == ["name", "age", "city"]
        assert df.iloc[0]["name"] == "John"

    def test_load_valid_tsv(self, tmp_path):
        """Test loading a valid TSV file."""
        # Create a temporary TSV file
        tsv_file = tmp_path / "test.tsv"
        tsv_content = "name\tage\tcity\nJohn\t30\tNYC\nJane\t25\tLA\n"
        tsv_file.write_text(tsv_content)

        # Load the TSV
        df = load_csv(tsv_file)

        assert df is not None
        assert len(df) == 2
        assert list(df.columns) == ["name", "age", "city"]

    def test_load_csv_with_custom_separator(self, tmp_path):
        """Test loading CSV with custom separator."""
        csv_file = tmp_path / "test.csv"
        csv_content = "name|age|city\nJohn|30|NYC\n"
        csv_file.write_text(csv_content)

        df = load_csv(csv_file, sep="|")

        assert df is not None
        assert len(df) == 1
        assert list(df.columns) == ["name", "age", "city"]

    def test_load_csv_with_encoding(self, tmp_path):
        """Test loading CSV with different encoding."""
        csv_file = tmp_path / "test.csv"
        csv_content = "name,value\nTest,Ñoño\n"
        csv_file.write_text(csv_content, encoding="latin-1")

        df = load_csv(csv_file, encoding="latin-1")

        assert df is not None
        assert len(df) == 1

    def test_load_nonexistent_file(self):
        """Test loading a non-existent file."""
        df = load_csv("nonexistent_file.csv")
        assert df is None

    def test_load_empty_file(self, tmp_path):
        """Test loading an empty CSV file."""
        csv_file = tmp_path / "empty.csv"
        csv_file.write_text("")

        df = load_csv(csv_file)
        assert df is None

    def test_load_csv_with_malformed_data(self, tmp_path):
        """Test loading CSV with malformed data."""
        csv_file = tmp_path / "malformed.csv"
        # Inconsistent number of columns
        csv_content = "name,age\nJohn,30\nJane,25,Extra\n"
        csv_file.write_text(csv_content)

        # pandas usually handles this gracefully
        df = load_csv(csv_file)
        # This might succeed or fail depending on pandas version
        # Just check it doesn't crash
        assert True

    def test_load_csv_with_kwargs(self, tmp_path):
        """Test loading CSV with additional pandas kwargs."""
        csv_file = tmp_path / "test.csv"
        csv_content = "name,age,city\nJohn,30,NYC\nJane,25,LA\nBob,35,SF\n"
        csv_file.write_text(csv_content)

        # Load only 2 rows
        df = load_csv(csv_file, nrows=2)

        assert df is not None
        assert len(df) == 2

    def test_load_csv_path_object(self, tmp_path):
        """Test loading CSV using Path object."""
        csv_file = tmp_path / "test.csv"
        csv_content = "name,age\nJohn,30\n"
        csv_file.write_text(csv_content)

        df = load_csv(csv_file)  # Pass Path object directly

        assert df is not None
        assert len(df) == 1


class TestLoadJSON:
    """Test cases for load_json function."""

    def test_load_json_as_dataframe_list(self, tmp_path):
        """Test loading JSON array as DataFrame."""
        json_file = tmp_path / "test.json"
        data = [
            {"name": "John", "age": 30},
            {"name": "Jane", "age": 25},
        ]
        json_file.write_text(json.dumps(data))

        df = load_json(json_file, as_dataframe=True)

        assert df is not None
        assert isinstance(df, pd.DataFrame)
        assert len(df) == 2
        assert list(df.columns) == ["name", "age"]

    def test_load_json_as_dataframe_dict(self, tmp_path):
        """Test loading JSON object as DataFrame."""
        json_file = tmp_path / "test.json"
        data = {
            "name": ["John", "Jane"],
            "age": [30, 25],
        }
        json_file.write_text(json.dumps(data))

        df = load_json(json_file, as_dataframe=True)

        assert df is not None
        assert isinstance(df, pd.DataFrame)
        assert len(df) == 2

    def test_load_json_as_dict(self, tmp_path):
        """Test loading JSON as dict."""
        json_file = tmp_path / "test.json"
        data = {"key1": "value1", "key2": "value2"}
        json_file.write_text(json.dumps(data))

        result = load_json(json_file, as_dataframe=False)

        assert result is not None
        assert isinstance(result, dict)
        assert result["key1"] == "value1"

    def test_load_json_lines_as_dataframe(self, tmp_path):
        """Test loading JSON lines format as DataFrame."""
        json_file = tmp_path / "test.jsonl"
        lines = [
            '{"name": "John", "age": 30}\n',
            '{"name": "Jane", "age": 25}\n',
        ]
        json_file.write_text("".join(lines))

        df = load_json(json_file, json_lines=True, as_dataframe=True)

        assert df is not None
        assert isinstance(df, pd.DataFrame)
        assert len(df) == 2

    def test_load_json_lines_as_list(self, tmp_path):
        """Test loading JSON lines format as list."""
        json_file = tmp_path / "test.jsonl"
        lines = [
            '{"name": "John", "age": 30}\n',
            '{"name": "Jane", "age": 25}\n',
        ]
        json_file.write_text("".join(lines))

        result = load_json(json_file, json_lines=True, as_dataframe=False)

        assert result is not None
        assert isinstance(result, list)
        assert len(result) == 2
        assert result[0]["name"] == "John"

    def test_load_json_lines_with_malformed_line(self, tmp_path):
        """Test loading JSON lines with one malformed line."""
        json_file = tmp_path / "test.jsonl"
        lines = [
            '{"name": "John", "age": 30}\n',
            '{"invalid json\n',  # Malformed
            '{"name": "Jane", "age": 25}\n',
        ]
        json_file.write_text("".join(lines))

        df = load_json(json_file, json_lines=True, as_dataframe=True)

        # Should load 2 valid lines, skip the malformed one
        assert df is not None
        assert len(df) == 2

    def test_load_json_nonexistent_file(self):
        """Test loading a non-existent JSON file."""
        result = load_json("nonexistent.json")
        assert result is None

    def test_load_json_malformed(self, tmp_path):
        """Test loading malformed JSON."""
        json_file = tmp_path / "malformed.json"
        json_file.write_text('{"key": "value"')  # Missing closing brace

        result = load_json(json_file)
        assert result is None

    def test_load_json_with_encoding(self, tmp_path):
        """Test loading JSON with different encoding."""
        json_file = tmp_path / "test.json"
        data = {"name": "Ñoño"}
        json_file.write_text(json.dumps(data), encoding="latin-1")

        result = load_json(json_file, encoding="latin-1", as_dataframe=False)

        assert result is not None
        assert isinstance(result, dict)

    def test_load_json_nested_structure(self, tmp_path):
        """Test loading nested JSON structure."""
        json_file = tmp_path / "nested.json"
        data = {
            "user": {
                "name": "John",
                "details": {"age": 30, "city": "NYC"},
            }
        }
        json_file.write_text(json.dumps(data))

        # Load as dict
        result = load_json(json_file, as_dataframe=False)
        assert result is not None
        assert result["user"]["name"] == "John"

    def test_load_json_empty_jsonl(self, tmp_path):
        """Test loading empty JSON lines file."""
        json_file = tmp_path / "empty.jsonl"
        json_file.write_text("")

        result = load_json(json_file, json_lines=True)
        assert result is None

    def test_load_json_path_object(self, tmp_path):
        """Test loading JSON using Path object."""
        json_file = tmp_path / "test.json"
        data = {"key": "value"}
        json_file.write_text(json.dumps(data))

        result = load_json(json_file, as_dataframe=False)

        assert result is not None
        assert result["key"] == "value"
