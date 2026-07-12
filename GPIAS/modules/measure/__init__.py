# 修正
import os as os
import random as rd

import numpy as np
import pandas as _pd

from .. import config as _config
from .. import daq as _daq
from .. import sounds as _sounds


def gpias(
    nbn_sound: _config.NbnConfig,
    bbn_sound: _config.BbnConfig,
    gpias_config: _config.GpiasConfig,
    save_dir: str,
):
    #サリチル酸投与実験
    # gpias_data_dir = os.path.join(save_dir, "GPIAS_data_20260604_6dur-sal-36")
    #生理食塩水のみ
    # gpias_data_dir = os.path.join(save_dir, "GPIAS_data_20260504_Control-8")
    #音響暴露
    gpias_data_dir = os.path.join(save_dir, "GPIAS_data_20260709_acoustic-6")


    os.makedirs(gpias_data_dir, exist_ok=True)

    # 2チャンネル分のサマリーデータを作成
    summary_data_ch1 = {
        "freq": [],
        "gap": [],
        "vib": [],
    }

    summary_data_ch2 = {
        "freq": [],
        "gap": [],
        "vib": [],
    }

    # 音のリストを作る
    all_sound = []
    sound_info = []

    for freq, nbn_volt in zip(nbn_sound.freqs, nbn_sound.volts):
        freq_dir = os.path.join(gpias_data_dir, f"{freq}Hz")
        os.makedirs(freq_dir, exist_ok=True)

        # gapのランダム生成
        gap_flags = [1] * 24 + [0] * 24

        # bbn作成
        bbn_sound_arr = _sounds.generate_whitenoise(
            bbn_sound.volt,
            bbn_sound.duration,
            gpias_config.fs,
        )

        for gap_flag in gap_flags:
            # nbn作成
            nbn_sound_arr = _sounds.generate_nbn(
                freq,
                nbn_sound.band_width,
                nbn_volt,
                nbn_sound.nbn_duration,
                nbn_sound.taper,
                gpias_config.fs,
            )

            # 無音を生成
            silence = np.zeros(int(gpias_config.fs * 0.05))
            # nbn開始の無音を追加(100ms)
            # first_silence = np.zeros(int(gpias_config.fs * 0.1))
            # 計測末尾の無音を追加(200ms)
            last_silence = np.zeros(int(gpias_config.fs * 0.2))
            # 無音後のnbnを追加(50ms)
            nbn_sound_pre_burst = _sounds.generate_nbn(
                freq,
                nbn_sound.band_width,
                nbn_volt,
                nbn_sound.nbn_pre_duration,
                nbn_sound.pre_taper,
                gpias_config.fs,
            )

            # gapありとなしで場合分け(1の時gapあり)
            if gap_flag == 1:
                out_sound = np.concatenate(
                    [
                        nbn_sound_arr,
                        silence,
                        nbn_sound_pre_burst,
                        bbn_sound_arr,
                        last_silence,
                    ]
                )
            else:
                out_sound = np.concatenate([nbn_sound_arr, bbn_sound_arr, last_silence])

            # sound_listに追加
            all_sound.append(out_sound)
            sound_info.append(
                {
                    "freq": freq,
                    "gap": gap_flag,
                    "nbn_volt": nbn_volt,
                }
            )

    indices = list(range(len(all_sound)))
    rd.shuffle(indices)

    # 各周波数のディレクトリを保存
    for freq in nbn_sound.freqs:
        freq_dir = os.path.join(gpias_data_dir, f"{freq}Hz")
        os.makedirs(freq_dir, exist_ok=True)
        # チャンネルごとのディレクトリを作成
        os.makedirs(os.path.join(freq_dir, "ch1"), exist_ok=True)
        os.makedirs(os.path.join(freq_dir, "ch2"), exist_ok=True)

    # ランダムに並び替えた音を再生
    for i, idx in enumerate(indices):
        out_sound = all_sound[idx]
        info = sound_info[idx]
        freq = info["freq"]
        gap_flag = info["gap"]
        nbn_volt = info["nbn_volt"]

        # 今から流す音の情報を表示
        log_msg = f"freq={freq}Hz, volt={nbn_volt}V, gap_flag={gap_flag}"
        print(log_msg)

        try:
            rec_signals = _daq.play_and_rec(
                out_sound, gpias_config.fs, ai_ch_str=["ai0", "ai1"]
            )

        except Exception as e:
            print(f"エラーが発生しました: {e}")
            continue

        # 各チャンネルのデータを処理
        for ch_idx, rec_signal in enumerate(rec_signals, 1):
            rec_signal = np.array(rec_signal)

            # ラスト1秒のpeak-to-peak振幅を取得
            last_second = rec_signal[-gpias_config.fs :]
            peak_to_peak = np.ptp(last_second)

            # チャンネルに応じてサマリーデータを保存
            summary_data = summary_data_ch1 if ch_idx == 1 else summary_data_ch2
            summary_data["freq"].append(freq)
            summary_data["gap"].append(gap_flag)
            summary_data["vib"].append(peak_to_peak)

            # 波形データの保存
            time_arr = np.arange(0, 1, 1 / gpias_config.fs)
            waveform_data = _pd.DataFrame({"time": time_arr, "amplitude": last_second})
            freq_dir = os.path.join(gpias_data_dir, f"{freq}Hz")
            ch_dir = f"ch{ch_idx}"
            waveform_filename = (
                f"{freq}Hz_{'gap' if gap_flag else 'nogap'}_{i + 1:03d}_waveform.csv"
            )
            waveform_path = os.path.join(freq_dir, ch_dir, waveform_filename)
            waveform_data.to_csv(waveform_path, index=False)

    # 各チャンネルのサマリーデータを別々のCSVファイルに保存
    final_summary_ch1 = _pd.DataFrame(summary_data_ch1)
    final_summary_ch2 = _pd.DataFrame(summary_data_ch2)

    final_summary_ch1.to_csv(
        os.path.join(gpias_data_dir, "summary_final_ch1.csv"), index=False
    )
    final_summary_ch2.to_csv(
        os.path.join(gpias_data_dir, "summary_final_ch2.csv"), index=False
    )

    return final_summary_ch1, final_summary_ch2
