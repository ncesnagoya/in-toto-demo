"""
2025.02.27 nosho
functionary.pyの関数についての単体テスト
/home/vagrant/demo2/test/test_func_execute_cmd.py
"""
import pytest
import os
from functionary import _exeute_cmd
from in_toto.exceptions import BadReturnValueError
import param_msg
from . import test_func_param
import subprocess
from securesystemslib.exceptions import FormatError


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


@pytest.fixture(scope="function")
def setup():
    """テスト前に comment_c.py を実行し、テスト後に元に戻す"""
    set_dir()
    file_path = "../develop_repository/src/update.c"
    print(os.getcwd())
    os.chdir("test")
    # コメントアウトする
    subprocess.run(["python", "comment_c.py", file_path], check=True)
    print("前処理: update.c をコメントアウトしました")
    os.chdir("../develop_repository")

    yield  # テスト実行

    # コメントを元に戻す
    print(os.getcwd())
    os.chdir("../test")
    subprocess.run(["python", "comment_c.py", file_path], check=True)
    print("後処理: update.c のコメントを元に戻しました")
    os.chdir("..")


@pytest.mark.parametrize(
    "arg_set, expected_exception, match_text",
    [
        # (test_func_param.CMD_ARG_SET02, KeyError, param_msg.COMMAND_COMPLETED), # なし
        (test_func_param.CMD_ARG_SET04, FormatError, param_msg.ER_EXCUTE_CMD),
        (test_func_param.CMD_ARG_SET05, subprocess.TimeoutExpired, param_msg.ER_EXCUTE_CMD),
        (test_func_param.CMD_ARG_SET06, BadReturnValueError, param_msg.ER_EXCUTE_CMD),
    ])
def test_exeute_cmd(capfd, arg_set, expected_exception, match_text):

    link_cmd_args, record_streams, timeout = arg_set

    print(param_msg.COMMAND_START)
    with pytest.raises(expected_exception) as exc_info:
        byproduts = _exeute_cmd(
            link_cmd_args=link_cmd_args,
            record_streams=record_streams,
            timeout=timeout
        )
        print(byproduts)

    # assert exc_info.value.code == 1
    print(exc_info.value)
    out, err = capfd.readouterr()
    out_s = out.strip().split("\n")[-1]
    print("")
    print(out)
    print("XXXX")
    print(err)

    # assert match_text == out_s
    # assert err is ''


@pytest.mark.parametrize(
    "cmd, expected_exception, match_text",
    [
        (test_func_param.EXPECTED_COMMAND, BadReturnValueError, param_msg.ER_EXCUTE_CMD),
        # (["make"], BadReturnValueError, "")
    ])
def test_exeute_cmd_set(capfd, setup, cmd, expected_exception, match_text):
    print(os.getcwd())
    # os.chdir("/home/vagrant/demo2/develop_repository")
    print(param_msg.COMMAND_START)
    with pytest.raises(expected_exception) as exc_info:
        byproduts = _exeute_cmd(
            link_cmd_args=cmd,
            record_streams=True,
            # timeout=in_toto.settings.LINK_CMD_EXEC_TIMEOUT,
        )
        print(byproduts)

    # assert exc_info.value.code == 1
    out, err = capfd.readouterr()
    out_s = out.strip().split("\n")[-1]
    print("")
    print(out)
    # print("XXXX")
    print(err)
    print(expected_exception)

    # assert match_text == out_s


@pytest.mark.parametrize(
    "arg_set, match_text",
    [
        (test_func_param.CMD_ARG_SET01, param_msg.COMMAND_COMPLETED),
        (test_func_param.CMD_ARG_SET02, param_msg.COMMAND_COMPLETED),
        (test_func_param.CMD_ARG_SET03, param_msg.COMMAND_COMPLETED),
    ])
def test_normal_end(capfd, arg_set, match_text):

    link_cmd_args, record_streams, timeout = arg_set

    print(param_msg.COMMAND_START)
    byproduts = _exeute_cmd(
            link_cmd_args=link_cmd_args,
            record_streams=record_streams,
            timeout=timeout
    )

    # assert exc_info.value.code == 1
    # print(exc_info.value)
    out, err = capfd.readouterr()
    out_s = out.strip().split("\n")[-1]
    print("")
    print(out)
    print("XXXX")
    print(err)
    print(byproduts)

    assert match_text == out_s
    # os.chdir("..")
