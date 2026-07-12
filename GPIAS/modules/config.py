import os as _os

# from typing import Literal as _Literal
# from typing import Union as _Union
from pydantic import BaseModel as _BaseModel


class NbnConfig(_BaseModel):
    # type: _Literal["nbn"]
    nbn_duration: int
    nbn_pre_duration: float
    taper: float
    pre_taper: float
    band_width: float
    freqs: list[int]

    volts: list[float]


class BbnConfig(_BaseModel):
    # type: _Literal["bbn"]
    duration: float
    volt: float


# SoundConfig = _Union[NbnConfig, Bbnconfig]


class SaveConfig(_BaseModel):
    dirs: list[str]
    prefix: str
    suffix: str

    def make_save_dir(self):
        _os.makedirs(_os.path.join(*self.dirs), exist_ok=True)

    def get_save_path(self, file_name: str):
        # 新しいファイル名を作成
        fname, ext = _os.path.splitext(file_name)
        new_file_name = self.prefix + fname + self.suffix + ext
        # 保存先のパスを返す
        return _os.path.join(*self.dirs, new_file_name)


class GpiasConfig(_BaseModel):
    # sounds: list[SoundConfig]
    save: SaveConfig
    fs: int
