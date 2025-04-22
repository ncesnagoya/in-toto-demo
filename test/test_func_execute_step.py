"""
2025.04.17 nosho
functionary.py > execute_step()関数についての単体テスト
~/demo2/test/test_func_execute_step.py
"""
import pytest
from unittest.mock import patch, MagicMock

import os
from functionary import execute_step
import param_msg
from . import test_func_param
import in_toto.settings
from in_toto.models.metadata import Metadata
from in_toto.models.layout import Step, Inspection
from in_toto.common_args import parse_password_and_prompt_args
from in_toto.models._signer import load_crypto_signer_from_pkcs8_file
import run_demo
from getpass import getpass

# GPG, GPG_KEYID, GPG_HOMEはテスト実行前に生成したGPG鍵データに置き換えること
BUILD_KEY = "../functionary_build/build"
GPG = "E99443CD471EC4E6522C3BE4A5D47135808F386E"
GPG_HOME = "/home/vagrant/.gnupg"
LAYOUT_PATH = "create_layout.py"
LAYOUT_GPG_PATH = "gpg_layout.py"
LINK_KEY_SET01 = [None, None, BUILD_KEY]
LINK_KEY_SET02 = [GPG, GPG_HOME, None]


def create_layout(LAYOUT_PATH, LAYOUT_GPG_PATH):
    set_dir()
    print("前処理: Layout fileの作成")
    print(os.getcwd())
    run_demo.create_layout(LAYOUT_PATH)
    run_demo.create_layout(LAYOUT_GPG_PATH)
    # layout = "owner_ecu01/root.layout"
    # return layout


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


@pytest.fixture(scope="function", autouse=False)
def setup_method(link_key_set):
    print("setup_method")
    set_dir()
    print("A: ", os.getcwd())
    create_layout(LAYOUT_PATH, LAYOUT_GPG_PATH)
    print("B: ", os.getcwd())

    os.chdir("develop_repository")
    print(os.getcwd())
    gpg, gpg_home, signing_key = link_key_set

    arg_password = None
    if arg_password is not None:
        password, prompt = parse_password_and_prompt_args(arg_password)
    else:
        password = None
        prompt = False

    # If `--gpg` was set without argument it has the value `True` and
    # we will try to sign with the default key
    gpg_use_default = gpg is True

    # Otherwise we interpret it as actual keyid
    gpg_keyid = None
    if gpg is not True:
        gpg_keyid = gpg

    signer = None
    if signing_key:
        if prompt:
            password = getpass()

        if password is not None:
            password = password.encode()

        signer = load_crypto_signer_from_pkcs8_file(
            signing_key, password
        )

    keys = [gpg_keyid, gpg_use_default, gpg_home, signer]
    return keys


@pytest.mark.parametrize(
    "step_name, layout_path, layout_key_set, link_key_set, inspect, match_text",
    [
        # No.1
        ("build", "../owner_ecu01/root.layout", test_func_param.LAY_ARG_SET01,
         LINK_KEY_SET01, False, param_msg.END),
        # No.2
        ("test_gpg", "../owner_ecu01/root_gpg.layout",
         test_func_param.LAY_ARG_SET02, LINK_KEY_SET01, False, param_msg.END),
        # No.3
        ("untar", "../owner_ecu01/root.layout", test_func_param.LAY_ARG_SET01,
         LINK_KEY_SET01, True, param_msg.END),
        # No.4
        ("test_gpg", "../owner_ecu01/root_gpg.layout",
         test_func_param.LAY_ARG_SET01, LINK_KEY_SET02, False, param_msg.END),

    ])
def test_normal_end(
     capfd, step_name, layout_path, layout_key_set, setup_method, inspect, match_text):

    verification_keys, layout_gpg_keyid, layout_gpg_home,  = layout_key_set
    keys = setup_method
    gpg_keyid = keys[0]
    gpg_use_default = keys[1]
    gpg_home = keys[2]
    signer = keys[3]
    print(f"パラメータ: step_name={step_name}, layout_path={layout_path},")
    print(f"            verification_keys={verification_keys}, layout_gpg_keyid={layout_gpg_keyid},")
    print(f"            layout_gpg_home={layout_gpg_home}, inspect={inspect},")
    print(f"            gpg_keyid={gpg_keyid}, gpg_use_default={gpg_use_default},")
    print(f"            gpg_home={gpg_home}, signer={signer}, 以外の引数はデフォルト値")

    print("XXXX")

    layout_step = {}
    metadata = Metadata.load(layout_path)
    layout = metadata.get_payload()
    # name_list = list(step.name for step in layout.steps)
    # index = name_list.index(step_name)
    # layout_step = layout.steps[index]
    if not inspect:
        layout_step = Step.read(test_func_param.LAYOUT_STEP)
        print(type(layout_step))
    else:
        layout_step = Inspection.read(test_func_param.LAYOUT_INSPECT)
        print(type(layout_step))

    with patch("functionary._verify_layout", MagicMock()) as mock_verify_layout, \
         patch("functionary._verify_step_materials", return_value=(layout_step, {})) as mock_verify_materials, \
         patch("functionary._exeute_cmd", MagicMock()) as mock_execute_cmd, \
         patch("functionary._verify_step_products", MagicMock()) as mock_verify_products, \
         patch("functionary._create_link", MagicMock()) as mock_create_link:

        return_value = execute_step(
            step_name,
            layout_path,
            layout_gpg_keyid=layout_gpg_keyid,
            layout_gpg_home=layout_gpg_home,
            verification_keys=verification_keys,
            link_dir_path=".",
            record_streams=True,
            # gpg=gpg,
            gpg_keyid=gpg_keyid,
            gpg_use_default=gpg_use_default,
            gpg_home=gpg_home,
            exclude_patterns=None,
            base_path=None,
            compact_json=False,
            record_environment=False,
            normalize_line_endings=False,
            lstrip_paths=None,
            metadata_directory=None,
            use_dsse=True,
            timeout=in_toto.settings.LINK_CMD_EXEC_TIMEOUT,
            # signing_key=signing_key,
            signer=signer,
            inspect=inspect,
            # arg_password=None,
        )

    assert return_value == 0
    mock_verify_layout.assert_called_once()
    mock_verify_materials.assert_called_once()
    mock_execute_cmd.assert_called_once()
    mock_verify_products.assert_called_once()
    mock_create_link.assert_called_once()

    # print(exc_info.value)
    out, err = capfd.readouterr()
    out_s = out.strip().split("\n")[-1]
    print(return_value)
    print("")
    print(out)
    print("XXXX")
    print(err)

    # assert match_text == out_s
    # os.chdir("..")


