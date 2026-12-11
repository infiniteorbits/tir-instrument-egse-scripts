import logging
from pathlib import Path
import subprocess

logger = logging.getLogger(__name__)

def check_offset_mult_4(offset: int) -> int:
    if offset % 4 !=0:
        raise ValueError("start byte address must be a multiple of 4")
    return offset

def run_command(command: list[str], cwd: Path | None = None) -> tuple[str, str]:
    """
    Run a command in the shell and log the output.

    Args:
        command (list[str]): The command to run.
        cwd (Path, optional): The working directory to run the command in. Defaults to None.
    """
    
    result = subprocess.run(
        command, capture_output=True, text=True, cwd=cwd, shell=True
    )
    
    if result.stdout:
        logger.debug(result.stdout)
    if result.stderr:
        logger.error(result.stderr)
    result.check_returncode()
    
    return result.stdout, result.stderr