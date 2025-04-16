"""
2025.02.27 nosho
functionary.pyの関数についての単体テスト
/home/vagrant/demo2/test/test_func_execute_cmd.py
"""
import pytest
from unittest.mock import patch, MagicMock

import os
import sys
import functionary
from functionary import (
    execute_step,
    _verify_layout,
    _verify_step_materials,
    _verify_step_products,
    _exeute_cmd,
    _create_link
    )
from in_toto.exceptions import BadReturnValueError
import param_msg
from . import test_func_param
import subprocess
from securesystemslib.exceptions import FormatError
import in_toto.settings
from in_toto.models.metadata import Metadata
from in_toto.models.layout import Layout, Step, Inspection
from subprocess import CalledProcessError

GPG_LAYOUT = "owner_ecu01/gpg_layout.py"
GPG = "E99443CD471EC4E6522C3BE4A5D47135808F386E"
GPG_HOME = "/home/vagrant/.gnupg"


@pytest.fixture(scope="function", autouse=False)
def set_dir():

    current_dir = os.path.basename(os.getcwd())
    print(current_dir)
    if current_dir != "demo2":
        # os.chdir("demo2")
        print(os.getcwd())

        # スクリプト自身の絶対パス
        script_dir = os.path.dirname(os.path.abspath(__file__))

        # demo ディレクトリの絶対パス（スクリプトと同階層 or 上の階層にある前提）
        demo_path = os.path.join(script_dir, "..")      # , "demo2")
        demo_path = os.path.abspath(demo_path)

        # demo ディレクトリに移動
        if os.path.isdir(demo_path):
            os.chdir(demo_path)
            # print(f"demo ディレクトリに移動しました: {os.getcwd()}")
        else:
            raise FileNotFoundError(f"demo ディレクトリが見つかりません: {demo_path}")
    print(os.getcwd())


def create_gpg_layout():
    print("\n◎  create_gpg_layout")
    cmd = ["python3", GPG_LAYOUT]
    print(cmd, "\n")
    subprocess.run(cmd, check=True)


@pytest.mark.parametrize(
    "step_name, layout_path, match_text, expected_exception, args",
    [
        # no.5
        #  ("", "owner_ecu01/simple.layout", "usage", SystemExit, {
        #     "ver_key": "owner_ecu01/ecu01.pub",
        #     "sig_key": "functionary_code/code"
        # }),
        # no.6 プロンプト実行
        # python3 functionary.py --step-name [create-code] --layout owner_ecu01/simple.layout --verification-keys owner_ecu01/ecu01.pub --signing-key functionary_code/code
        # (["create-code"], "owner_ecu01/simple.layout", "", TypeError, {
        #     "ver_key": "owner_ecu01/ecu01.pub",
        #     "sig_key": "functionary_code/code"
        # }),
        # no.7
        # ("create-code", "", "usage", SystemExit, {
        #     "ver_key": "owner_ecu01/ecu01.pub",
        #     "sig_key": "functionary_code/code"
        # }),
        # no.8 プロンプト実行
        # python3 functionary.py --step-name create-code --layout [owner_ecu01/simple.layout] --verification-keys owner_ecu01/ecu01.pub --signing-key functionary_code/code
        # ("create-code", ["owner_ecu01/simple.layout"], "", TypeError, {
        #     "ver_key": "owner_ecu01/ecu01.pub",
        #     "sig_key": "functionary_code/code"
        # }),
        # no.9
        ("create-code", "owner_ecu01/simple.layout", "usage", SystemExit, {
            # "ver_key": "owner_ecu01/ecu01.pub",
            "sig_key": "functionary_code/code"
        }),
        # no.10
        # ("create-code", "owner_ecu01/simple.layout", "", SystemExit, {
        #     "ver_key": "owner_ecu01/ecu01.pub",
        #     "lay_gpg": GPG,
        #     "lay_gpg_home": GPG_HOME,
        #     "sig_key": "functionary_code/code"
        # }),
        # no.11 プロンプト実行
        # ython3 functionary.py --step-name create-code --layout owner_ecu01/simple.layout --verification-keys [owner_ecu01/ecu01.pub] --signing-key functionary_code/code
        # ("create-code", "owner_ecu01/simple.layout", "usage", SystemExit, {
        #     "ver_key": ["owner_ecu01/ecu01.pub"],
        #     "sig_key": "functionary_code/code"
        # }),
        # no.12 プロンプト実行
        # python3 functionary.py --step-name create-code --layout owner_ecu01/simple.layout --layout-gpg ["E99443CD471EC4E6522C3BE4A5D47135808F386E"] --signing-key functionary_code/code
        # ("test_gpg", "root_gpg.layout", "", SystemExit, {
        #     "lay_gpg": [GPG],
        #     "lay_gpg_home": GPG_HOME,
        #     "sig_key": "functionary_code/code"
        # }),
        # no.13 プロンプト実行
        # python3 functionary.py --step-name test_gpg --layout root_gpg.layout --layout-gpg "E99443CD471EC4E6522C3BE4A5D47135808F386E" --layout-gpg-home ["/home/vagrant/.gnupg"] --signing-key functionary_code/code
        # ("test_gpg", "root_gpg.layout", "", SystemExit, {
        #     "lay_gpg": GPG,
        #     "lay_ghome": [GPG_HOME],
        #     "sig_key": "functionary_code/code"
        # }),
        # no.14
        ("create-code", "owner_ecu01/simple.layout", "usage", SystemExit, {
            "ver_key": "owner_ecu01/ecu01.pub",
            "gpg": GPG,
            "ghome": GPG_HOME,
            "sig_key": "functionary_code/code"
        }),
        # no.15
        ("create-code", "owner_ecu01/simple.layout", "usage", SystemExit, {
            "ver_key": "owner_ecu01/ecu01.pub",
        }),
        # no.16 プロンプト実行
        # # python3 functionary.py --step-name create-code --layout simple.layout --verification-keys owner_ecu01/ecu01.pub --gpg ["E99443CD471EC4E6522C3BE4A5D47135808F386E"] --gpg-home "/home/vagrant/.gnupg"
        # ("create-code", "owner_ecu01/simple.layout", "usage", SystemExit, {
        #     "ver_key": "owner_ecu01/ecu01.pub",
        #     "gpg": [GPG],
        #     "ghome": GPG_HOME,
        #     # "sig_key": "functionary_code/code"
        # }),
        # no.17 プロンプト実行
        # python3 functionary.py --step-name create-code --layout simple.layout --verification-keys owner_ecu01/ecu01.pub --gpg "E99443CD471EC4E6522C3BE4A5D47135808F386E" --gpg-home ["/home/vagrant/.gnupg"]
        # ("create-code", "owner_ecu01/simple.layout", "usage", SystemExit, {
        #     "ver_key": "owner_ecu01/ecu01.pub",
        #     "gpg": GPG,
        #     "ghome": [GPG_HOME],
        #     # "sig_key": "functionary_code/code"
        # }),
        # no.18
        # ("create-code", "owner_ecu01/simple.layout", "usage", SystemExit, {
        #     "ver_key": "owner_ecu01/ecu01.pub",
        #     "sig_key": ["functionary_code/code"]
        # }),

    ])
