"""
Data loading utilities for HealthBuddy AI.

Provides functions to load CSV and JSON files with proper error handling.
"""

import json
import logging
from pathlib import Path
from typing import Dict, List, Optional, Union

import pandas as pd

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def load_csv(
    file_path: Union[str, Path],
    encoding: str = "utf-8",
    sep: Optional[str] = None,
    **kwargs,
) -> Optional[pd.DataFrame]:
    """
    Load CSV or TSV file into a pandas DataFrame.

    Handles FileNotFoundError and encoding errors gracefully.
    Automatically detects separator if not provided.

    Args:
        file_path: Path to the CSV/TSV file
        encoding: File encoding (default: utf-8)
        sep: Column separator (default: auto-detect)
        **kwargs: Additional arguments passed to pd.read_csv()

    Returns:
        pandas DataFrame if successful, None if error occurs

    Raises:
        None (errors are logged and handled gracefully)

    Examples:
        >>> # Load a CSV file
        >>> df = load_csv("data/raw/medmcqa.csv")
        >>> if df is not None:
        ...     print(f"Loaded {len(df)} rows")

        >>> # Load a TSV file
        >>> df = load_csv("data/raw/data.tsv", sep="\\t")

        >>> # Load with custom encoding
        >>> df = load_csv("data/raw/file.csv", encoding="latin-1")

        >>> # Load with additional pandas options
        >>> df = load_csv("data.csv", nrows=1000, usecols=["col1", "col2"])
    """
    file_path = Path(file_path)

    try:
        # Check if file exists
        if not file_path.exists():
            logger.error(f"File not found: {file_path}")
            return None

        # Auto-detect separator if not provided
        if sep is None:
            if file_path.suffix.lower() == ".tsv":
                sep = "\t"
            else:
                sep = ","

        # Load the CSV/TSV file
        logger.info(f"Loading file: {file_path}")
        df = pd.read_csv(file_path, encoding=encoding, sep=sep, **kwargs)

        logger.info(
            f"Successfully loaded {len(df)} rows and {len(df.columns)} columns from {file_path}"
        )
        return df

    except FileNotFoundError:
        logger.error(f"File not found: {file_path}")
        return None

    except UnicodeDecodeError as e:
        logger.error(
            f"Encoding error reading {file_path}: {e}. Try a different encoding (e.g., 'latin-1', 'iso-8859-1')"
        )
        return None

    except pd.errors.EmptyDataError:
        logger.error(f"Empty file: {file_path}")
        return None

    except pd.errors.ParserError as e:
        logger.error(f"Parser error reading {file_path}: {e}")
        return None

    except Exception as e:
        logger.error(f"Unexpected error loading {file_path}: {e}")
        return None


def load_json(
    file_path: Union[str, Path],
    encoding: str = "utf-8",
    as_dataframe: bool = True,
    json_lines: bool = False,
) -> Optional[Union[pd.DataFrame, Dict, List]]:
    """
    Load JSON file into pandas DataFrame or dict/list.

    Supports both single JSON object and JSON lines format.
    Handles malformed JSON gracefully.

    Args:
        file_path: Path to the JSON file
        encoding: File encoding (default: utf-8)
        as_dataframe: If True, return DataFrame; if False, return dict/list
        json_lines: If True, expect JSON lines format (one JSON per line)

    Returns:
        pandas DataFrame, dict, or list if successful, None if error occurs

    Raises:
        None (errors are logged and handled gracefully)

    Examples:
        >>> # Load JSON as DataFrame
        >>> df = load_json("data/processed/symptom_advice_pairs.json")
        >>> if df is not None:
        ...     print(df.head())

        >>> # Load JSON as dict/list
        >>> data = load_json("data/schemes.json", as_dataframe=False)
        >>> if data is not None:
        ...     print(data.keys())

        >>> # Load JSON lines format
        >>> df = load_json("data/raw/opus100_en_hi.json", json_lines=True)

        >>> # Load with custom encoding
        >>> data = load_json("data.json", encoding="latin-1", as_dataframe=False)
    """
    file_path = Path(file_path)

    try:
        # Check if file exists
        if not file_path.exists():
            logger.error(f"File not found: {file_path}")
            return None

        logger.info(f"Loading JSON file: {file_path}")

        # Load JSON lines format
        if json_lines:
            data = []
            with open(file_path, "r", encoding=encoding) as f:
                for line_num, line in enumerate(f, 1):
                    try:
                        data.append(json.loads(line.strip()))
                    except json.JSONDecodeError as e:
                        logger.warning(
                            f"Skipping malformed JSON on line {line_num}: {e}"
                        )
                        continue

            if not data:
                logger.error(f"No valid JSON objects found in {file_path}")
                return None

            if as_dataframe:
                df = pd.DataFrame(data)
                logger.info(
                    f"Successfully loaded {len(df)} rows from JSON lines: {file_path}"
                )
                return df
            else:
                logger.info(
                    f"Successfully loaded {len(data)} JSON objects from: {file_path}"
                )
                return data

        # Load regular JSON format
        else:
            with open(file_path, "r", encoding=encoding) as f:
                data = json.load(f)

            if as_dataframe:
                # Try to convert to DataFrame
                if isinstance(data, list):
                    df = pd.DataFrame(data)
                elif isinstance(data, dict):
                    # If dict has list values, try to create DataFrame
                    try:
                        df = pd.DataFrame(data)
                    except ValueError:
                        # If dict structure doesn't convert, try to normalize
                        df = pd.json_normalize(data)
                else:
                    logger.error(
                        f"Cannot convert JSON to DataFrame. Type: {type(data)}"
                    )
                    return None

                logger.info(
                    f"Successfully loaded {len(df)} rows from JSON: {file_path}"
                )
                return df
            else:
                logger.info(f"Successfully loaded JSON from: {file_path}")
                return data

    except FileNotFoundError:
        logger.error(f"File not found: {file_path}")
        return None

    except UnicodeDecodeError as e:
        logger.error(
            f"Encoding error reading {file_path}: {e}. Try a different encoding."
        )
        return None

    except json.JSONDecodeError as e:
        logger.error(f"Malformed JSON in {file_path}: {e}")
        return None

    except ValueError as e:
        logger.error(f"Value error processing {file_path}: {e}")
        return None

    except Exception as e:
        logger.error(f"Unexpected error loading {file_path}: {e}")
        return None


if __name__ == "__main__":
    # Example usage
    print("=== Data Loader Examples ===\n")

    # Example 1: Load CSV
    print("1. Loading CSV file...")
    df = load_csv("data/raw/medmcqa.csv")
    if df is not None:
        print(f"   Loaded {len(df)} rows, {len(df.columns)} columns")
        print(f"   Columns: {list(df.columns)[:5]}\n")

    # Example 2: Load JSON as DataFrame
    print("2. Loading JSON as DataFrame...")
    df = load_json("data/processed/symptom_advice_pairs.json")
    if df is not None:
        print(f"   Loaded {len(df)} rows")
        print(f"   Columns: {list(df.columns)}\n")

    # Example 3: Load JSON as dict
    print("3. Loading JSON as dict...")
    data = load_json("data/schemes.json", as_dataframe=False)
    if data is not None:
        print(f"   Loaded JSON with keys: {list(data.keys())}\n")

    # Example 4: Handle non-existent file
    print("4. Handling non-existent file...")
    df = load_csv("nonexistent.csv")
    print(f"   Result: {df}\n")
