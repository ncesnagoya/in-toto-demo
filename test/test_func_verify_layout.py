"""
2025.02.27 nosho
functionary.pyの関数についての単体テスト

"""
import pytest
import os
from functionary import _verify_layout
from in_toto.exceptions import SignatureVerificationError, LayoutExpiredError
import param_msg
import param_data
from . import test_func_param
# import run_demo11
import subprocess
import shlex
import run_demo11
from in_toto.models.metadata import Metadata

LAYOUT = "create_layout10.py"
VER_KEYS = ["../owner_ecu01/ecu01.pub"]
GPG_KEYID = ["E99443CD471EC4E6522C3BE4A5D47135808F386E"]
GPG_HOME = "/home/vagrant/.gnupg"
LAY_ARG_SET01 = [VER_KEYS, None, None]
LAY_ARG_SET02 = [None, GPG_KEYID, GPG_HOME]
GPG = "E99443CD471EC4E6522C3BE4A5D47135808F386E"


@pytest.mark.parametrize(
    "layoutfile_path, layout_path, arg_set, match_text",
    [
        (LAYOUT, "../owner_ecu01/root.layout", LAY_ARG_SET01, param_msg.LAYOUT_COMPLETED),
        # (LAYOUT, "../owner_ecu01/test_root.layout", LAY_ARG_SET02, param_msg.LAYOUT_COMPLETED),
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

    # assert match_text == out_s
    # os.chdir("..")


@pytest.mark.parametrize(
    "layout_path, arg_set, match_text",
    [
        ("owner_ecu01/root.layout", [None, {GPG: ""}, GPG_HOME], param_msg.LAYOUT_COMPLETED),
        ("owner_ecu01/root.layout", test_func_param.LAY_ARG_SET03, param_msg.LAYOUT_COMPLETED),
        ("root_gpg.layout", test_func_param.LAY_ARG_SET02, param_msg.LAYOUT_COMPLETED),

    ])
def test_error_end(capfd, layout_path, arg_set, match_text):
    print(os.getcwd())
    set_dir()
    os.chdir("develop_repository")

    verification_keys, gpg_keyid, gpg_home = arg_set

    print(param_msg.LAYOUT_START)
    with pytest.raises(Exception) as exc_info:
        _verify_layout(
            layout_path,
            verification_keys=verification_keys,
            gpg_keyid=gpg_keyid,
            gpg_home=gpg_home,
        )
    print(exc_info)

    out, err = capfd.readouterr()
    # out_s = out.strip().split("\n")[-1]
    print("XXXX")
    print(out)
    print("XXXX")
    print(err)

    # assert match_text == out_s
    # os.chdir("..")


@pytest.mark.parametrize(
    "layout_path, arg_set, expected_exception, match_text",
    [
        ("../owner_ecu01/non_root.layout", test_func_param.LAY_ARG_SET04, FileNotFoundError, param_msg.ER_EXIST_MODIFY),
        # ("", test_func_param.LAY_ARG_SET05, SignatureVerificationError, param_msg.ER_LAYOUT_SIG),
        # ("", test_func_param.LAY_ARG_SET06, LayoutExpiredError, param_msg.ER_LAYOUT_DATE),
        (None, test_func_param.LAY_ARG_SET07, TypeError, param_msg.ER_EXIST_MODIFY),
        # (test_func_param.NONE, test_func_param.LAY_ARG_SET08, TypeError, param_msg.ER_EXIST_MODIFY),
        # ("../owner_ecu01/root.layout", test_func_param.LAY_ARG_SET09, TypeError, param_msg.ER_EXIST_MODIFY),
        ("../owner_ecu01/root.layout", test_func_param.LAY_ARG_SET10, ValueError, param_msg.ER_EXIST_MODIFY),
        # ("owner_ecu01/root.layout", test_func_param.LAY_ARG_SET11, ValueError, param_msg.ER_EXIST_MODIFY),
        # ("root_gpg.layout", test_func_param.LAY_ARG_SET03, SystemExit, param_msg.LAYOUT_COMPLETED),
        # ("owner_ecu01/root.layout", test_func_param.LAY_ARG_SET03, ValueError, param_msg.LAYOUT_COMPLETED),
        # ("root_gpg.layout", test_func_param.LAY_ARG_SET01, SystemExit, param_msg.LAYOUT_COMPLETED),
        # ("owner_ecu01/root.layout", test_func_param.LAY_ARG_SET02, ValueError, param_msg.LAYOUT_COMPLETED),

    ])
def test_args(capfd, layout_path, arg_set, expected_exception, match_text):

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

    # assert exc_info.value.code == 1
    print(exc_info)

    out, err = capfd.readouterr()
    # out_s = out.strip().split("\n")[-2]
    print("XXXX")
    print(out)
    print("XXXX")
    print(err)

    # assert match_text == out_s
    # os.chdir("..")


@pytest.fixture
def setup_method(layoutfile_path):
    # os.chdir("/home/vagrant/demo2")
    set_dir()
    print("前処理")
    print(os.getcwd())
    run_demo11.create_layout(layoutfile_path)
    layout = "owner_ecu01/root.layout"
    return layout


@pytest.mark.parametrize(
    "layoutfile_path, arg_set, expected_exception, match_text",
    [
        ("test_old_create_layout/test_create_layout04.py", test_func_param.LAY_ARG_SET05, SystemExit, param_msg.ER_LAYOUT_SIG),
        ("test_old_create_layout/test_create_layout83.py", test_func_param.LAY_ARG_SET06, SystemExit, param_msg.ER_LAYOUT_DATE),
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

    # assert match_text == out_s
    # os.chdir("..")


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
