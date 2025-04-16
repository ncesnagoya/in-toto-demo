"""
2025.04.08 nosho unit test


"""
import pytest
import sys
import os
import subprocess
import shlex
import functionary

LAYOUT10 = "create_layout10.py"
ROOT_LAYOUT10 = "../owner_ecu01/root.layout"
SIMPLE_LAYOUT = "simple.layout"
OWNER = "../owner_ecu01/ecu01.pub"
CODE_KEY = "../functionary_code/code"
BUILD_KEY = "../functionary_build/build"
PACK_KEY = "../functionary_package/package"
LINK_DIR = "link_metadata"


def set_dir():

    current_dir = os.path.basename(os.getcwd())
    if current_dir != "develop_repository":
        # os.chdir("demo2")

        # スクリプト自身の絶対パス
        script_dir = os.path.dirname(os.path.abspath(__file__))

        # demo ディレクトリの絶対パス（スクリプトと同階層 or 上の階層にある前提）
        demo_path = os.path.join(script_dir, "..", "develop_repository")
        demo_path = os.path.abspath(demo_path)

        # demo ディレクトリに移動
        if os.path.isdir(demo_path):
            os.chdir(demo_path)
            # print(f"demo ディレクトリに移動しました: {os.getcwd()}")
        else:
            raise FileNotFoundError(f"demo ディレクトリが見つかりません: {demo_path}")
    print(os.getcwd())


@pytest.fixture(scope="function", autouse=False)
def setup(layout_path):
    set_dir()
    # layout pathが変わるためsubprocessで実行
    print("\n前処理 : layout fileの作成")
    os.chdir("../owner_ecu01")
    create_layout_cmd = ["python3", layout_path]
    print(create_layout_cmd)
    print(os.getcwd())
    subprocess.run(create_layout_cmd,
                   check=True, capture_output=False, text=True)

    # src/update.cの書き換え
    print("\n前処理 : Step codeで利用するsrc/update.cの初期化")
    os.chdir("../develop_repository")
    reset_updatec_cmd = ["bash", "src/resetscript.sh"]
    print(reset_updatec_cmd)
    subprocess.run(reset_updatec_cmd,
                   check=True, capture_output=False, text=True)


def tamper_with_layout(tamper_layout):
    # layout fileの改ざん
    print("\nlayout fileの改ざん")
    os.chdir("../owner_ecu01")
    create_layout_cmd = ["python3", tamper_layout]
    print(create_layout_cmd)
    subprocess.run(create_layout_cmd,
                   check=True, capture_output=False, text=True)
    os.chdir("../develop_repository")


def execute_sh(sh_script):
    # .shファイルを実行し、サプライチェーン内でmetadataを改ざんするための関数
    print("\nmetadataを改ざん（シェルスクリプト実行）")
    os.chdir("..")
    print(os.getcwd())
    script_cmd = ["bash", sh_script]
    print(script_cmd)
    subprocess.run(script_cmd, check=True, capture_output=False, text=True)
    os.chdir("develop_repository")


def reset_run():
    print("\nreset artifacts run_demo12.py -c を実行")
    print(os.getcwd())
    os.chdir("..")
    reset_cmd = "python run_demo12.py -c"
    print(reset_cmd)
    subprocess.run(shlex.split(reset_cmd),
                   check=True, capture_output=True, text=True)
    print(os.getcwd())

    update_cmd = "python run_demo12.py"
    print(update_cmd)
    subprocess.run(shlex.split(update_cmd),
                   check=True, capture_output=True, text=True)
    os.chdir("develop_repository")
    print("reset_run()完了")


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
    print(os.getcwd())
    # os.chdir("..")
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
        ("test_unit_250408/test_layout01.py", SystemExit, 1,
         "../owner_ecu01/test_root_layout/root.layout01"),
        # ("test_unit_250408/test_layout03.py", SystemExit, 1,
        #  "../owner_ecu01/test_root_layout/root.layout03"),
        # ("test_unit_250408/test_layout05.py", SystemExit, 1,
        #  "../owner_ecu01/test_root_layout/root.layout05"),
        # ("test_unit_250408/test_layout07.py", SystemExit, 1,
        #  "../owner_ecu01/test_root_layout/root.layout07"),
        # ("test_unit_250408/test_layout09.py", SystemExit, 1,
        #  "../owner_ecu01/test_root_layout/root.layout09"),
        # ("test_unit_250408/test_layout11.py", SystemExit, 1,
        #  "../owner_ecu01/test_root_layout/root.layout11"),
        # ("test_unit_250408/test_layout13.py", SystemExit, 1,
        #  "../owner_ecu01/test_root_layout/root.layout13"),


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
        # pytest.exit(f"テスト中止：{e}")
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
        # pytest.exit(f"テスト中止：{e}")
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
        # pytest.exit(f"テスト中止：{e}")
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
        # pytest.exit(f"テスト中止：{e}")

    out, err = capfd.readouterr()
    print(out)
    print("XXXX")
    print(err)


