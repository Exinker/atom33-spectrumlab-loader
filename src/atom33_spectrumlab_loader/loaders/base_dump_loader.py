"""
Loading and parsing data from Atom Binary Stream (`*.abs` formats).

Author: Vaschenko Pavel
 Email: vaschenko@vmk.ru
  Date: 2024.01.24
"""

import pickle
from abc import ABC
from collections.abc import Mapping
from typing import Any, ClassVar, Self

from spectrumlab.types import Frame, Series


class DumpLoaderABC(ABC):

    version: ClassVar[str]

    @classmethod
    def create(cls, dump: Mapping[str, Any]) -> Self:
        assert dump['FormatVersion'] == cls.version

        filepath = dump['Filename']
        lines = cls._parse_lines(dump)
        spectra = cls._parse_spectra(dump)

        return cls(
            filepath=filepath,
            lines=lines,
            spectra=spectra,
        )

    def __init__(
        self,
        filepath: str,
        lines: Frame,
        spectra: Series,
    ) -> None:

        self._filepath = filepath
        self._lines = lines
        self._spectra = spectra

    @property
    def filepath(self) -> str:
        return self._filepath

    @property
    def lines(self) -> Frame:
        return self._lines

    @property
    def spectra(self) -> Series:
        return self._spectra

    @classmethod
    def from_file(cls, filepath: str) -> Self:

        if filepath.endswith('.pkl'):
            with open(filepath, 'rb') as file:
                dump = pickle.load(file)
            return cls.create(
                dump=dump,
            )

        raise ValueError(f'File type {filepath} is not valid!')