def test_key_error_end(monkeypatch, set_dir, capfd, step_name, layout_path,
                       match_text, expected_exception, args):

    # cmd = ["python3", "functionary.py"]
    print(os.getcwd())
    cmd = ["functionary.py"]
    if step_name:
        cmd = cmd + ["--step-name", step_name]
    if layout_path:
        cmd = cmd + ["--layout", layout_path]

    for data in args:
        if "ver_key" in data:
            verification_keys = args["ver_key"]
            cmd = cmd + ["--verification-keys", verification_keys]
        elif "lay_gpg" in data:
            layout_gpg_keyid = args["lay_gpg"]
            cmd = cmd + ["--layout-gpg", layout_gpg_keyid]
        elif "lay_ghome" in data:
            layout_gpg_home = args["lay_ghome"]
            print("lay_ghome", layout_gpg_home)
            cmd = cmd + ["--layout-gpg-home", layout_gpg_home]
        elif "gpg" in data:
            gpg = args["gpg"]
            cmd = cmd + ["--gpg", gpg]
        elif "ghome" in data:
            gpg_home = args["ghome"]
            cmd = cmd + ["--gpg-home", gpg_home]
        elif "sig_key" in data:
            signing_key = args["sig_key"]
            cmd = cmd + ["--signing-key", signing_key]

    monkeypatch.setattr(sys, "argv", cmd)
    print("実行引数 (main) ", sys.argv, "\n")

    print()
    print("subprocess実行cmd: ", cmd)
    print("XXXX")
    # sys.argv = ["functionary.py"] + cmd  # 引数をセット
    with pytest.raises(expected_exception) as exc_info:
        functionary.main()

    print(exc_info)
    print("XXXX")

    out, err = capfd.readouterr()
    print(out)
    print("XXXX")
    print(err)
    if err:
        assert match_text in err
    else:
        assert match_text in out

    # mock_execute_step.assert_called_once()
    # functionary.main()


