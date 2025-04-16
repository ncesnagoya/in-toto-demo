"""
2025.02.27 nosho
functionary.pyの関数についての単体テスト
/home/vagrant/demo2/test/test_func_execute_cmd.py
"""
import pytest
import os
from functionary import _create_link
# from in_toto.exceptions import BadReturnValueError
import param_msg
from . import test_func_param
import subprocess
from securesystemslib.exceptions import FormatError
from in_toto.models._signer import load_crypto_signer_from_pkcs8_file


# @pytest.fixture(scope="function")
# def setup():
#     """テスト前に comment_c.py を実行し、テスト後に元に戻す"""


@pytest.mark.parametrize(
    "arg_set_a, arg_set_b, arg_set_c, match_text",
    [
        (test_func_param.LINK_ARG_SET_A01, test_func_param.LINK_ARG_SET_B01,
         test_func_param.LINK_ARG_SET_C01, param_msg.CREATE_LINK_COMPLETED),
        (test_func_param.LINK_ARG_SET_A01, test_func_param.LINK_ARG_SET_B03,
         test_func_param.LINK_ARG_SET_C01, param_msg.CREATE_LINK_COMPLETED),
        (test_func_param.LINK_ARG_SET_A01, test_func_param.LINK_ARG_SET_B04,
         test_func_param.LINK_ARG_SET_C01, param_msg.CREATE_LINK_COMPLETED),
        (test_func_param.LINK_ARG_SET_A05, test_func_param.LINK_ARG_SET_B01,
         test_func_param.LINK_ARG_SET_C01, param_msg.CREATE_LINK_COMPLETED),
        (test_func_param.LINK_ARG_SET_A06, test_func_param.LINK_ARG_SET_B01,
         test_func_param.LINK_ARG_SET_C01, param_msg.CREATE_LINK_COMPLETED),
        (test_func_param.LINK_ARG_SET_A01, test_func_param.LINK_ARG_SET_B10,
         test_func_param.LINK_ARG_SET_C01, param_msg.CREATE_LINK_COMPLETED),
        (test_func_param.LINK_ARG_SET_A01, test_func_param.LINK_ARG_SET_B11,
         test_func_param.LINK_ARG_SET_C01, param_msg.CREATE_LINK_COMPLETED),
        (test_func_param.LINK_ARG_SET_A01, test_func_param.LINK_ARG_SET_B12,
         test_func_param.LINK_ARG_SET_C01, param_msg.CREATE_LINK_COMPLETED),
        (test_func_param.LINK_ARG_SET_A01, test_func_param.LINK_ARG_SET_B13,
         test_func_param.LINK_ARG_SET_C01, param_msg.CREATE_LINK_COMPLETED),
        (test_func_param.LINK_ARG_SET_A01, test_func_param.LINK_ARG_SET_B14,
         test_func_param.LINK_ARG_SET_C01, param_msg.CREATE_LINK_COMPLETED),
        (test_func_param.LINK_ARG_SET_A01, test_func_param.LINK_ARG_SET_B15,
         test_func_param.LINK_ARG_SET_C01, param_msg.CREATE_LINK_COMPLETED),

    ])
def test_normal_end(capfd, arg_set_a, arg_set_b, arg_set_c, match_text):

    name, materials_dict, products_dict, link_cmd_args = arg_set_a
    compact_json, record_environment, metadata_directory, use_dsse, signing_key, byproducts = arg_set_b
    gpg_keyid, gpg_use_default, gpg_home = arg_set_c

    signer = None
    if signing_key:
        password = None
        signer = load_crypto_signer_from_pkcs8_file(
            signing_key, password
        )

    print(param_msg.CREATE_LINK_START)
    link_metadata = _create_link(
        name,
        materials_dict,
        products_dict,
        link_cmd_args,
        gpg_keyid,
        gpg_use_default,
        gpg_home,
        compact_json,
        record_environment,
        metadata_directory,
        use_dsse,
        signer,
        byproducts,
    )

    # assert exc_info.value.code == 1
    # print(exc_info.value)
    out, err = capfd.readouterr()
    # out_s = out.strip().split("\n")[-1]
    print("")
    print(out)
    print("XXXX")
    print(err)
    print(link_metadata)
    print(link_metadata.get_payload())
    assert link_metadata
    # assert match_text == out_s
    # os.chdir("..")


@pytest.mark.parametrize(
    "arg_set_a, arg_set_b, arg_set_c, expected_exception, match_text",
    [
        # (test_func_param.LINK_ARG_SET_A05, test_func_param.LINK_ARG_SET_B01,
        #  test_func_param.LINK_ARG_SET_C01, TypeError,
        #  param_msg.CREATE_LINK_COMPLETED),
        # (test_func_param.LINK_ARG_SET_A06, test_func_param.LINK_ARG_SET_B01,
        #  test_func_param.LINK_ARG_SET_C01, TypeError,
        #  param_msg.CREATE_LINK_COMPLETED),
        (test_func_param.LINK_ARG_SET_A07, test_func_param.LINK_ARG_SET_B01,
         test_func_param.LINK_ARG_SET_C01, FormatError,
         param_msg.CREATE_LINK_COMPLETED),
        (test_func_param.LINK_ARG_SET_A08, test_func_param.LINK_ARG_SET_B01,
         test_func_param.LINK_ARG_SET_C01, FormatError,
         param_msg.CREATE_LINK_COMPLETED),
        (test_func_param.LINK_ARG_SET_A09, test_func_param.LINK_ARG_SET_B01,
         test_func_param.LINK_ARG_SET_C01, FormatError,
         param_msg.CREATE_LINK_COMPLETED),
        # (test_func_param.LINK_ARG_SET_A01, test_func_param.LINK_ARG_SET_B10,
        #  test_func_param.LINK_ARG_SET_C01, TypeError,
        #  param_msg.CREATE_LINK_COMPLETED),
        # (test_func_param.LINK_ARG_SET_A01, test_func_param.LINK_ARG_SET_B11,
        #  test_func_param.LINK_ARG_SET_C01, TypeError,
        #  param_msg.CREATE_LINK_COMPLETED),

    ])
def test_create_link(capfd, arg_set_a, arg_set_b, arg_set_c,
                     expected_exception, match_text):

    name, materials_dict, products_dict, link_cmd_args = arg_set_a
    compact_json, record_environment, metadata_directory, use_dsse, signing_key, byproducts = arg_set_b
    gpg_keyid, gpg_use_default, gpg_home = arg_set_c

    signer = None
    if signing_key:
        password = None
        signer = load_crypto_signer_from_pkcs8_file(
            signing_key, password
        )

    print(param_msg.CREATE_LINK_START)
    with pytest.raises(expected_exception) as exc_info:
        link_metadata = _create_link(
            name,
            materials_dict,
            products_dict,
            link_cmd_args,
            gpg_keyid,
            gpg_use_default,
            gpg_home,
            compact_json,
            record_environment,
            metadata_directory,
            use_dsse,
            signer,
            byproducts,
        )
        print(link_metadata)

    # assert exc_info.value.code == 1
    print(exc_info.value)
    out, err = capfd.readouterr()
    # out_s = out.strip().split("\n")[-1]
    print("")
    print(out)
    print("XXXX")
    print(expected_exception)
    print(err)


    # assert match_text == out_s
    # assert err is ''
