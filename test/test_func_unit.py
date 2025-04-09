"""
2025.04.08 nosho unit test
README修正
1. 仮想環境作成
2. 

"""
import pytest
import sys
import os
import subprocess
import shlex
import functionary

LAYOUT10 = "owner_ecu01/create_layout10.py"
SIMPLE_LAYOUT = "simple.layout"
OWNER = "../owner_ecu01/ecu01.pub"
CODE_KEY = "../functionary_code/code"
BUILD_KEY = "../functionary_build/build"
PACK_KEY = "../functionary_package/package"
LINK_DIR = "link_metadata"


@pytest.fixture(scope="function", autouse=False)
def setup(layout_path):
    # layout pathが変わるためsubprocessで実行
    print("\n前処理 : layout fileの作成")
    os.chdir("owner_ecu01")
    create_layout_cmd = ["python3", layout_path]
    print(create_layout_cmd)
    subprocess.run(create_layout_cmd, capture_output=False, text=True)

    # src/update.cの書き換え
    print("\n前処理 : Step codeで利用するsrc/update.cの初期化")
    os.chdir("../develop_repository")
    reset_updatec_cmd = ["bash", "src/resetscript.sh"]
    print(reset_updatec_cmd)
    subprocess.run(reset_updatec_cmd, capture_output=False, text=True)


# # monkeypatch利用 simpleなLayoutFile　main関数実行
# @pytest.mark.parametrize(
#     "step_name, layout, verkey, signkey",
#     [
#         ("create-code", SIMPLE_LAYOUT, OWNER, CODE_KEY)
#     ])
# def test_simple(monkeypatch, capfd, step_name, layout, verkey, signkey):

#     monkeypatch.setattr(sys, "argv",
#                         ["functionary.py", "--step-name", step_name,
#                          "--layout", layout,
#                          "--verification-keys", verkey,
#                          "--signing-key", signkey, "--link-dir", LINK_DIR,
#                          "--metadata-directory", LINK_DIR,
#                          "--use-dsse"
#                          ])
#     with pytest.raises(SystemExit) as e:
#         functionary.main()
#     assert e.value.code == 0

#     out, err = capfd.readouterr()
#     print(out)
#     print("XXXX")
#     print(err)
#     # assert match_text in out


# Step成功例
@pytest.mark.parametrize(
    "layout_path, step_name, layout, signkey, exception, rvalue",
    [
        (LAYOUT10, "build", "../owner_ecu01/root.layout",
         BUILD_KEY, SystemExit, 0),

    ])
def test_success(monkeypatch, capfd, setup, step_name, layout,
                 signkey, exception, rvalue):
    # os.chdir("develop_repository")
    print("\nテスト : サプライチェーン実行")

    # Step code
    monkeypatch.setattr(sys, "argv",
                        ["functionary.py", "--step-name", "code",
                         "--layout", layout, "--verification-keys", OWNER,
                         "--signing-key", CODE_KEY, "--link-dir", LINK_DIR,
                         "--metadata-directory", LINK_DIR,
                         "--use-dsse"
                         ])
    print("実行引数 (Step code) ", sys.argv, "\n")

    with pytest.raises(exception) as e:
        functionary.main()
    assert e.value.code == rvalue

    # Step build
    monkeypatch.setattr(sys, "argv",
                        ["functionary.py", "--step-name", step_name,
                         "--layout", layout, "--verification-keys", OWNER,
                         "--signing-key", signkey, "--link-dir", LINK_DIR,
                         "--metadata-directory", LINK_DIR,
                         "--use-dsse"
                         ])
    print("実行引数 (Step build) ", sys.argv, "\n")

    with pytest.raises(exception) as e:
        functionary.main()
    assert e.value.code == rvalue

    # Step package
    monkeypatch.setattr(sys, "argv",
                        ["functionary.py", "--step-name", "package",
                         "--layout", layout, "--verification-keys", OWNER,
                         "--signing-key", PACK_KEY, "--link-dir", LINK_DIR,
                         "--metadata-directory", LINK_DIR,
                         "--use-dsse"
                         ])
    print("実行引数 (Step package) ", sys.argv, "\n")

    with pytest.raises(exception) as e:
        functionary.main()
    assert e.value.code == rvalue

    # Inspection untar
    monkeypatch.setattr(sys, "argv",
                        ["functionary.py", "--step-name", "untar",
                         "--layout", layout, "--verification-keys", OWNER,
                         "--inspect", "--link-dir", LINK_DIR,
                         "--metadata-directory", LINK_DIR,
                         "--use-dsse"
                         ])
    print("実行引数 (Inspection untar) ", sys.argv, "\n")

    with pytest.raises(exception) as e:
        functionary.main()
    assert e.value.code == rvalue

    out, err = capfd.readouterr()
    print(out)
    print("XXXX")
    print(err)
    # assert match_text in out


