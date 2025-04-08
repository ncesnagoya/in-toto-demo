"""
2025.02.27 nosho
functionary.pyの関数についての単体テスト
/home/vagrant/demo2/test/test_func_execute_cmd.py
"""
import pytest
from unittest.mock import patch, MagicMock

import os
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
from in_toto.common_args import parse_password_and_prompt_args
from in_toto.models._signer import (
    load_public_key_from_file,
    load_crypto_signer_from_pkcs8_file
    )
from getpass import getpass


@pytest.fixture(scope="function", autouse=False)
def setup_method(link_key_set):
    print("setup_method")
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
        ("build", "owner_ecu01/root.layout", test_func_param.LAY_ARG_SET01, test_func_param.LINK_KEY_SET01, False, param_msg.END),
        ("test_gpg", "root_gpg.layout", test_func_param.LAY_ARG_SET02, test_func_param.LINK_KEY_SET01, False, param_msg.END),
        ("untar", "owner_ecu01/root.layout", test_func_param.LAY_ARG_SET01, test_func_param.LINK_KEY_SET01, True, param_msg.END),
        ("test_gpg", "root_gpg.layout", test_func_param.LAY_ARG_SET01, test_func_param.LINK_KEY_SET02, False, param_msg.END),

    ])
def test_normal_end(capfd, step_name, layout_path, layout_key_set, setup_method, inspect, match_text):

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
        ("gpg_keyid", test_func_param.LINK_KEY_SET01, SystemExit, param_msg.ER_STR),
        # ("signer", test_func_param.LINK_KEY_SET01, SystemExit, param_msg.ER_SIGNER),
        # ("base", test_func_param.LINK_KEY_SET01, SystemExit, param_msg.ER_STR),
        # ("metadata_directory", test_func_param.LINK_KEY_SET01, SystemExit, param_msg.ER_STR),
        # ("exclude_patterns", test_func_param.LINK_KEY_SET01, SystemExit, param_msg.ER_LIST),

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
        signer = "E99443CD471EC4E6522C3BE4A5D47135808F386E"
    elif arg == "base":
        base_path = ["base"]
    elif arg == "metadata_directory":
        metadata_directory = ["link_metadata"]
    elif arg == "exclude_patterns":
        print("exclide")
        exclude_patterns = {"aaa": " "}

    layout_path = "owner_ecu01/root.layout"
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

    # assert return_value == 1

    out, err = capfd.readouterr()
    out_s = out.strip().split("\n")[-1]
    # print(return_value)
    print("")
    print(out)
    print("XXXX")
    print(err)

    assert match_text in out
    # os.chdir("..")


# @pytest.mark.parametrize(
#     "step_name, layout_path, layout_key_set, link_key_set, inspect, expected_exception, match_text",
#     [
#         (None, "owner_ecu01/root.layout", test_func_param.LAY_ARG_SET01, test_func_param.LINK_KEY_SET01, False, SystemExit, param_msg.END),
#         (["build"], "owner_ecu01/root.layout", test_func_param.LAY_ARG_SET01, test_func_param.LINK_KEY_SET01, False, SystemExit, param_msg.END),
#         # ("build", None, test_func_param.LAY_ARG_SET01, test_func_param.LINK_KEY_SET01, False, SystemExit, param_msg.END),
#         # ("build", ["owner_ecu01/root.layout"], test_func_param.LAY_ARG_SET01, test_func_param.LINK_KEY_SET01, False, SystemExit, param_msg.END),

#         # ("test_gpg", "root_gpg.layout", test_func_param.NONE_ARG_SET14, test_func_param.NONE_ARG_SET14, False, SystemExit, param_msg.END),
#         # ("build", "owner_ecu01/root.layout", test_func_param.LAY_ARG_SET01, test_func_param.NONE_ARG_SET14, False, SystemExit, param_msg.END),

#     ])
# def test_error_end(capfd, step_name, layout_path, layout_key_set, link_key_set, inspect, expected_exception, match_text):

#     verification_keys, layout_gpg_keyid, layout_gpg_home,  = layout_key_set
#     gpg, gpg_home, signing_key = link_key_set
#     materials_dict = {}
#     products_dict = {}
#     link_cmd_args = {}
#     layout_step = {}
#     print(f"パラメータ: step_name={step_name}, layout_path={layout_path},")
#     print(f"            verification_keys={verification_keys}, layout_gpg_keyid={layout_gpg_keyid},")
#     print(f"            layout_gpg_home={layout_gpg_home}, inspect={inspect}, 以外の引数はデフォルト値")
#     print("XXXX")
#     layout_step = Step.read(test_func_param.LAYOUT_STEP)