@pytest.mark.parametrize(
    "layout_path, tamper_layout, exception, rvalue, layout, tag, sh_script",
    [
        (LAYOUT10, "test_unit_250408/test_layout15.py", SystemExit, 1,
         ROOT_LAYOUT10, "_c", "test/test_old_sh/test_no15.sh"),
        (LAYOUT10, "test_unit_250408/test_layout17.py", SystemExit, 1,
         ROOT_LAYOUT10, "c_b", "test/test_old_sh/test_no17.sh"),
        # (LAYOUT10, "test_unit_250408/test_layout19.py", SystemExit, 1,
        #  ROOT_LAYOUT10, "b_p", "test/test_old_sh/test_no19.sh"),
        # (LAYOUT10, "test_unit_250408/test_layout21.py", SystemExit, 1,
        #  ROOT_LAYOUT10, "_c", "test/test_old_sh/test_no15.sh"),
        # (LAYOUT10, "test_unit_250408/test_layout23.py", SystemExit, 1,
        #  ROOT_LAYOUT10, "c_b", "test/test_old_sh/test_no17.sh"),
        # (LAYOUT10, "test_unit_250408/test_layout25.py", SystemExit, 1,
        #  ROOT_LAYOUT10, "b_p", "test/test_old_sh/test_no19.sh"),
        # (LAYOUT10, LAYOUT10, SystemExit, 1,
        #  ROOT_LAYOUT10, "_c", "test/test_old_sh/test_no27.sh"),
        # (LAYOUT10, LAYOUT10, SystemExit, 1,
        #  ROOT_LAYOUT10, "c_b", "test/test_old_sh/test_no27.sh"),
        # (LAYOUT10, LAYOUT10, SystemExit, 1,
        #  ROOT_LAYOUT10, "b_p", "test/test_old_sh/test_no29.sh"),
        # (LAYOUT10, LAYOUT10, SystemExit, 1,
        #  ROOT_LAYOUT10, "p_u", "test/test_old_sh/test_no30.sh"),
        # (LAYOUT10, LAYOUT10, SystemExit, 1,
        #  ROOT_LAYOUT10, "c_b", "test/test_old_sh/test_no35.sh"),
        # (LAYOUT10, LAYOUT10, SystemExit, 1,
        #  ROOT_LAYOUT10, "c_b", "test/test_old_sh/test_no36.sh"),
        # (LAYOUT10, LAYOUT10, SystemExit, 1,
        #  ROOT_LAYOUT10, "b_p", "test/test_old_sh/test_no71.sh"),
        # (LAYOUT10, "test_unit_250408/test_layout103.py", SystemExit, 1,
        #  ROOT_LAYOUT10, "c_b", "test/test_old_sh/test_no00.sh"),
        # (LAYOUT10, "test_unit_250408/test_layout104.py", SystemExit, 1,
        #  ROOT_LAYOUT10, "b_p", "test/test_old_sh/test_no00.sh"),
        # (LAYOUT10, "test_unit_250408/test_layout105.py", SystemExit, 1,
        #  ROOT_LAYOUT10, "p_u", "test/test_old_sh/test_no00.sh"),
        # (LAYOUT10, "test_unit_250408/test_layout111.py", SystemExit, 1,
        #  ROOT_LAYOUT10, "c_b", "test/test_old_sh/test_no111.sh"),
        # (LAYOUT10, "test_unit_250408/test_layout112.py", SystemExit, 1,
        #  ROOT_LAYOUT10, "b_p", "test/test_old_sh/test_no112.sh"),
        # (LAYOUT10, "test_unit_250408/test_layout113.py", SystemExit, 1,
        #  ROOT_LAYOUT10, "p_u", "test/test_old_sh/test_no113.sh"),
        # (LAYOUT10, LAYOUT10, SystemExit, 1,
        #  ROOT_LAYOUT10, "c_b", "test/test_old_sh/test_no117.sh"),
        # (LAYOUT10, LAYOUT10, SystemExit, 1,
        #  ROOT_LAYOUT10, "b_p", "test/test_old_sh/test_no118.sh"),
        # (LAYOUT10, LAYOUT10, SystemExit, 1,
        #  ROOT_LAYOUT10, "p_u", "test/test_old_sh/test_no120.sh"),
        # (LAYOUT10, LAYOUT10, SystemExit, 1,
        #  ROOT_LAYOUT10, "c_b", "test/test_old_sh/test_no129.sh"),
        # (LAYOUT10, LAYOUT10, SystemExit, 1,
        #  ROOT_LAYOUT10, "b_p", "test/test_old_sh/test_no130.sh"),
        # (LAYOUT10, LAYOUT10, SystemExit, 1,
        #  ROOT_LAYOUT10, "p_u", "test/test_old_sh/test_no131.sh"),
        # (LAYOUT10, LAYOUT10, SystemExit, 1,
        #  ROOT_LAYOUT10, "_c", "test/test_old_sh/test_no132.sh"),
        # (LAYOUT10, LAYOUT10, SystemExit, 1,
        #  ROOT_LAYOUT10, "c_b", "test/test_old_sh/test_no133.sh"),
        # (LAYOUT10, LAYOUT10, SystemExit, 1,
        #  ROOT_LAYOUT10, "b_p", "test/test_old_sh/test_no134.sh"),
        # (LAYOUT10, LAYOUT10, SystemExit, 1,
        #  ROOT_LAYOUT10, "p_u", "test/test_old_sh/test_no135.sh"),

        # (LAYOUT10, "test_unit_250408/test_layout136.py", SystemExit, 1,  # ↓3ケースStepへの攻撃のため、処理を止めて実行必要
        #  ROOT_LAYOUT10, "_c", "test/test_old_sh/test_no139.sh"),
        # (LAYOUT10, LAYOUT10, SystemExit, 1,
        #  ROOT_LAYOUT10, "c_b", "test/test_old_sh/test_no137.sh"),
        # (LAYOUT10, LAYOUT10, SystemExit, 1,
        #  ROOT_LAYOUT10, "p_u", "test/test_old_sh/test_no138.sh"),

        # (LAYOUT10, "test_unit_250408/test_layout139.py", SystemExit, 1,
        #  ROOT_LAYOUT10, "_c", "test/test_old_sh/test_no139.sh"),
        # (LAYOUT10, "test_unit_250408/test_layout140.py", SystemExit, 1,
        #  ROOT_LAYOUT10, "c_b", "test/test_old_sh/test_no140.sh"),
        # (LAYOUT10, "test_unit_250408/test_layout141.py", SystemExit, 1,
        #  ROOT_LAYOUT10, "b_p", "test/test_old_sh/test_no141.sh"),

        # (LAYOUT10, "test_unit_250408/test_layout142.py", SystemExit, 1,
        #  ROOT_LAYOUT10, "_c", "test/test_old_sh/test_no139.sh"),
        # (LAYOUT10, "test_unit_250408/test_layout143.py", SystemExit, 1,
        #  ROOT_LAYOUT10, "c_b", "test/test_old_sh/test_no140.sh"),
        # (LAYOUT10, "test_unit_250408/test_layout144.py", SystemExit, 1,
        #  ROOT_LAYOUT10, "b_p", "test/test_old_sh/test_no141.sh"),
    ])