@pytest.mark.parametrize(
    "step_name, layout_path, match_text, expected_exception, args, options",
    [
        # no.19 プロンプト実行（ただ指定した先にファイルが生成されないだけ）
        # python3 functionary.py --step-name create-code --layout owner_ecu01/simple.layout --verification-keys owner_ecu01/ecu01.pub --signing-key functionary_code/code --link-dir [link_metadata]
        ("create-code", "owner_ecu01/simple.layout", ">>「 Step create-code 」完了", SystemExit,
         {"ver_key": "owner_ecu01/ecu01.pub", "sig_key": "functionary_code/code"},
         {"link": ["link_metadata"]}
         ),
        # no.20 プロンプト実行（ただ指定した先にファイルが生成されないだけ）
        # python3 functionary.py --step-name create-code --layout owner_ecu01/simple.layout --verification-keys owner_ecu01/ecu01.pub --signing-key functionary_code/code --exclude [link_metadata]
        ("create-code", "owner_ecu01/simple.layout", "Listを指定してください", SystemExit,
         {"ver_key": "owner_ecu01/ecu01.pub", "sig_key": "functionary_code/code"},
         {"exclude": ["link_metadata"]}
         ),
        # no.21 プロンプト実行
        # python3 functionary.py --step-name create-code --layout owner_ecu01/simple.layout --verification-keys owner_ecu01/ecu01.pub --signing-key functionary_code/code --base-path [link_metadata]
        ("create-code", "owner_ecu01/simple.layout", "文字列を指定してください", SystemExit,
         {"ver_key": "owner_ecu01/ecu01.pub", "sig_key": "functionary_code/code"},
         {"base": ["link_metadata"]}
         ),
        # no.22 プロンプト実行（ただ指定した先にファイルが生成されないだけ）
        # python3 functionary.py --step-name create-code --layout owner_ecu01/simple.layout --verification-keys owner_ecu01/ecu01.pub --signing-key functionary_code/code --lstrip-paths [link_metadata]
        ("create-code", "owner_ecu01/simple.layout", "usage", SystemExit,
         {"ver_key": "owner_ecu01/ecu01.pub", "sig_key": "functionary_code/code"},
         {"lstrip": ["link_metadata"]}
         ),
        # no.23 プロンプト実行
        # python3 functionary.py --step-name create-code --layout owner_ecu01/simple.layout --verification-keys owner_ecu01/ecu01.pub --signing-key functionary_code/code --metadata-directory [link_metadata]
        ("create-code", "owner_ecu01/simple.layout", "usage", SystemExit,
         {"ver_key": "owner_ecu01/ecu01.pub", "sig_key": "functionary_code/code"},
         {"directory": ["link_metadata"]}
         ),
        # no.24
        ("create-code", "owner_ecu01/simple.layout", "usage", SystemExit,
         {"ver_key": "owner_ecu01/ecu01.pub", "sig_key": "functionary_code/code"},
         {"run": "non"}
         ),
        # no.25 プロンプト実行
        # python3 functionary.py --step-name create-code --layout owner_ecu01/simple.layout --verification-keys owner_ecu01/ecu01.pub --signing-key functionary_code/code --password [pass]
        ("create-code", "owner_ecu01/simple.layout", "usage", SystemExit,
         {"ver_key": "owner_ecu01/ecu01.pub", "sig_key": "functionary_code/code"},
         {"password": ["pass"]}
         ),

    ])
def test_error_end(monkeypatch, capfd, step_name, layout_path, match_text, expected_exception, args, options):

    print(os.getcwd())
    cmd = ["functionary.py"]
    # cmd = ["python3", "functionary.py"]
    if step_name:
        cmd = cmd + ["--step-name", step_name]
    if layout_path:
        cmd = cmd + ["--layout", layout_path]

    for data in args:
        if "ver_key" in data:
            verification_keys = args["ver_key"]
            cmd = cmd + ["--verification-keys", verification_keys]
        elif "sig_key" in data:
            signing_key = args["sig_key"]
            cmd = cmd + ["--signing-key", signing_key]

    for data in options:
        if "link" in data:
            linkdir = options["link"]
            cmd = cmd + ["--link-dir", linkdir]
        elif "exclude" in data:
            exclude = options["exclude"]
            cmd = cmd + ["--exclude", exclude]
        elif "base" in data:
            base = options["base"]
            cmd = cmd + ["--base-path", base]
        elif "lstrip" in data:
            lstrip = options["lstrip"]
            cmd = cmd + ["--lstrip-paths", lstrip]
        elif "directory" in data:
            directory = options["directory"]
            cmd = cmd + ["--metadata-directory", directory]
        elif "run" in data:
            run = options["run"]
            cmd = cmd + ["--run-timeout", run]
        elif "password" in data:
            password = options["password"]
            cmd = cmd + ["--password", password]

    monkeypatch.setattr(sys, "argv", cmd)

    print("実行引数 (main) ", sys.argv, "\n")
    print()
    print("subprocess実行cmd: ", cmd)
    print("XXXX")
    # sys.argv = ["functionary.py"] + cmd  # 引数をセット
    with pytest.raises(expected_exception) as exc_info:
        # result = subprocess.run(cmd, check=True)
        functionary.main()

    # assert result.returncode == 1
    print(exc_info)
    print("XXXX")

    out, err = capfd.readouterr()
    print(out)
    print("XXXX")
    print(err)
    if err:
        assert match_text in err
    else:
        assert match_text in out

    # mock_execute_step.assert_called_once()
    # functionary.main()