#     with patch("functionary._verify_layout", MagicMock()) as mock_verify_layout, \
#          patch("functionary._verify_step_materials", return_value=(layout_step, {})) as mock_verify_materials, \
#          patch("functionary._exeute_cmd", MagicMock()) as mock_execute_cmd, \
#          patch("functionary._verify_step_products", MagicMock()) as mock_verify_products, \
#          patch("functionary._create_link", MagicMock()) as mock_create_link:

#         with pytest.raises(expected_exception) as exc_info:
#             return_value = execute_step(
#                 step_name,
#                 layout_path,
#                 layout_gpg_keyid=layout_gpg_keyid,
#                 layout_gpg_home=layout_gpg_home,
#                 verification_keys=verification_keys,
#                 link_dir_path=".",
#                 record_streams=True,
#                 gpg_keyid=gpg,
#                 gpg_use_default=False,  
#                 gpg_home=gpg_home,
#                 exclude_patterns=None,
#                 base_path=None,
#                 compact_json=False,
#                 record_environment=False,
#                 normalize_line_endings=False,
#                 lstrip_paths=None,
#                 metadata_directory=None,
#                 use_dsse=True,
#                 timeout=in_toto.settings.LINK_CMD_EXEC_TIMEOUT,
#                 # signing_key=signing_key,
#                 signer=None, 
#                 inspect=inspect,
#                 # arg_password=None,
#             )

#             print(return_value)
#             assert return_value == 1
#     out, err = capfd.readouterr()
#     out_s = out.strip().split("\n")[-1]

#     print("")
#     print(out)
#     print("XXXX")
#     print(err)
#     print(exc_info)

    # assert match_text == out_s
    # os.chdir("..")


# # subprocessで実行 subprocessで実行する際に、execute_step()内の関数をMOCK対象にはできない
# @pytest.mark.parametrize(
#     "step_name, layout_path, inspect, match_text, args",
#     [
#         ("build", "owner_ecu01/root.layout", False, param_msg.END, [
#             "--verification-keys", "owner_ecu01/ecu01.pub",
#             "--signing-key", test_func_param.FUNC_KEY]),
#         # ("test_gpg", "root_gpg.layout", test_func_param.LAY_ARG_SET02, test_func_param.LINK_KEY_SET01, False, param_msg.END),
#         # ("untar", "owner_ecu01/root.layout", test_func_param.LAY_ARG_SET01, test_func_param.LINK_KEY_SET01, True, param_msg.END),
#         # ("test_gpg", "root_gpg.layout", test_func_param.LAY_ARG_SET01, test_func_param.LINK_KEY_SET02, False, param_msg.END),

#     ])
# def test_normal_end_sub(capfd, step_name, layout_path, args, inspect, match_text):

#     # verification_keys, layout_gpg_keyid, layout_gpg_home,  = layout_key_set
#     # gpg, gpg_home, signing_key = link_key_set
#     materials_dict = {}
#     products_dict = {}
#     link_cmd_args = {}
#     layout_step = {}
#     metadata = Metadata.load(layout_path)
#     layout = metadata.get_payload()
#     # name_list = list(step.name for step in layout.steps)
#     # index = name_list.index(step_name)
#     # layout_step = layout.steps[index]
#     if not inspect:
#         layout_step = Step.read(test_func_param.LAYOUT_STEP)
#         # print(type(layout_step))
#     else:
#         layout_step = Inspection.read(test_func_param.LAYOUT_INSPECT)
#         # print(type(layout_step))

#     with patch("functionary._verify_layout", MagicMock(return_value="mocked_value")) as mock_verify_layout, \
#          patch("functionary._verify_step_materials", return_value=(layout_step, {})) as mock_verify_materials, \
#          patch("functionary._exeute_cmd", MagicMock()) as mock_execute_cmd, \
#          patch("functionary._verify_step_products", MagicMock()) as mock_verify_products, \
#          patch("functionary._create_link", MagicMock()) as mock_create_link:
#         print(os.getcwd())
#         # with pytest.raises(expected_exception) as exc_info:
#         step_cmd = ["python3", "functionary.py", step_name, layout_path] + args
#         print(step_cmd)
#         result = subprocess.run(step_cmd, capture_output=True, text=True)

#         # print(result.stdout)
#         # mock_verify_layout.assert_called_once()
#         # assert "execute_step got: mocked_value" in result.stdout
#         # assert "Main executed with result: mocked_value" in result.stdout
#         # return_value = execute_step(
#         #     step_name,
#         #     layout_path,
#         #     layout_gpg_keyid=layout_gpg_keyid,
#         #     layout_gpg_home=layout_gpg_home,
#         #     verification_keys=verification_keys,
#         #     link_dir_path=".",
#         #     record_streams=True,
#         #     gpg=gpg,
#         #     gpg_home=gpg_home,
#         #     exclude_patterns=None,
#         #     base_path=None,
#         #     compact_json=False,
#         #     record_environment=False,
#         #     normalize_line_endings=False,
#         #     lstrip_paths=None,
#         #     metadata_directory=None,
#         #     use_dsse=True,
#         #     timeout=in_toto.settings.LINK_CMD_EXEC_TIMEOUT,
#         #     signing_key=signing_key,
#         #     inspect=inspect,
#         #     arg_password=None,
#         # )

