import nidaqmx as _ni
import numpy as _np


def play_and_rec(
    out_sig: _np.ndarray,
    fs: float,
    device_str: str = "Dev1",
    ai_ch_str: list = ["ai0", "ai1"],  # ai0とai1をデフォルトチャンネルとして設定
    ao_ch_str: str = "ao0",
):
    # 複数のAIチャンネルを結合した文字列を作成
    ai_str = [f"{device_str}/{ch}" for ch in ai_ch_str]
    ao_str = f"{device_str}/{ao_ch_str}"

    n_samples = len(out_sig)
    duration = n_samples / fs

    with _ni.Task() as read_task, _ni.Task() as write_task:
        # 複数のAIチャンネルを追加
        for channel in ai_str:
            read_task.ai_channels.add_ai_voltage_chan(channel)

        read_task.timing.cfg_samp_clk_timing(fs, samps_per_chan=round(fs * duration))

        # AOチャンネルの作成
        write_task.ao_channels.add_ao_voltage_chan(ao_str)
        write_task.timing.cfg_samp_clk_timing(
            fs, source="OnboardClock", samps_per_chan=n_samples
        )

        # トリガーの設定
        write_task.triggers.start_trigger.cfg_dig_edge_start_trig(
            read_task.triggers.start_trigger.term
        )

        write_task.write(out_sig, auto_start=True)

        # 複数チャンネルからのデータを読み取り
        data = read_task.read(number_of_samples_per_channel=round(fs * duration), timeout=duration+1)

    # データ形状の変換
    # データは[チャンネル数, サンプル数]の形式で返される
    data = _np.array(data)

    return data