@pytest.mark.parametrize(
    "arg, link_key_set, expected_exception, match_text",
    [
        # no.6
        ("gpg_keyid", LINK_KEY_SET01, SystemExit, param_msg.ER_STR),
        # no.5
        ("signer", LINK_KEY_SET01, SystemExit, param_msg.ER_SIGNER),
        # no.7
        ("base", LINK_KEY_SET01, SystemExit, param_msg.ER_STR),
        # no.8
        ("metadata_directory", LINK_KEY_SET01, SystemExit, param_msg.ER_STR),
        # no.9
        ("exclude_patterns", LINK_KEY_SET01, SystemExit, param_msg.ER_LIST),

    ])
def test_error_end(capfd, arg, setup_method, expected_exception, match_text):

    verification_keys, layout_gpg_keyid, layout_gpg_home = test_func_param.LAY_ARG_SET01
    keys = setup_method
    gpg_keyid = keys[0]
    gpg_use_default = keys[1]
    gpg_home = keys[2]
    signer = keys[3]
    base_path = None
    metadata_directory = None
    exclude_patterns = None

    if arg == "gpg_keyid":
        gpg_keyid = keys[3]
    elif arg == "signer":
        signer = GPG
    elif arg == "base":
        base_path = ["base"]
    elif arg == "metadata_directory":
        metadata_directory = ["link_metadata"]
    elif arg == "exclude_patterns":
        print("exclide")
        exclude_patterns = {"aaa": " "}

    layout_path = "../owner_ecu01/root.layout"
    step_name = "build"
    print(f"パラメータ: step_name={step_name}, layout_path={layout_path},")
    print(f"            base_path={base_path}, exclude_patterns={exclude_patterns},")
    print(f"            metadata_directory={metadata_directory},")
    print(f"            gpg_keyid={gpg_keyid}, gpg_use_default={gpg_use_default},")
    print(f"            gpg_home={gpg_home}, signer={signer}, 以外の引数はデフォルト値")

    print("XXXX")

    layout_step = {}
    metadata = Metadata.load(layout_path)
    layout = metadata.get_payload()
    # name_list = list(step.name for step in layout.steps)
    # index = name_list.index(step_name)
    # layout_step = layout.steps[index]
    inspect = False
    if not inspect:
        layout_step = Step.read(test_func_param.LAYOUT_STEP)
        print(type(layout_step))
    else:
        layout_step = Inspection.read(test_func_param.LAYOUT_INSPECT)
        print(type(layout_step))

    with patch("functionary._verify_layout", MagicMock()) as mock_verify_layout, \
         patch("functionary._verify_step_materials", return_value=(layout_step, {})) as mock_verify_materials, \
         patch("functionary._exeute_cmd", MagicMock()) as mock_execute_cmd, \
         patch("functionary._verify_step_products", MagicMock()) as mock_verify_products, \
         patch("functionary._create_link", MagicMock()) as mock_create_link:

        with pytest.raises(expected_exception) as exc_info:
            execute_step(
                step_name,
                layout_path,
                layout_gpg_keyid=layout_gpg_keyid,
                layout_gpg_home=layout_gpg_home,
                verification_keys=verification_keys,
                link_dir_path=".",
                record_streams=True,
                # gpg=gpg,
                gpg_keyid=gpg_keyid,
                gpg_use_default=gpg_use_default,
                gpg_home=gpg_home,
                exclude_patterns=exclude_patterns,
                base_path=base_path,
                compact_json=False,
                record_environment=False,
                normalize_line_endings=False,
                lstrip_paths=None,
                metadata_directory=metadata_directory,
                use_dsse=True,
                timeout=in_toto.settings.LINK_CMD_EXEC_TIMEOUT,
                # signing_key=signing_key,
                signer=signer,
                inspect=inspect,
                # arg_password=None,
            )
    print(exc_info)

    out, err = capfd.readouterr()
    out_s = out.strip().split("\n")[-1]
    # print(return_value)
    print("")
    print(out)
    print("XXXX")
    print(err)

    assert match_text in out
    # os.chdir("..")