#     assert result.returncode == 0
#     # print(exc_info.value)
#     out, err = capfd.readouterr()
#     out_s = out.strip().split("\n")[-1]
#     # print(result)
#     print("")
#     print(out)
#     print("XXXX")
#     print(err)

#     # assert match_text == out_s
#     # os.chdir("..")


# # functionary.main()の呼び出しで実行
# @pytest.mark.parametrize(
#     "step_name, layout_path, inspect, match_text, args",
#     [
#         ("build", "owner_ecu01/root.layout", False, param_msg.END, [
#             "--verification-keys", "owner_ecu01/ecu01.pub",
#             "--signing-key", test_func_param.FUNC_KEY]),
#         # ("test_gpg", "root_gpg.layout", test_func_param.LAY_ARG_SET02, test_func_param.LINK_KEY_SET01, False, param_msg.END),
#         # ("untar", "owner_ecu01/root.layout", test_func_param.LAY_ARG_SET01, test_func_param.LINK_KEY_SET01, True, param_msg.END),
#         # ("test_gpg", "root_gpg.layout", test_func_param.LAY_ARG_SET01, test_func_param.LINK_KEY_SET02, False, param_msg.END),

#     ])
# def test_normal_end_sub(capfd, step_name, layout_path, args, inspect, match_text):

#     # verification_keys, layout_gpg_keyid, layout_gpg_home,  = layout_key_set
#     # gpg, gpg_home, signing_key = link_key_set
#     materials_dict = {}
#     products_dict = {}
#     link_cmd_args = {}
#     layout_step = {}
#     metadata = Metadata.load(layout_path)
#     layout = metadata.get_payload()
#     # name_list = list(step.name for step in layout.steps)
#     # index = name_list.index(step_name)
#     # layout_step = layout.steps[index]
#     if not inspect:
#         layout_step = Step.read(test_func_param.LAYOUT_STEP)
#         # print(type(layout_step))
#     else:
#         layout_step = Inspection.read(test_func_param.LAYOUT_INSPECT)
#         # print(type(layout_step))

#     #  patch("subprocess.run") as mock_subprocess, \
#     with patch("functionary._verify_layout", MagicMock(return_value="mocked_value")) as mock_verify_layout, \
#          patch("functionary._verify_step_materials", return_value=(layout_step, {})) as mock_verify_materials, \
#          patch("functionary._exeute_cmd", MagicMock()) as mock_execute_cmd, \
#          patch("functionary._verify_step_products", MagicMock()) as mock_verify_products, \
#          patch("functionary._create_link", MagicMock()) as mock_create_link:

#         print(os.getcwd())

#         # mock_subprocess.return_value.returncode = 0
#         # with pytest.raises(expected_exception) as exc_info:
#         step_cmd = ["python3", "functionary.py", step_name, layout_path] + args
#         print(step_cmd)
#         result = subprocess.run(step_cmd, capture_output=True, text=True)

#         print(result.stdout)
#         print(result)
#         # mock_verify_layout.assert_called_once()
#         # assert "execute_step got: mocked_value" in result.stdout
#         # assert "Main executed with result: mocked_value" in result.stdout
#         # return_value = execute_step(
#         #     step_name,
#         #     layout_path,
#         #     layout_gpg_keyid=layout_gpg_keyid,
#         #     layout_gpg_home=layout_gpg_home,
#         #     verification_keys=verification_keys,
#         #     link_dir_path=".",
#         #     record_streams=True,
#         #     gpg=gpg,
#         #     gpg_home=gpg_home,
#         #     exclude_patterns=None,
#         #     base_path=None,
#         #     compact_json=False,
#         #     record_environment=False,
#         #     normalize_line_endings=False,
#         #     lstrip_paths=None,
#         #     metadata_directory=None,
#         #     use_dsse=True,
#         #     timeout=in_toto.settings.LINK_CMD_EXEC_TIMEOUT,
#         #     signing_key=signing_key,
#         #     inspect=inspect,
#         #     arg_password=None,
#         # )

#     # assert result.returncode == 0
#     # print(exc_info.value)
#     out, err = capfd.readouterr()
#     out_s = out.strip().split("\n")[-1]
#     # print(result)
#     print("")
#     print(out)
#     print("XXXX")
#     print(err)

#     # assert match_text == out_s
#     # os.chdir("..")
