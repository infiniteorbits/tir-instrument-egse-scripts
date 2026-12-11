import logging
from tqdm import tqdm
import math
from toolbox.tmtc.user_nv_mem import TmtcUserNvMem


MAX_RETRIES = 3
MAX_ERASE_RETRIES = 5
UPLOAD_SIZE = 128

                                        

logger = logging.getLogger(__name__)

def _progress_bar_update_color(progress_bar: tqdm, color: str):
    progress_bar.colour = color
    progress_bar.refresh()


def generate_counter_byte_array(seed: int, number_of_bytes: int) -> bytes:
    counter = seed
    byte_array = bytearray()
    while len(byte_array) < number_of_bytes:
        # Convert the 32-bit counter to bytes (big-endian)
        byte_array.extend(counter.to_bytes(4, byteorder='big'))
        counter += 1
    # Trim the byte array to the requested size
    return byte_array


def program_mram(tc_mram: TmtcUserNvMem, offset: int, total_size: int, pattern_counter: int):
    #Unlock user memory mode
    tc_mram.unlock()

    progress_bar = tqdm(
        total=total_size,
        position=0,
        leave=True,
        unit="B",
        unit_scale=True,
        bar_format="{l_bar}{bar}| {n_fmt}/{total_fmt} {elapsed} - {rate_fmt}{postfix}",
    )
    
    progress_bar.colour = "green"
    progress_bar.set_description(f"Writing data ")
    
    while offset < total_size:
                    
        content = generate_counter_byte_array(pattern_counter, UPLOAD_SIZE)
        
        nb_retry = 0
        for _ in range(MAX_RETRIES):
            try:
                tc_mram.write(offset, content)
                if offset % (16 * UPLOAD_SIZE) == 0:
                    _progress_bar_update_color(progress_bar, "green")
                    progress_bar.update(UPLOAD_SIZE * 16)
                break
            except Exception as e:
                nb_retry += 1
                if nb_retry >= MAX_RETRIES:
                    _progress_bar_update_color(progress_bar, "red")
                    logger.error(
                        f"\nError while uploading offset {offset} after {MAX_RETRIES} retries: {e}"
                    )
                    progress_bar.close()
                    tc_mram.lock()
                    raise e
                else:
                    logger.warning(
                        f"\nError while uploading offset {offset}. Retrying ... ({nb_retry}): {e}"
                    )

        pattern_counter += (UPLOAD_SIZE >> 2)
        offset += UPLOAD_SIZE

    tc_mram.lock()
    progress_bar.reset()
    progress_bar.close()
    logger.info(
        f"Write done"
    )


def read_check_mram(tc_mram: TmtcUserNvMem, offset: int, total_size: int, pattern_counter: int) -> bool:
    validation_status = True

    #Unlock user memory mode
    tc_mram.unlock()

    progress_bar = tqdm(
        total=total_size,
        position=0,
        leave=True,
        unit="B",
        unit_scale=True,
        bar_format="{l_bar}{bar}| {n_fmt}/{total_fmt} {elapsed} - {rate_fmt}{postfix}",
    )
    
    progress_bar.colour = "green"
    progress_bar.set_description(f"Verifying data ")

    while offset < total_size:
                    
        reference_content = generate_counter_byte_array(pattern_counter, UPLOAD_SIZE)
        
        nb_retry = 0
        for _ in range(MAX_RETRIES):
            try:
                [status, content] = tc_mram.read(offset, UPLOAD_SIZE)
                if offset % (16 * UPLOAD_SIZE) == 0:
                    _progress_bar_update_color(progress_bar, "green")
                    progress_bar.update(UPLOAD_SIZE * 16)
                break
            except Exception as e:
                nb_retry += 1
                if nb_retry >= MAX_RETRIES:
                    _progress_bar_update_color(progress_bar, "red")
                    logger.error(
                        f"\nError while uploading offset {offset} after {MAX_RETRIES} retries: {e}"
                    )
                    progress_bar.close()
                    tc_mram.lock()
                    raise e
                else:
                    logger.warning(
                        f"\nError while uploading offset {offset}. Retrying ... ({nb_retry}): {e}"
                    )
        
        if reference_content != content:
              logger.error(f"Data mismatch at offset {offset}: expected {reference_content}, got {content}")
              validation_status = False
              break
            
        pattern_counter += (UPLOAD_SIZE >> 2)
        offset += UPLOAD_SIZE

    tc_mram.lock()
    progress_bar.close()
    return validation_status


def user_nv_memory_validate(
    tc_mram: TmtcUserNvMem,
    offset: int,
    total_size: int,
    initial_pattern: int = 0,
    ) -> bool:
    """
    Write a pattern in the complete User NV memory and read it back for checking.

    Unlock User NV Memory, upload the pattern, read back and validate the pattern and lock back User NV Memory.
    
    Raises:
        Exception: If an error occurs
    """

    assert total_size <= 0x0080_0000
    assert offset + total_size <= 0x0080_0000

    # progress_bar = tqdm(
    #     total=total_size,
    #     position=0,
    #     leave=True,
    #     unit="B",
    #     unit_scale=True,
    #     bar_format="{l_bar}{bar}| {n_fmt}/{total_fmt} {elapsed} - {rate_fmt}{postfix}",
    # )
    
    program_mram(tc_mram, offset, total_size, initial_pattern)
    return read_check_mram(tc_mram, offset, total_size, initial_pattern)
    
    

