"""
2025.02.27 nosho
functionary.pyの関数についての単体テスト

"""
import sys
import os
import pytest
import subprocess
import shlex

from in_toto.models.layout import Step
from functionary import _verify_step_products
import param_msg
from . import test_func_param
import run_demo11
from in_toto.models.metadata import Metadata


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


@pytest.fixture
def setup_method(layout_path, inspect, step_name):
    set_dir()
    # os.chdir("/home/vagrant/demo2")
    print("前処理")
    print(os.getcwd())
    run_demo11.create_layout(layout_path)
    os.chdir("develop_repository")
    # Layout fileのロード
    metadata = Metadata.load("../owner_ecu01/root.layout")
    layout = metadata.get_payload()

    if not inspect:
        name_list = list(step.name for step in layout.steps)
        index = name_list.index(step_name)
        layout_step = layout.steps[index]

    else:
        name_list = list(step.name for step in layout.inspect)
        index = name_list.index(step_name)
        layout_step = layout.inspect[index]

    # # update.cの中身変更
    # update_updatec_cmd = "bash src/updatescript.sh"
    # print(update_updatec_cmd)
    # subprocess.call(shlex.split(update_updatec_cmd))

    return layout_step


@pytest.mark.parametrize(
    "layout_path, inspect, step_name, materials_dict, match_text",
    [
        ("create_layout10.py", False, "build", test_func_param.MATERIALS_DICT, param_msg.VERIFY_PRODUCTS_COMPLETED),
        ("create_layout10.py", False, "code", test_func_param.MATERIALS_DICT4, param_msg.VERIFY_PRODUCTS_COMPLETED),
        ("unit_test/t_layout_p_allow01.py", False, "build", test_func_param.MATERIALS_DICT3, param_msg.VERIFY_PRODUCTS_COMPLETED),
        ("unit_test/t_layout_p_delete01.py", False, "build", test_func_param.MATERIALS_DICT5, param_msg.VERIFY_PRODUCTS_COMPLETED),
        ("unit_test/t_layout_p_require02.py", False, "build", test_func_param.MATERIALS_DICT2, param_msg.VERIFY_PRODUCTS_COMPLETED),

    ])
def test_normal_end(capfd, setup_method, materials_dict, match_text):

    steps = setup_method

    print(">>    products検証開始")
    product_dict = _verify_step_products(
        layout_step=steps,
        materials_dict=materials_dict,
        exclude_patterns=None,
        base_path=None,
        normalize_line_endings=False,
        lstrip_paths=None,
    )
    # assert exc_info.value.code == 1
    out, err = capfd.readouterr()
    # out_s = out.strip().split("\n")[-1]
    print("")
    print(out)
    # print("XXXX")
    print(err)
    print("test_code.product", product_dict)

    # assert match_text in out_s
    # os.chdir("..")


@pytest.mark.parametrize(
    "layout_path, inspect, step_name, materials_dict, expected_exception, match_text",
    [
        ("unit_test/t_layout_p_match01.py", False, "build", test_func_param.MATERIALS_DICT2, SystemExit, param_msg.ER_EXIST_MATCH),
    ])
def test_verify_match(capfd, setup_method, materials_dict, expected_exception, match_text):

    steps = setup_method

    print(">>    products検証開始")
    with pytest.raises(expected_exception) as exc_info:
        _verify_step_products(
            layout_step=steps,
            materials_dict=materials_dict,
            exclude_patterns=None,
            base_path=None,
            normalize_line_endings=False,
            lstrip_paths=None,
        )

    assert exc_info.value.code == 1
    out, err = capfd.readouterr()
    out_s = out.strip().split("\n")[-3]
    print("")
    print(out)
    # print("XXXX")
    print(err)

    # assert match_text in out_s
    # os.chdir("..")


@pytest.mark.parametrize(
    "layout_path, inspect, step_name, materials_dict, expected_exception, match_text",
    [
        ("unit_test/t_layout_p_require01.py", False, "build", test_func_param.MATERIALS_DICT3, SystemExit, param_msg.ER_RULE),
        ("unit_test/t_layout_p_modify01.py", False, "code", test_func_param.MATERIALS_DICT3, SystemExit, param_msg.ER_RULE),
        ("unit_test/t_layout_p_modify01.py", False, "build", test_func_param.MATERIALS_DICT6, SystemExit, param_msg.ER_RULE),
        ("unit_test/t_layout_p_create02.py", False, "build", test_func_param.MATERIALS_DICT3, SystemExit, param_msg.ER_RULE),
        ("unit_test/t_layout_p_delete01.py", False, "code", test_func_param.MATERIALS_DICT2, SystemExit, param_msg.ER_RULE),

    ])
def test_error_end(capfd, setup_method, materials_dict, expected_exception, match_text):

    steps = setup_method

    print(">>    products検証開始")
    with pytest.raises(expected_exception) as exc_info:
        _verify_step_products(
            layout_step=steps,
            materials_dict=materials_dict,
            exclude_patterns=None,
            base_path=None,
            normalize_line_endings=False,
            lstrip_paths=None,
        )

    assert exc_info.value.code == 1
    out, err = capfd.readouterr()
    out_s = out.strip().split("\n")[-2]
    print("")
    print(out)
    # print("XXXX")
    print(err)

    # assert match_text in out_s
    # os.chdir("..")