def test_tamper_with_metadata(
        monkeypatch, capfd, setup, tamper_layout, layout,
        exception, rvalue, tag, sh_script):
    print("\nテスト : サプライチェーン実行")
    print(os.getcwd())
    # code前で改ざん
    if tag == "_c":
        print("code前で改ざん")
        tamper_with_layout(tamper_layout)
        execute_sh(sh_script)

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
        # pytest.exit(f"テスト中止：{e}")
    print()

    # code-build間で改ざん
    if tag == "c_b":
        print("code-build間で改ざん")
        tamper_with_layout(tamper_layout)
        execute_sh(sh_script)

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
        # pytest.exit(f"テスト中止：{e}")
    print()

    # build-package間で改ざん
    if tag == "b_p":
        print("build-package間で改ざん")
        tamper_with_layout(tamper_layout)
        execute_sh(sh_script)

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
        # pytest.exit(f"テスト中止：{e}")
    print()

    # package-untar間で改ざん
    if tag == "p_u":
        print("package-untar間で改ざん")
        tamper_with_layout(tamper_layout)
        execute_sh(sh_script)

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
        # pytest.exit(f"テスト中止：{e}")

    out, err = capfd.readouterr()
    print(out)
    print("XXXX")
    print(err)

    reset_run()


@pytest.mark.parametrize(
    "layout_path, tamper_layout, layout, tag, sh_script",
    [
        # (LAYOUT10, LAYOUT10,
        #  ROOT_LAYOUT10, "_c", "test/test_old_sh/test_no75.sh"),
        # (LAYOUT10, LAYOUT10,
        #  ROOT_LAYOUT10, "c_b", "test/test_old_sh/test_no77.sh"),
        (LAYOUT10, LAYOUT10,
         ROOT_LAYOUT10, "b_p", "test/test_old_sh/test_no79.sh"),
        (LAYOUT10, LAYOUT10,
         ROOT_LAYOUT10, "p_u", "test/test_old_sh/test_no81.sh"),

        # (LAYOUT10, "test_unit_250408/test_layout145.py",
        #  ROOT_LAYOUT10, "_c", "test/test_old_sh/test_no00.sh"),
        # (LAYOUT10, "test_unit_250408/test_layout147.py",
        #  ROOT_LAYOUT10, "c_b", "test/test_old_sh/test_no00.sh"),
        # (LAYOUT10, "test_unit_250408/test_layout149.py",
        #  ROOT_LAYOUT10, "b_p", "test/test_old_sh/test_no00.sh"),

    ]
)
def test_attack_with_metadata(
        monkeypatch, capfd, setup, tamper_layout, layout, tag, sh_script):
    print("\nテスト : サプライチェーン実行")
    print(os.getcwd())
    # code前で改ざん
    if tag == "_c":
        print("code前で改ざん")
        tamper_with_layout(tamper_layout)
        execute_sh(sh_script)

    # Step code
    monkeypatch.setattr(sys, "argv",
                        ["functionary.py", "--step-name", "code",
                         "--layout", layout, "--verification-keys", OWNER,
                         "--signing-key", CODE_KEY, "--link-dir", LINK_DIR,
                         "--metadata-directory", LINK_DIR,
                         "--use-dsse"
                         ])
    print("実行引数 (Step code) ", sys.argv, "\n")

    with pytest.raises(SystemExit) as e:
        functionary.main()
    assert e.value.code == 0
    print()

    # code-build間で改ざん
    if tag == "c_b":
        print("code-build間で改ざん")
        tamper_with_layout(tamper_layout)
        execute_sh(sh_script)

    # Step build
    monkeypatch.setattr(sys, "argv",
                        ["functionary.py", "--step-name", "build",
                         "--layout", layout, "--verification-keys", OWNER,
                         "--signing-key", BUILD_KEY, "--link-dir", LINK_DIR,
                         "--metadata-directory", LINK_DIR,
                         "--use-dsse"
                         ])
    print("実行引数 (Step build) ", sys.argv, "\n")

    with pytest.raises(SystemExit) as e:
        functionary.main()
    assert e.value.code == 0

    print()

    # build-package間で改ざん
    if tag == "b_p":
        print("build-package間で改ざん")
        tamper_with_layout(tamper_layout)
        execute_sh(sh_script)

    # Step package
    monkeypatch.setattr(sys, "argv",
                        ["functionary.py", "--step-name", "package",
                         "--layout", layout, "--verification-keys", OWNER,
                         "--signing-key", PACK_KEY, "--link-dir", LINK_DIR,
                         "--metadata-directory", LINK_DIR,
                         "--use-dsse"
                         ])
    print("実行引数 (Step package) ", sys.argv, "\n")

    with pytest.raises(SystemExit) as e:
        functionary.main()
    assert e.value.code == 0

    print()

    # package-untar間で改ざん
    if tag == "p_u":
        print("package-untar間で改ざん")
        tamper_with_layout(tamper_layout)
        execute_sh(sh_script)

    # Inspection untar
    monkeypatch.setattr(sys, "argv",
                        ["functionary.py", "--step-name", "untar",
                         "--layout", layout, "--verification-keys", OWNER,
                         "--inspect", "--link-dir", LINK_DIR,
                         "--metadata-directory", LINK_DIR,
                         "--use-dsse"
                         ])
    print("実行引数 (Inspection untar) ", sys.argv, "\n")

    with pytest.raises(SystemExit) as e:
        functionary.main()
    assert e.value.code == 0

    # out, err = capfd.readouterr()
    # print(out)
    # print("XXXX")
    # print(err)

    reset_run()


