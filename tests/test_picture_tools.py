from pathlib import Path
from typing import Optional, Tuple

import pytest

from picture_tools.picture_tools import (
    generate_new_file_name,
    get_exif_creation_date,
    reformat_signal_filename,
    rename_files_exif,
)


@pytest.fixture
def filename_generation_inputs() -> Tuple[str, str]:
    datetime_example = "2019:12:29 21:44:22"
    file_name = "IMG_4600.JPG"

    return datetime_example, file_name


@pytest.fixture
def signal_filename_inputs() -> Tuple[str, str]:
    signal_filename = "signal-2025-12-29-08-25-44-724.jpg"
    expected_reformatted_filename = "20251229_082544.jpg"

    return signal_filename, expected_reformatted_filename


def test_generate_file_name_keep(filename_generation_inputs: Tuple[str, str]):
    """Check returned filename in case the old one should be kept."""

    datetime_example, filename_input = filename_generation_inputs
    new_file_name_keep = "20191229_214422_IMG_4600.JPG"

    assert new_file_name_keep == generate_new_file_name(datetime_example, filename_input, True, 0)


def test_generate_file_name_keep_not_correct_time(filename_generation_inputs: Tuple[str, str]):
    """Check returned filename in case the old one should be kept."""

    datetime_example, filename_input = filename_generation_inputs
    new_file_name_keep_not = "20191229_224422.JPG"

    assert new_file_name_keep_not == generate_new_file_name(datetime_example, filename_input, False, 1)


def test_generate_file_name_keep_not(filename_generation_inputs: Tuple[str, str]):
    """Check returned filename in case the old one should be kept."""

    datetime_example, filename_input = filename_generation_inputs
    new_file_name_keep_not = "20191229_214422.JPG"

    assert new_file_name_keep_not == generate_new_file_name(datetime_example, filename_input, False, 0)


def test_reformat_signal_filename(signal_filename_inputs: Tuple[str, str]):
    """Check that Signal filenames are correctly reformatted."""

    signal_filename, expected_reformatted_filename = signal_filename_inputs

    assert expected_reformatted_filename == reformat_signal_filename(signal_filename)


def test_get_exif_creation_date_success_simple() -> None:
    """Check that exif creation date is correct for file with exif information."""

    path: Path = Path("tests/subdir/IMG_4600.JPG")
    expected_exif_date: str = "2019:06:21 15:42:21"

    result: Optional[str] = get_exif_creation_date(path)
    assert result is not None, "Got None as result when Optional should have a value"

    assert result == expected_exif_date, f"Obtained wrong result {result}. Should be {expected_exif_date}"


def test_get_exif_creation_date_fail_simple() -> None:
    """Check that exif creation date is None for file without exif information."""

    path: Path = Path("tests/fileWithoutExif.txt")
    result: Optional[str] = get_exif_creation_date(path)

    assert result is None, "Got string when Optional should be None"


def test_rename_files_exif_keep_not(tmp_path: Path) -> None:
    """Check that correct folder structure is produced when original file names should not be kept."""
    source_folder = Path("tests")
    target_folder = tmp_path

    rename_files_exif(source_folder, target_folder, False)

    assert (target_folder / "fileWithoutExif.txt").exists()
    assert (target_folder / "subdir" / "20190621_154221.JPG").exists()


def test_rename_files_exif_keep(tmp_path: Path) -> None:
    """Check that correct folder structure is produced when original file names should be kept."""
    source_folder = Path("tests")
    target_folder = tmp_path

    rename_files_exif(source_folder, target_folder, True)

    assert (target_folder / "fileWithoutExif.txt").exists()
    assert (target_folder / "subdir" / "20190621_154221_IMG_4600.JPG").exists()


def test_rename_files_exif_signal_filename(tmp_path: Path) -> None:
    """Check that Signal filenames are correctly reformatted and copied."""
    source_folder = Path("tests")
    target_folder = tmp_path

    # Create a test Signal filename in the source folder
    signal_filename = "signal-2025-12-29-08-25-44-724.jpg"
    (source_folder / signal_filename).touch()

    rename_files_exif(source_folder, target_folder, False)

    assert (target_folder / "20251229_082544.jpg").exists()
