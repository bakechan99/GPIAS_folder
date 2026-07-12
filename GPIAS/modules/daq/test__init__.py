# import nidaqmx as _ni
# import numpy as _np


# def play_and_rec(
#     out_sig: _np.ndarray,
#     fs: float,
#     device_str: str = "Dev1",
#     ai_ch_str1: str = "ai0",
#     ai_ch_str2: str = "ai1",
#     ao_ch_str: str = "ao0",
# ):
#     _out_sig = out_sig.copy()
#     _out_sig[-1] = 0  # TODO一次元配列の場合のみを想定
#     ai_str1 = f"{device_str}/{ai_ch_str1}"
#     ai_str2 = f"{device_str}/{ai_ch_str2}"
#     ao_str = f"{device_str}/{ao_ch_str}"

#     n_samples = len(_out_sig)
#     duration = n_samples / fs
#     record_duration = 1.0  # 1秒間の記録
#     record_samples = round(fs * record_duration)
#     delay_samples = n_samples - record_samples
#     try:
#         with _ni.Task() as read_task, _ni.Task() as write_task:
#             # AIチャンネルの作成
#             read_task.ai_channels.add_ai_voltage_chan(ai_str1, ai_str2)
#             read_task.timing.cfg_samp_clk_timing(fs, samps_per_chan=n_samples)

#             # AOチャンネルの作成
#             write_task.ao_channels.add_ao_voltage_chan(ao_str)
#             write_task.timing.cfg_samp_clk_timing(
#                 fs, source="OnboardClock", samps_per_chan=n_samples
#             )

#             # 音を出力すると同時に計測を開始する「トリガー」の設定
#             write_task.triggers.start_trigger.cfg_dig_edge_start_trig(
#                 read_task.triggers.start_trigger.term
#             )

#             # 遅延時間の設定
#             # read_task.triggers.start_trigger.delay = delay_samples / fs

#             write_task.write(_out_sig, auto_start=True)

#             # 振動データの読み取り
#             data = read_task.read(
#                 number_of_samples_per_channel=n_samples, timeout=duration + 1
#             )
#     except Exception as e:
#         print("エラーが起きました", e)

#         with _ni.Task() as write_task:
#             # AOチャンネルの作成
#             write_task.ao_channels.add_ao_voltage_chan(ao_str)
#             # write_task.timing.cfg_samp_clk_timing(
#             #     fs, source="OnboardClock", samps_per_chan=1
#             # )

#             write_task.write(0, auto_start=True)

#     data = _np.array(data).T

#     return data