# お試しmain関数実行ver.
@pytest.mark.parametrize(
    "step_name, verkey",
    [
        # ("create-code", "owner_ecu01/ecu01.pub")
    ])
def test_normal_end_main(monkeypatch, capfd, step_name, verkey):

    monkeypatch.setattr(sys, "argv",
                        ["functionary.py", "--step-name", step_name,
                         "--layout", "owner_ecu01/simple.layout",
                         "--verification-keys", verkey])

    functionary.main()
    # print()
    # print("main実行cmd: ")
    # print("XXXX")
    # sys.argv = ["functionary.py"] + cmd  # 引数をセット
    # result = subprocess.run(cmd, check=True)
    # result = functionary.main(cmd)
    # assert result.returncode == 0

    out, err = capfd.readouterr()
    print(out)
    print("XXXX")
    print(err)
    # assert match_text in out

    # mock_execute_step.assert_called_once()
    # functionary.main()


# ★comment★　中の検証で引っかからないLayoutを作って実行する or 中が実行されていたら引数チェックOKということでも
@pytest.mark.parametrize(
    "step_name, layout_path, match_text, args",
    [
        ("create-code", "owner_ecu01/simple.layout", param_msg.END, {
            "ver_key": "owner_ecu01/ecu01.pub",
            "sig_key": "functionary_code/code"
        }),
        ("test_gpg", "owner_ecu01/root_gpg.layout", param_msg.END, {
            "lay_gpg": GPG,
            "lay_gpg_home": GPG_HOME,
            "sig_key": "functionary_code/code"
        }),
        ("unpack", "owner_ecu01/simple.layout", param_msg.END, {
            "ver_key": "owner_ecu01/ecu01.pub",
            "sig_key": "functionary_code/code",
            "inspect": ""
        }),
        ("create-code", "owner_ecu01/simple.layout", param_msg.END, {
            "ver_key": "owner_ecu01/ecu01.pub",
            "gpg": GPG,
            "gp_home": GPG_HOME,
        }),
        ("create-code", "owner_ecu01/simple.layout", param_msg.END, {
            "ver_key": "owner_ecu01/ecu01.pub",
            "g_none": "",
            "gp_home": GPG_HOME,
        }),
    ])
def test_key_success(monkeypatch, set_dir, capfd, step_name,
                     layout_path, match_text, args):
    print(os.getcwd())
    create_gpg_layout()
    cmd = ["functionary.py"]
    if step_name:
        cmd = cmd + ["--step-name", step_name]
    if layout_path:
        cmd = cmd + ["--layout", layout_path]

    for data in args:
        if "ver_key" in data:
            verification_keys = args["ver_key"]
            cmd = cmd + ["--verification-keys", verification_keys]
        elif "lay_gpg" in data:
            layout_gpg_keyid = args["lay_gpg"]
            cmd = cmd + ["--layout-gpg", layout_gpg_keyid]
        elif "lay_gpg_home" in data:
            layout_gpg_home = args["lay_gpg_home"]
            cmd = cmd + ["--layout-gpg-home", layout_gpg_home]
        elif "gpg" in data:
            gpg = args["gpg"]
            cmd = cmd + ["--gpg", gpg]
        elif "gp_home" in data:
            gpg_home = args["gp_home"]
            cmd = cmd + ["--gpg-home", gpg_home]
        elif "sig_key" in data:
            signing_key = args["sig_key"]
            cmd = cmd + ["--signing-key", signing_key]
        elif "inspect" in data:
            cmd = cmd + ["--inspect"]
        elif "g_none" in data:
            cmd = cmd + ["--gpg"]

    monkeypatch.setattr(sys, "argv", cmd
                        # ["functionary.py", "--step-name", step_name,
                        #  "--layout", layout_path, "--verification-keys", OWNER,
                        #  "--signing-key", CODE_KEY, "--link-dir", LINK_DIR,
                        #  "--metadata-directory", LINK_DIR,
                        #  "--use-dsse"
                        #  ]
                        )
    print("実行引数 (main) ", sys.argv, "\n")

    with pytest.raises(SystemExit) as e:
        functionary.main()
    assert e.value.code == 0
    # print()
    # print("subprocess実行cmd: ", cmd)
    # print("XXXX")
    # sys.argv = ["functionary.py"] + cmd  # 引数をセット
    # result = subprocess.run(cmd, check=True)
    # assert result.returncode == 0

    out, err = capfd.readouterr()
    print(out)
    print("XXXX")
    print(err)
    assert match_text in out

    # os.chdir("develop_repository")