@pytest.mark.parametrize(
    "layout_path, tamper_layout, skip, layout, tag, sh_script",
    [
        (LAYOUT10, "test_unit_250408/test_layout156.py", "code",
         ROOT_LAYOUT10, "_c", "test/test_old_sh/test_no00.sh"),
        (LAYOUT10, "test_unit_250408/test_layout158.py", "build",
         ROOT_LAYOUT10, "c_b", "test/test_old_sh/test_no00.sh"),
        (LAYOUT10, "test_unit_250408/test_layout160.py", "package",
         ROOT_LAYOUT10, "b_p", "test/test_old_sh/test_no00.sh"),

        # (LAYOUT10, "test_unit_250408/test_layout182.py", "",
        #  ROOT_LAYOUT10, "_c", "test/test_old_sh/test_no182.sh"),
        # (LAYOUT10, "test_unit_250408/test_layout183.py", "",
        #  ROOT_LAYOUT10, "c_b", "test/test_old_sh/test_no183.sh"),
        # (LAYOUT10, "test_unit_250408/test_layout184.py", "",
        #  ROOT_LAYOUT10, "b_p", "test/test_old_sh/test_no184.sh"),

        # (LAYOUT10, "test_unit_250408/test_layout188.py", "",
        #  ROOT_LAYOUT10, "c_b", "test/test_old_sh/test_no00.sh"),
        # (LAYOUT10, "test_unit_250408/test_layout190.py", "",
        #  ROOT_LAYOUT10, "b_p", "test/test_old_sh/test_no00.sh"),
        # (LAYOUT10, "test_unit_250408/test_layout192.py", "",
        #  ROOT_LAYOUT10, "p_u", "test/test_old_sh/test_no00.sh"),

        # (LAYOUT10, "test_unit_250408/test_layout194.py", "",
        #  ROOT_LAYOUT10, "c_b", "test/test_old_sh/test_no00.sh"),
        # (LAYOUT10, "test_unit_250408/test_layout196.py", "",
        #  ROOT_LAYOUT10, "b_p", "test/test_old_sh/test_no00.sh"),
        # (LAYOUT10, "test_unit_250408/test_layout198.py", "",
        #  ROOT_LAYOUT10, "p_u", "test/test_old_sh/test_no00.sh"),

        # (LAYOUT10, "test_unit_250408/test_layout200.py", "",
        #  ROOT_LAYOUT10, "c_b", "test/test_old_sh/test_no00.sh"),
        # (LAYOUT10, "test_unit_250408/test_layout202.py", "",
        #  ROOT_LAYOUT10, "b_p", "test/test_old_sh/test_no00.sh"),
        # (LAYOUT10, "test_unit_250408/test_layout204.py", "",
        #  ROOT_LAYOUT10, "p_u", "test/test_old_sh/test_no00.sh"),

        # (LAYOUT10, "test_unit_250408/test_layout206.py", "",
        #  ROOT_LAYOUT10, "_c", "test/test_old_sh/test_no15.sh"),
    ]
)
def test_skip_with_metadata(
        monkeypatch, capfd, setup, tamper_layout, skip, layout, tag, sh_script):
    print("\nテスト : サプライチェーン実行")
    print(os.getcwd())
    # code前で改ざん
    if tag == "_c":
        print("code前で改ざん")
        tamper_with_layout(tamper_layout)
        execute_sh(sh_script)

    if skip == "code":
        print("\n", skip, "のStepをスキップしました")
        pass
    else:
        # Step code
        monkeypatch.setattr(sys, "argv",
                            ["functionary.py", "--step-name", "code",
                             "--layout", layout, "--verification-keys", OWNER,
                             "--signing-key", CODE_KEY, "--link-dir", LINK_DIR,
                             "--metadata-directory", LINK_DIR,
                             "--use-dsse"
                             ])
        print("実行引数 (Step code) ", sys.argv, "\n")

        with pytest.raises(SystemExit) as e:
            functionary.main()
        assert e.value.code == 0
        print()

    # code-build間で改ざん
    if tag == "c_b":
        print("code-build間で改ざん")
        tamper_with_layout(tamper_layout)
        execute_sh(sh_script)

    if skip == "build":
        print("\n", skip, "のStepをスキップしました")
        pass
    else:
        # Step build
        monkeypatch.setattr(sys, "argv",
                            ["functionary.py", "--step-name", "build",
                             "--layout", layout, "--verification-keys", OWNER,
                             "--signing-key", BUILD_KEY, "--link-dir", LINK_DIR,
                             "--metadata-directory", LINK_DIR,
                             "--use-dsse"
                             ])
        print("実行引数 (Step build) ", sys.argv, "\n")

        with pytest.raises(SystemExit) as e:
            functionary.main()
        assert e.value.code == 0

        print()

    # build-package間で改ざん
    if tag == "b_p":
        print("build-package間で改ざん")
        tamper_with_layout(tamper_layout)
        execute_sh(sh_script)

    if skip == "package":
        print("\n", skip, "のStepをスキップしました")
        pass
    else:
        # Step package
        monkeypatch.setattr(sys, "argv",
                            ["functionary.py", "--step-name", "package",
                             "--layout", layout, "--verification-keys", OWNER,
                             "--signing-key", PACK_KEY, "--link-dir", LINK_DIR,
                             "--metadata-directory", LINK_DIR,
                             "--use-dsse"
                             ])
        print("実行引数 (Step package) ", sys.argv, "\n")

        with pytest.raises(SystemExit) as e:
            functionary.main()
        assert e.value.code == 0

        print()

    # package-untar間で改ざん
    if tag == "p_u":
        print("package-untar間で改ざん")
        tamper_with_layout(tamper_layout)
        execute_sh(sh_script)

    # Inspection untar
    monkeypatch.setattr(sys, "argv",
                        ["functionary.py", "--step-name", "untar",
                         "--layout", layout, "--verification-keys", OWNER,
                         "--inspect", "--link-dir", LINK_DIR,
                         "--metadata-directory", LINK_DIR,
                         "--use-dsse"
                         ])
    print("実行引数 (Inspection untar) ", sys.argv, "\n")

    with pytest.raises(SystemExit) as e:
        functionary.main()
    assert e.value.code == 0

    # out, err = capfd.readouterr()
    # print(out)
    # print("XXXX")
    # print(err)

    reset_run()
