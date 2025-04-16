"""
2025.02.27 nosho
functionary.pyの関数についての単体テスト

"""
import os
import pytest
import subprocess
import shlex

from functionary import _verify_step_materials
import run_demo11
from in_toto.models.metadata import Metadata
import param_msg
from . import test_func_param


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
def setup_method(layout_path):
    # os.chdir("/home/vagrant/demo2")
    set_dir()
    print("前処理")
    print(os.getcwd())
    run_demo11.create_layout(layout_path)
    os.chdir("develop_repository")
    # Layout fileのロード
    metadata = Metadata.load("../owner_ecu01/root.layout")
    layout = metadata.get_payload()
    # os.chdir("/home/vagrant/demo2")

    # update.cの中身変更
    update_updatec_cmd = "bash src/updatescript.sh"
    print(update_updatec_cmd)
    subprocess.call(shlex.split(update_updatec_cmd))
    # os.chdir("..")

    return layout


# @pytest.mark.parametrize(
#     "expected_exception, match_text",
#     [(AttributeError, None)])
# def test_none_layout(capfd, expected_exception, match_text):

#     print(">>    materials検証開始")
#     with pytest.raises(expected_exception) as exc_info:
#         _verify_step_materials(
#             step_name=test_func_param.NAME,
#             layout=None,
#             inspect=False,
#             link_dir_path="link_metadata",
#             exclude_patterns=None,
#             base_path=None,
#             normalize_line_endings=False,
#             lstrip_paths=None,
#         )

#     # assert exc_info.value.code == 1
#     print(exc_info)

#     out, err = capfd.readouterr()
#     out_s = out.strip().split("\n")[-2]
#     print("XXXX")
#     print(out)
#     print("XXXX")
#     print(err)

    # assert match_text == out_s
    os.chdir("..")


@pytest.mark.parametrize(
    "layout_path, expected_exception, match_text",
    [
        ("unit_test/t_layout_m_create01.py", SystemExit, param_msg.ER_EXIST_CREATE),
        ("unit_test/t_layout_m_delete01.py", SystemExit, param_msg.ER_EXIST_DELETE),
        ("unit_test/t_layout_m_modify01.py", SystemExit, param_msg.ER_EXIST_MODIFY),
    ])
def test_verify_step_materials(
        capfd, setup_method, expected_exception, match_text):

    layout = setup_method
    print(">>    materials検証開始")
    with pytest.raises(expected_exception) as exc_info:
        _verify_step_materials(
            step_name=test_func_param.NAME,
            layout=layout,
            inspect=False,
            link_dir_path="link_metadata",
            exclude_patterns=None,
            base_path=None,
            normalize_line_endings=False,
            lstrip_paths=None,
        )

    assert exc_info.value.code == 1
    print(exc_info)

    out, err = capfd.readouterr()
    out_s = out.strip().split("\n")[-2]
    print("XXXX")
    print(out)
    print("XXXX")
    print(err)

    # assert match_text == out_s
    os.chdir("..")


@pytest.mark.parametrize(
    "layout_path, arg_set, match_text",
    [
        ("unit_test/t_layout_m_allow01.py", test_func_param.ARG_SET01, param_msg.VERIFY_MATERIALS_COMPLETED),
        ("unit_test/t_layout_m_require02.py", test_func_param.ARG_SET01, param_msg.VERIFY_MATERIALS_COMPLETED),
        ("create_layout10.py", test_func_param.ARG_SET01, param_msg.VERIFY_MATERIALS_COMPLETED),
        ("create_layout10.py", test_func_param.ARG_SET02, param_msg.VERIFY_MATERIALS_COMPLETED),

    ])
def test_normal_end(capfd, setup_method, arg_set, match_text):

    layout = setup_method

    step_name, inspect, link_dir_path, exclude_patterns, base_path, normalize_line_endings, lstrip_paths = arg_set
    print(os.getcwd())
    print(">>    materials検証開始")
    layout_step, materials = _verify_step_materials(
        step_name,
        layout,
        inspect,
        link_dir_path,
        exclude_patterns,
        base_path,
        normalize_line_endings,
        lstrip_paths,
    )

    out, err = capfd.readouterr()
    # out_s = out.strip().split("\n")[-1]
    print("XXXX")
    print(out)
    print("XXXX")
    print(err)
    print("layout", type(layout_step))
    print("materials", materials)

    # assert match_text == out_s
    os.chdir("..")


@pytest.mark.parametrize(
    "layout_path, expected_exception, match_text",
    [
        ("unit_test/t_layout_m_match01.py", SystemExit, param_msg.WAR_FAIL_MATCH),
        ("unit_test/t_layout_m_match02.py", SystemExit, param_msg.WAR_FAIL_MATCH),
        ("unit_test/t_layout_m_match03.py", SystemExit, param_msg.WAR_FAIL_MATCH),
        ("unit_test/t_layout_m_match04.py", SystemExit, param_msg.WAR_FAIL_MATCH),
        ("unit_test/t_layout_m_require01.py", SystemExit, param_msg.VERIFY_MATERIALS_COMPLETED),
    ])
def test_match_warning_end(
        capfd, setup_method, expected_exception, match_text):

    layout = setup_method
    # update.cの中身変更
    print(os.getcwd())
    reset_updatec_cmd = "bash src/resetscript.sh"
    print(reset_updatec_cmd)
    subprocess.call(shlex.split(reset_updatec_cmd))
    os.chdir("../develop_repository")
    print(os.getcwd())

    print(">>    materials検証開始")
    with pytest.raises(expected_exception) as exc_info:
        _verify_step_materials(
            step_name=test_func_param.NAME,
            layout=layout,
            inspect=False,
            link_dir_path="link_metadata",
            exclude_patterns=None,
            base_path=None,
            normalize_line_endings=False,
            lstrip_paths=None,
        )

    # assert exc_info.value.code == 1
    print(exc_info)

    out, err = capfd.readouterr()
    out_s = out.strip().split("\n")[-6]
    print("XXXX")
    print(out)
    print("XXXX")
    print(err)

    # assert match_text in out_s
    os.chdir("..")


@pytest.mark.parametrize(
    "layout_path, arg_set, expected_exception, match_text",
    [
        ("create_layout10.py", test_func_param.ARG_SET03, SystemExit, None),
        ("create_layout10.py", test_func_param.ARG_SET12, SystemExit, None),
        ("create_layout10.py", test_func_param.ARG_SET13, SystemExit, None),
        # ("create_layout10.py", test_func_param.ARG_SET15, TypeError, None),
        ("create_layout10.py", test_func_param.ARG_SET16, TypeError, None),
        ("create_layout10.py", test_func_param.ARG_SET17, ValueError, None),
        # ("create_layout10.py", test_func_param.ARG_SET18, TypeError, None),
        ("create_layout10.py", test_func_param.ARG_SET19, ValueError, None),
        ("create_layout10.py", test_func_param.ARG_SET20, ValueError, None),
    ])
def test_args(capfd, setup_method, arg_set, expected_exception, match_text):

    layout = setup_method

    name, inspect, linkdir, exclude, base, normal, lstrip = arg_set

    print(">>    materials検証開始")
    with pytest.raises(expected_exception) as exc_info:
        _verify_step_materials(
            step_name=name,
            layout=layout,
            inspect=inspect,
            link_dir_path=linkdir,
            exclude_patterns=exclude,
            base_path=base,
            normalize_line_endings=normal,
            lstrip_paths=lstrip,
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
    os.chdir("..")
