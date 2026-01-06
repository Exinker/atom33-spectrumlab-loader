"""
Loading and parsing data from Atom Binary Stream (`*.abs` formats).

Author: Vaschenko Pavel
 Email: vaschenko@vmk.ru
  Date: 2024.01.24
"""

from collections.abc import Mapping
from typing import Any

import numpy as np
import pandas as pd

from spectrumlab.spectra import EmittedSpectrum
from spectrumlab.types import Frame, Series

from atom33_spectrumlab_loader.loaders.base_dump_loader import DumpLoaderABC
from atom33_spectrumlab_loader.utils import hex2int


class DumpLoader20230131(DumpLoaderABC):

    version = '20230131'  # format version of dump file (not ABS format version!)

    def __init__(
        self,
        filepath: str,
        lines: Frame,
        spectra: Series,
    ) -> None:

        self._filepath = filepath
        self._lines = lines
        self._spectra = spectra

    @staticmethod
    def _parse_lines(dump: Mapping[str, Any]) -> Frame | None:
        '''Returns Frame with lines (or column's names in an analysis table) from parsed dump.

        Frame with lines properties. Frame columns are as follows:
            ==========================  ===================================================
            id                          id in Atom's table (as 'int')
            symbol                      chemical symbol (as 'str')
            wavelength                  wavelength (as 'float')
            nickname                    nickname: symbol + wavelength (as 'str')
            database_intensity          database_intensity (as 'float')
            database_ionization_degree  database_ionization_degree (as 'int')
            is_active                   usage line in calculations (as 'bool')
            ==========================  ===================================================

        '''

        if 'Columns' not in dump.keys():
            return None

        lines = pd.DataFrame(
            columns=['id', 'symbol', 'wavelength', 'nickname', 'database_intensity', 'database_ionization_degree', 'is_active'],
        )
        for column in dump['Columns'][0]['Column']:
            lines.loc[column['ColumnID']] = [
                column['ColumnID'],
                column['ElementShortName'],
                column['Wavelength'],
                f"{column['ElementShortName']} {column['Wavelength']}",
                column['DatabaseIntensity'],
                column['DatabaseIonizationDegree'],
                False,
            ]

        lines.loc[lines['database_intensity'] == -1, 'database_intensity'] = np.nan
        lines.loc[lines['database_ionization_degree'] == 0, 'database_ionization_degree'] = np.nan

        return lines

    @staticmethod
    def _parse_spectra(dump: Mapping[str, Any]) -> EmittedSpectrum:
        '''Returns Series with spectra from parsed dump.'''

        probe_names = []
        for i in range(len(dump['ParallelData'])):
            name = dump['ParallelData'][i]['Probe'][0]['Name']
            if name not in probe_names:
                probe_names.append(name)

        spectra = {}
        for probe_name in probe_names:

            intensity = []
            clipped = []
            for i, datum in enumerate(dump['ParallelData']):
                if probe_name == datum['Probe'][0]['Name']:
                    intensity.append(np.array(datum['Spectrum'][0]['Data'][0]['Intensities'], dtype=float))
                    clipped.append(hex2int(datum['Spectrum'][0]['Data'][0]['Flags'], dtype=bool))

                    wavelength = np.array(datum['Spectrum'][0]['Data'][0]['Wavelengths'], dtype=float)
                    crystal = hex2int(datum['Spectrum'][0]['Data'][0]['Crystals'])

            spectra[probe_name] = EmittedSpectrum(
                intensity=np.array(intensity),
                wavelength=wavelength,
                clipped=np.array(clipped),
            )

        return spectra
