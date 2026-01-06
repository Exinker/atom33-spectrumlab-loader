import numpy as np

from spectrumlab.types import Array


def hex2int(values: list[bytes], dtype: int | bool = int) -> Array[int]:
    return np.array(list(map(lambda x: int.from_bytes(x, byteorder='little'), values)), dtype=dtype)
