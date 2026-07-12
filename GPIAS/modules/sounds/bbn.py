from . import _soundbase


def generate_whitenoise(amplitude: float, duration: float, fs: float):
    # ホワイトノイズを生成
    noise = _soundbase.generate_whitenoise_base(duration, fs)

    # 振幅を適用
    noise *= amplitude

    return noise
