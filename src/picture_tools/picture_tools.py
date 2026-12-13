import datetime
import re
import shutil
from pathlib import Path
from typing import Optional

import exif

# from PIL import Image, ExifTags


def generate_new_file_name(exif_datetime: str, file_name: str, keep_orig_name: bool, time_difference: int) -> str:
    """Generate new file name using EXIF date-time information.

    Parameters
    ----------
    exif_datetime
        Date-time string in format 'YYYY:MM:DD HH:MM:SS'
    file_name
        Input file name including extension
    keep_orig_name
        Flag whether the original file name should be included in the new name
    time_difference
        Time difference in hours to adjust the timestamp
    Returns
    -------
    New file name with adjusted timestamp and original name if requested

    Notes
    -----
    The new file name will be in format 'YYYYMMDD_HHMMSS' followed by either:
    - The original file name (if keep_orig_name is True)
    - Just the file extension (if keep_orig_name is False)
    """
    date_time_obj = datetime.datetime.strptime(exif_datetime, "%Y:%m:%d %H:%M:%S")
    date_time_obj += datetime.timedelta(hours=time_difference)

    img_datetime = date_time_obj.strftime("%Y%m%d_%H%M%S")

    if keep_orig_name:
        file_name = img_datetime + "_" + file_name
    else:
        file_ending = file_name.split(".")[-1]
        file_name = img_datetime + "." + file_ending

    return file_name


def get_exif_creation_date(img_path: Path) -> Optional[str]:
    """Get exif creation date from file.

    Args:
        img_path: Path to file

    Returns:
        Exif creation date-time as string, None if no exif information is available
    """
    with open(img_path, "rb") as file:
        try:
            image = exif.Image(file)

            if image.has_exif:
                # Try different possible date tags in order of preference
                for tag in ['datetime_original', 'datetime', 'datetime_digitized']:
                    try:
                        return getattr(image, tag)
                    except AttributeError:
                        continue

                # If we get here, EXIF exists but no date tags were found
                print(f"INFO: File {img_path} has EXIF data but no date information. It will be copied.")
                return None

            else:
                print(f"INFO: File {img_path} does not seem to contain Exif information. It will be copied.")
                return None

        except Exception:
            # The exif library raises various exceptions (e.g. plum.exceptions.UnpackError,
            # ValueError) on files with corrupt or truncated EXIF data. Treat all of them
            # as "no usable EXIF information" so the file is copied with its original name.
            print(f"INFO: File {img_path} could not be parsed for Exif information. It will be copied.")
            return None


def reformat_signal_filename(filename: str) -> Optional[str]:
    """
    Reformat a Signal filename into a standardized format.

    Parameters
    ----------
    filename
        The original filename, e.g., 'signal-2025-12-29-08-25-44-724.jpg'.

    Returns
    -------
    The reformatted filename, e.g., '20251229_082544.jpg',
    or None if the filename doesn't match the expected pattern.

    Examples
    --------
    >>> filename = "signal-2025-12-29-08-25-44-724.jpg"
    >>> reformat_signal_filename(filename)
    '20251229_082544.jpg'
    """
    # Regular expression to match the Signal filename pattern.
    # The trailing part after the seconds may contain one or more dash-separated
    # numeric segments, e.g. '-724' or '-732-6'.
    pattern = r"^signal-(\d{4})-(\d{2})-(\d{2})-(\d{2})-(\d{2})-(\d{2})(?:-\d+)+\.(.+)$"

    # Search for the pattern in the filename
    match = re.search(pattern, filename)
    if not match:
        return None

    # Extract the date and time components
    year, month, day, hour, minute, second, suffix = match.groups()

    # Reformat the date and time into the desired format
    reformatted_filename = f"{year}{month}{day}_{hour}{minute}{second}.{suffix}"

    return reformatted_filename

def reformat_whatsapp_filename(filename: str) -> Optional[str]:
    """
    Reformat a WhatsApp filename into a standardized format by extracting the date.

    Parameters
    ----------
    filename
        The original filename, e.g., 'IMG-20260308-WA0065.jpg'.

    Returns
    -------
    The reformatted filename with extracted date, e.g., '20260308_000000.jpg',
    or None if the filename doesn't match the expected pattern.

    Examples
    --------
    >>> filename = "IMG-20260308-WA0065.jpg"
    >>> reformat_whatsapp_filename(filename)
    '20260308_000000.jpg'
    """
    # Regular expression to match WhatsApp filename patterns
    # Common patterns: IMG-YYYYMMDD-WAXXXX[.jpg|.png|...]
    pattern = r"IMG-(\d{8})-WA\d+\.(.+)"

    match = re.search(pattern, filename)
    if not match:
        return None

    date_str, suffix = match.groups()
    year = date_str[:4]
    month = date_str[4:6]
    day = date_str[6:8]

    # WhatsApp images typically don't have time in filename, so use 000000
    reformatted_filename = f"{year}{month}{day}_000000.{suffix}"
    return reformatted_filename


def rename_files_exif(
    source_folder: Path,
    target_folder: Path,
    keep_orig_name: bool,
    time_difference: int = 0,
) -> None:
    """Rename files using exif date-time information.

    Args:
        source_folder: Folder to read files from
        target_folder: Folder for renamed files
        keep_orig_name: Flag whether original file name should be part of the new file name
        time_difference: Time difference that should be used to correct the time stamps in hours
    """
    assert source_folder != target_folder, "Program needs to be run with different source and target folders"

    for path in source_folder.rglob("*"):
        if path.is_dir():
            continue

        exif_creation_date: Optional[str] = get_exif_creation_date(path)

        if exif_creation_date is not None:
            new_file_name = generate_new_file_name(exif_creation_date, path.name, keep_orig_name, time_difference)
        elif path.name.startswith("signal"):
            signal_name = reformat_signal_filename(path.name)
            new_file_name = signal_name if signal_name is not None else path.name
        elif path.name.startswith("IMG-") and "WA" in path.name:
            whatsapp_name = reformat_whatsapp_filename(path.name)
            if whatsapp_name is not None:
                # For WhatsApp files, we need to handle keep_orig_name similar to EXIF files
                if keep_orig_name:
                    # Extract the timestamp part (first 15 chars: YYYYMMDD_HHMMSS) and append original name
                    timestamp_part = whatsapp_name[:15]
                    new_file_name = f"{timestamp_part}_{path.name}"
                else:
                    new_file_name = whatsapp_name
            else:
                new_file_name = path.name
        else:
            new_file_name = path.name

        new_path: Path = Path(str(path).replace(str(source_folder), str(target_folder)))
        new_path = new_path.parent / new_file_name

        if not new_path.parent.exists():
            new_path.parent.mkdir(exist_ok=True)

        if not new_path.exists():
            pass
        else:
            # Most likely this covers the case where files have the same timestamp up to the level of seconds
            for counter in range(1, 20):
                new_path_candidate = new_path.parent / (new_path.stem + "." + str(counter) + new_path.suffix)
                if new_path_candidate.exists():
                    print(f"File with path {new_path_candidate} already exists.")
                else:
                    new_path = new_path_candidate
                    break

        shutil.copy2(path, new_path)
