from pathlib import Path
from typing import Optional, Tuple

import pytest

from picture_tools.picture_tools import (
    generate_new_file_name,
    get_exif_creation_date,
    reformat_signal_filename,
    reformat_whatsapp_filename,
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


@pytest.fixture
def whatsapp_filename_inputs() -> Tuple[str, str]:
    whatsapp_filename = "IMG-20260308-WA0065.jpg"
    expected_reformatted_filename = "20260308_000000.jpg"

    return whatsapp_filename, expected_reformatted_filename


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


def test_reformat_signal_filename_extra_suffix():
    """Check that Signal filenames with an extra dash-separated numeric suffix are reformatted."""
    assert reformat_signal_filename("signal-2026-05-24-21-17-49-732-6.jpg") == "20260524_211749.jpg"


def test_reformat_signal_filename_invalid():
    """Check that invalid Signal filenames return None instead of raising."""
    invalid_filenames = [
        "signal-2026-05-24.jpg",
        "signal-2026-05-24-21-17.jpg",
        "not-a-signal-file.jpg",
    ]

    for filename in invalid_filenames:
        assert reformat_signal_filename(filename) is None


def test_reformat_whatsapp_filename(whatsapp_filename_inputs: Tuple[str, str]):
    """Check that WhatsApp filenames are correctly reformatted."""

    whatsapp_filename, expected_reformatted_filename = whatsapp_filename_inputs

    assert expected_reformatted_filename == reformat_whatsapp_filename(whatsapp_filename)


def test_reformat_whatsapp_filename_different_extensions():
    """Check that WhatsApp filenames with different extensions are handled correctly."""
    test_cases = [
        ("IMG-20260308-WA0065.png", "20260308_000000.png"),
        ("IMG-20251225-WA1234.jpeg", "20251225_000000.jpeg"),
        ("IMG-20240101-WA999999.mp4", "20240101_000000.mp4"),
    ]

    for input_filename, expected_output in test_cases:
        assert reformat_whatsapp_filename(input_filename) == expected_output


def test_reformat_whatsapp_filename_invalid():
    """Check that invalid WhatsApp filenames return None."""
    invalid_filenames = [
        "IMG-20260308.jpg",  # Missing WA part
        "IMG-WA0065.jpg",     # Missing date
        "WA0065.jpg",         # Missing IMG- prefix
        "IMG-20260308-WA.jpg", # Missing number after WA
        "not-a-whatsapp-file.jpg",
    ]

    for filename in invalid_filenames:
        assert reformat_whatsapp_filename(filename) is None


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


def test_get_exif_creation_date_corrupt_exif(tmp_path: Path) -> None:
    """Check that a file with a corrupt EXIF/TIFF header returns None instead of raising."""
    import struct

    # JPEG SOI + APP1 segment with an invalid TIFF byte order (0xCCB6 instead of 'II'/'MM')
    tiff_header = b"\xcc\xb6" + b"\x00\x2a" + b"\x00\x00\x00\x08" + b"\x00" * 20
    app1_payload = b"Exif\x00\x00" + tiff_header
    segment = b"\xff\xe1" + struct.pack(">H", len(app1_payload) + 2) + app1_payload
    corrupt_file = tmp_path / "corrupt.jpg"
    corrupt_file.write_bytes(b"\xff\xd8" + segment + b"\xff\xd9")

    result: Optional[str] = get_exif_creation_date(corrupt_file)

    assert result is None, "Got string when corrupt EXIF should yield None"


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


def test_rename_files_exif_whatsapp_filename(tmp_path: Path) -> None:
    """Check that WhatsApp filenames are correctly reformatted and copied."""
    source_folder = Path("tests")
    target_folder = tmp_path

    # Create a test WhatsApp filename in the source folder
    whatsapp_filename = "IMG-20260308-WA0065.jpg"
    (source_folder / whatsapp_filename).touch()

    rename_files_exif(source_folder, target_folder, False)

    assert (target_folder / "20260308_000000.jpg").exists()


def test_rename_files_exif_whatsapp_filename_keep_orig(tmp_path: Path) -> None:
    """Check that WhatsApp filenames are correctly reformatted with keep_orig_name=True."""
    source_folder = Path("tests")
    target_folder = tmp_path

    # Create a test WhatsApp filename in the source folder
    whatsapp_filename = "IMG-20260308-WA0065.jpg"
    (source_folder / whatsapp_filename).touch()

    rename_files_exif(source_folder, target_folder, True)

    # With keep_orig_name=True, the original filename should be appended
    assert (target_folder / "20260308_000000_IMG-20260308-WA0065.jpg").exists()
