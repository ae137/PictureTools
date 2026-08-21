from pathlib import Path

import tyro

import picture_tools as pt


def main(
    source_folder: Path,
    target_folder: Path,
    keep_orig_name: bool = False,
    time_difference: int = 0,
):
    """Rename (and copy) images using exif information.

    Parameters
    ----------
    source_folder
        Source folder
    target_folder
        Target folder
    keep_orig_name
        Flag whether original file name should be contained in new name.
    time_difference
        Time difference to be added to exif timestamp in hours.
    """
    pt.rename_files_exif(
        source_folder,
        target_folder,
        keep_orig_name,
        time_difference,
    )


if __name__ == "__main__":
    tyro.cli(main)
