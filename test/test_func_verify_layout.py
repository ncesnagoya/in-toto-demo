"""
2025.04.17 nosho
functionary.py > _verify_layout()関数についての単体テスト
~/demo2/test/test_func_verify_layout.py
"""
import pytest
import os
from functionary import _verify_layout
import param_msg
from . import test_func_param
import run_demo

# GPG, GPG_KEYID, GPG_HOMEはテスト実行前に生成したGPG鍵データに置き換えること
LAYOUT = "create_layout.py"
VER_KEYS = ["../owner_ecu01/ecu01.pub"]
GPG = "E99443CD471EC4E6522C3BE4A5D47135808F386E"
GPG_KEYID = ["E99443CD471EC4E6522C3BE4A5D47135808F386E"]
GPG_HOME = "/home/vagrant/.gnupg"
LAY_ARG_SET01 = [VER_KEYS, None, None]
LAY_ARG_SET02 = [None, GPG_KEYID, GPG_HOME]
LAY_ARG_SET03 = [VER_KEYS, GPG_KEYID, GPG_HOME]


@pytest.fixture
def setup_method(layoutfile_path):
    set_dir()
    print("前処理")
    print(os.getcwd())
    run_demo.create_layout(layoutfile_path)
    layout = "owner_ecu01/root.layout"
    return layout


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


@pytest.mark.parametrize(
    "layoutfile_path, layout_path, arg_set, match_text",
    [
        # No.1
        (LAYOUT, "../owner_ecu01/root.layout", LAY_ARG_SET01,
         param_msg.LAYOUT_COMPLETED),
        # No.2
        (LAYOUT, "../owner_ecu01/root_gpg.layout", LAY_ARG_SET02,
         param_msg.LAYOUT_COMPLETED),
    ])
def test_normal_end(capfd, setup_method, layout_path, arg_set, match_text):
    print(os.getcwd())
    set_dir()
    os.chdir("develop_repository")
    verification_keys, gpg_keyid, gpg_home = arg_set

    print(param_msg.LAYOUT_START)
    _verify_layout(
        layout_path,
        verification_keys=verification_keys,
        gpg_keyid=gpg_keyid,
        gpg_home=gpg_home,
    )

    out, err = capfd.readouterr()
    # out_s = out.strip().split("\n")[-1]
    print("XXXX")
    print(out)
    print("XXXX")
    print(err)

    assert match_text in out


@pytest.mark.parametrize(
    "layout_path, arg_set, expected_exception",
    [
        # No.3
        ("../owner_ecu01/root.layout", LAY_ARG_SET03, ValueError),
        # No.4
        ("../owner_ecu01/non_root.layout", LAY_ARG_SET01, FileNotFoundError),
        # No.12
        ("../owner_ecu01/root_gpg.layout", LAY_ARG_SET01, SystemExit),
        # No.13
        ("../owner_ecu01/root.layout", LAY_ARG_SET02, ValueError),
        # No.14
        ("../owner_ecu01/root_gpg.layout", LAY_ARG_SET03, SystemExit),
    ])
def test_args(capfd, layout_path, arg_set, expected_exception):

    verification_keys, gpg_keyid, gpg_home = arg_set
    set_dir()
    os.chdir("develop_repository")

    print(param_msg.LAYOUT_START)
    with pytest.raises(expected_exception) as exc_info:
        _verify_layout(
            layout_path,
            verification_keys=verification_keys,
            gpg_keyid=gpg_keyid,
            gpg_home=gpg_home,
        )

    print(exc_info)

    out, err = capfd.readouterr()
    print("XXXX")
    print(out)
    print("XXXX")
    print(err)


@pytest.mark.parametrize(
    "layoutfile_path, arg_set, expected_exception, match_text",
    [
        # No.5
        ("test_old_create_layout/test_create_layout04.py",
         test_func_param.LAY_ARG_SET05, SystemExit, param_msg.ER_LAYOUT_SIG),
        # No.6
        ("test_old_create_layout/test_create_layout83.py",
         test_func_param.LAY_ARG_SET06, SystemExit, param_msg.ER_LAYOUT_DATE),
    ])
def test_layout(capfd, setup_method, arg_set, expected_exception, match_text):

    layout_path = setup_method
    verification_keys, gpg_keyid, gpg_home = arg_set

    print(os.getcwd())
    print(param_msg.LAYOUT_START)
    with pytest.raises(expected_exception) as exc_info:
        _verify_layout(
            layout_path,
            verification_keys=verification_keys,
            gpg_keyid=gpg_keyid,
            gpg_home=gpg_home,
        )

    # assert exc_info.value.code == 1
    print(exc_info)

    out, err = capfd.readouterr()
    # out_s = out.strip().split("\n")[-2]
    print("XXXX")
    print(out)
    print("XXXX")
    print(err)

    assert match_text in out
