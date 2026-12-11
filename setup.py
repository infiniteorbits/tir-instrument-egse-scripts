#!/usr/bin/env python

from setuptools import setup, find_namespace_packages
import versioneer

import atexit
from pathlib import Path
with open("README.md") as f:
    LONG_DESCRIPTION = f.read()

PACKAGENAME = 'lx-scripts'
DESCRIPTION = 'Lambda-X scripts.'
AUTHOR = 'Jean-Christophe Lallemand'
AUTHOR_EMAIL = 'j.lallemand@deltatec.be'
LICENSE = 'Proprietary'
URL = 'https://www.deltatec.be/'

setup(
    name=PACKAGENAME,
    version=versioneer.get_version(),
    cmdclass=versioneer.get_cmdclass(),
    
    description=DESCRIPTION,
    install_requires=[
        'pyserial==3.5', 'pathlib==1.0.1', 'hexdump==3.3', 'simple-hexdump==0.0.1',
        'numpy==2.2.5', 'tqdm==4.67.1','matplotlib==3.10.1','pyvisa-py==0.8.0', 'opencv-python==4.11.0.86', 'requests==2.32.3', 'Flask==3.1.0',
        'pillow==11.2.1', 'olefile', 'tifffile==2025.6.1'
    ],
    
    author=AUTHOR,
    author_email=AUTHOR_EMAIL,
    license=LICENSE,
    url=URL,
    packages=find_namespace_packages(),
    long_description=LONG_DESCRIPTION,
    include_package_data=True,
)

