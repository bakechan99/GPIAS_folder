import json
import os

import modules

if __name__ == "__main__":
    json_path = os.path.join("configs", "20260110_all.json")

    # jsonファイルの内容を取得
    with open(json_path, "r") as file:
        config_data = json.load(file)

    gpias_config = modules.config.GpiasConfig(**config_data)
    nbn_sound = modules.config.NbnConfig(**config_data)
    bbn_sound = modules.config.BbnConfig(**config_data)

    save_dir = os.path.join("data", "GPIAS_data")
    modules.measure.gpias(nbn_sound, bbn_sound, gpias_config, save_dir)
