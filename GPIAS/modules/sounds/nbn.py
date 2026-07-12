import numpy as _np
import scipy.signal as signal

from . import _soundbase, _taper


def generate_nbn(
    freq: int,
    band_width: int,
    volt: float,
    duration: float,
    taper_dur: float,
    fs: float,
):
    # ホワイトノイズを生成
    noise = _soundbase.generate_whitenoise_base(duration, fs)

    # バンドパスフィルタ
    nyquist = fs / 2
    low = (freq - band_width / 2) / nyquist
    high = (freq + band_width / 2) / nyquist
    b, a = signal.butter(4, [low, high], "band")

    # ノイズにフィルタをかける
    filtered_noise = signal.lfilter(b, a, noise)

    # 出力音の最大値を1に正規
    filtered_abs = _np.abs(filtered_noise)
    # filtered_max = no_nan.max()
    filtered_max = _np.max(filtered_abs)
    out_sound = filtered_noise / filtered_max

    # 振幅を適用
    out_sound *= volt

    # テーパーを適用
    out_sound = _taper.apply_taper(out_sound, taper_dur, fs)

    return out_sound
