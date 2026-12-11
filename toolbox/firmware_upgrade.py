import logging
from tqdm import tqdm
import math
from toolbox.tmtc.firmware_upgrade import TmtcFirmwareUpgrade

SECTOR_SIZE = 0x000_1000
MAX_RETRIES = 3
MAX_ERASE_RETRIES = 5
UPLOAD_SIZE = 128

#["layer_id", "offset", "size"]
firmware_layout = [0x00, 0x0000_0000, 0x0400_0000]

logger = logging.getLogger(__name__)

def compute_fletcher_16(data: bytes) -> int:
    """Compute the 16-bit Fletcher checksum of a bytestring.

    Args:
        data (bytes): Data to compute the checksum on.

    Returns:
        int: The 16-bit Fletcher checksum.
    """
    sum1 = sum2 = 0xFF
    for byte in data:
        sum1 = (sum1 + byte) % 255
        sum2 = (sum2 + sum1) % 255
    return (sum2 << 8) | sum1

def _process_sector(
    tc_firmware: TmtcFirmwareUpgrade,
    sector_index,
    layer_offset,
    file_partial_content,
    progress_bar : tqdm,
):
    """
    Process a 4k sector: erase, upload, and validate.

    Args:
        tc_firmware: The firmware object.
        sector_index: The index of the block to process.
        layer_offset: The offset within the layer.
        file_partial_content: The content of the file to upload.
        progress_bar: The progress bar object.
    Raises:
        ValueError: If the validation fails.
    """

    # Upload the 4k BLOCK as 128 bytes chunks
    _upload_4k_block(layer_offset, file_partial_content, tc_firmware)

    # Compute checksum
    checksum = compute_fletcher_16(file_partial_content)

    # Validate the 64k block
    tc_firmware.validate(layer_offset,
                         len(file_partial_content), checksum)

    _progress_bar_update_color(progress_bar, "green")
    progress_bar.update(SECTOR_SIZE)


def _progress_bar_update_color(progress_bar: tqdm, color: str):
    progress_bar.colour = color
    progress_bar.refresh()


def firmware_upgrade(
    firmware_content: bytes, tc_firmware: TmtcFirmwareUpgrade
) -> None:
    """
    Upload a firmware to the target.

    Unlock firmware mode, upload the firmware content, and validate the firmware and lock firmware mode.
    
    Args:
        firmware_content: The firmware content to upload in bytes.
        tc_firmware: Telecomand for firmware upgrade.
    Raises:
        Exception: If an error occurs
    """
    nb_retry = 0

    file_size = len(firmware_content)
    #Unlock firmware mode
    tc_firmware.unlock()

    #Erase firmware before writing new one
    tc_firmware.erase()

    progress_bar = tqdm(
        total=len(firmware_content),
        position=0,
        leave=True,
        unit="B",
        unit_scale=True,
        bar_format="{l_bar}{bar}| {n_fmt}/{total_fmt} {elapsed} - {rate_fmt}{postfix}",
    )

    progress_bar.colour = "green"

    for sector_index in range(0, math.ceil(file_size / SECTOR_SIZE)):
        progress_bar.set_description(
            f"Writing firmware ")
        file_offset = sector_index * SECTOR_SIZE
        layer_id = firmware_layout[0]
        layer_offset = firmware_layout[1] + file_offset
        file_partial_content = firmware_content[
            file_offset: min(file_offset + SECTOR_SIZE, file_size)
        ]
        for _ in range(MAX_RETRIES):
            try:
                _process_sector(
                    tc_firmware,
                    sector_index,
                    layer_offset,
                    file_partial_content,
                    progress_bar,
                )
                break
            except Exception as e:
                nb_retry += 1
                if nb_retry >= MAX_RETRIES:
                    _progress_bar_update_color(progress_bar, "red")
                    logger.error(
                        f"\nError while uploading sector {sector_index} after {MAX_RETRIES} retries: {e}"
                    )
                    progress_bar.close()
                    tc_firmware.lock()
                    raise e
                else:
                    _progress_bar_update_color(progress_bar, "yellow")
                    logger.warning(
                        f"\nError while uploading sector {sector_index}. Retrying ... ({nb_retry}): {e}"
                    )
    tc_firmware.lock()
    progress_bar.close()


def _upload_4k_block(
    offset: int, block: bytes, tc_firmware: TmtcFirmwareUpgrade
) -> None:
    for i in range(0, len(block), UPLOAD_SIZE):
        tc_firmware.write(offset + i,
                          block[i: i + UPLOAD_SIZE])