@pytest.mark.parametrize(
    "layout_path, exception, rvalue, layout",
    [
        # ("test_unit_250408/test_layout01.py", SystemExit, 1,
        #  "../owner_ecu01/test_root_layout/root.layout01")
        # ("test_unit_250408/test_layout03.py", SystemExit, 1,
        #  "../owner_ecu01/test_root_layout/root.layout03")
        # ("test_unit_250408/test_layout05.py", SystemExit, 1,
        #  "../owner_ecu01/test_root_layout/root.layout05")
        # ("test_unit_250408/test_layout07.py", SystemExit, 1,
        #  "../owner_ecu01/test_root_layout/root.layout07")
        # ("test_unit_250408/test_layout09.py", SystemExit, 1,
        #  "../owner_ecu01/test_root_layout/root.layout09")
        # ("test_unit_250408/test_layout11.py", SystemExit, 1,
        #  "../owner_ecu01/test_root_layout/root.layout11")
        ("test_unit_250408/test_layout13.py", SystemExit, 1,
         "../owner_ecu01/test_root_layout/root.layout13")

    ])
def test_error_end(monkeypatch, capfd, setup, layout, exception, rvalue):
    print("\nテスト : サプライチェーン実行")

    # Step code
    monkeypatch.setattr(sys, "argv",
                        ["functionary.py", "--step-name", "code",
                         "--layout", layout, "--verification-keys", OWNER,
                         "--signing-key", CODE_KEY, "--link-dir", LINK_DIR,
                         "--metadata-directory", LINK_DIR,
                         "--use-dsse"
                         ])
    print("実行引数 (Step code) ", sys.argv, "\n")

    with pytest.raises(exception) as e:
        functionary.main()
    if e.value.code != 0:
        assert e.value.code == rvalue
        pytest.exit(f"テスト中止：{e}")
    print()

    # Step build
    monkeypatch.setattr(sys, "argv",
                        ["functionary.py", "--step-name", "build",
                         "--layout", layout, "--verification-keys", OWNER,
                         "--signing-key", BUILD_KEY, "--link-dir", LINK_DIR,
                         "--metadata-directory", LINK_DIR,
                         "--use-dsse"
                         ])
    print("実行引数 (Step build) ", sys.argv, "\n")

    with pytest.raises(exception) as e:
        functionary.main()
    if e.value.code != 0:
        assert e.value.code == rvalue
        pytest.exit(f"テスト中止：{e}")
    print()

    # Step package
    monkeypatch.setattr(sys, "argv",
                        ["functionary.py", "--step-name", "package",
                         "--layout", layout, "--verification-keys", OWNER,
                         "--signing-key", PACK_KEY, "--link-dir", LINK_DIR,
                         "--metadata-directory", LINK_DIR,
                         "--use-dsse"
                         ])
    print("実行引数 (Step package) ", sys.argv, "\n")

    with pytest.raises(exception) as e:
        functionary.main()
    if e.value.code != 0:
        assert e.value.code == rvalue
        pytest.exit(f"テスト中止：{e}")
    print()

    # Inspection untar
    monkeypatch.setattr(sys, "argv",
                        ["functionary.py", "--step-name", "untar",
                         "--layout", layout, "--verification-keys", OWNER,
                         "--inspect", "--link-dir", LINK_DIR,
                         "--metadata-directory", LINK_DIR,
                         "--use-dsse"
                         ])
    print("実行引数 (Inspection untar) ", sys.argv, "\n")

    with pytest.raises(exception) as e:
        functionary.main()
    if e.value.code != 0:
        assert e.value.code == rvalue
        pytest.exit(f"テスト中止：{e}")

    out, err = capfd.readouterr()
    print(out)
    print("XXXX")
    print(err)
