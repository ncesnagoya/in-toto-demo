"""
run_demo12.py
サプライチェーンのデモを実行する
（venv上で実行）
実行ディレクトリ：~/demo2
実行コマンド：
    通常実行：
        python3 run_demo12.py
    リセット：
        python3 run_demo12.py -c

"""
import os
import sys
import shlex
import subprocess
import argparse
from shutil import rmtree, copyfile

NO_PROMPT = False
LAYOUT_PATH = "create_layout10.py"
LAYOUT = "../owner_ecu01/root.layout"
VERIFICATION_KEY = ["../owner_ecu01/ecu01.pub"]


def supply_chain():
    print("\n◎  Layout file作成")
    print(LAYOUT_PATH)
    create_layout(LAYOUT_PATH)

    print("\n◎  サプライチェーンの実行")
    os.chdir("develop_repository")
    print("~/demo2/develop_repository上で実行する: (current dir) ", os.getcwd())

    # Step code
    print("\n◎  Step code")
    code_cmd = ("python ../functionary.py"
                " --step-name code"
                " --layout ../owner_ecu01/root.layout"
                " --verification-keys ../owner_ecu01/ecu01.pub"
                " --signing-key ../functionary_code/code"
                " --link-dir link_metadata"
                " --metadata-directory link_metadata"
                " --use-dsse"
                )
    print(code_cmd, "\n")
    subprocess.run(shlex.split(code_cmd),
                   check=True, capture_output=False, text=True)

    # Step build
    print("\n◎  Step build")
    build_cmd = ("python ../functionary.py"
                 " --step-name build"
                 " --layout ../owner_ecu01/root.layout"
                 " --verification-keys ../owner_ecu01/ecu01.pub"
                 " --signing-key ../functionary_build/build"
                 " --link-dir link_metadata"
                 " --metadata-directory link_metadata"
                 " --use-dsse"
                 )
    print(build_cmd, "\n")
    subprocess.run(shlex.split(build_cmd),
                   check=True, capture_output=False, text=True)

    # Step package
    print("\n◎  Step package")
    package_cmd = ("python ../functionary.py"
                   " --step-name package"
                   " --layout ../owner_ecu01/root.layout"
                   " --verification-keys ../owner_ecu01/ecu01.pub"
                   " --signing-key ../functionary_package/package"
                   " --link-dir link_metadata"
                   " --metadata-directory link_metadata"
                   " --use-dsse"
                   )
    print(package_cmd, "\n")
    subprocess.run(shlex.split(package_cmd),
                   check=True, capture_output=False, text=True)

    # final_product作成
    print("\n◎  final product作成")
    os.chdir("..")
    copyfile("develop_repository/update.tar.gz",
             "final_product/update.tar.gz")
    copyfile("develop_repository/layout_file/root.layout",
             "final_product/root.layout")
    copyfile("develop_repository/link_metadata/package.e5619639.link",
             "final_product/package.e5619639.link")
    copyfile("owner_ecu01/ecu01.pub", "final_product/ecu01.pub")

    os.chdir("final_product")
    print(os.getcwd())
    print("final product : ")
    subprocess.run(["ls", "-R"], check=True, capture_output=False, text=True)

    # Inspection untar
    print("\n◎  Inspection untar")
    untar_cmd = ("python ../functionary.py"
                 " --step-name untar"
                 " --layout ../owner_ecu01/root.layout"
                 " --verification-keys ../owner_ecu01/ecu01.pub"
                 " --inspect"
                 )
    print(untar_cmd, "\n")
    subprocess.run(shlex.split(untar_cmd),
                   check=True, capture_output=False, text=True)

    return "検証完了"


def create_layout(creste_layout_path):
    print("Define supply chain layout (Project owner)")
    os.chdir("owner_ecu01")
    # print(os.getcwd())

    create_layout_cmd = " ".join(["python", creste_layout_path])
    print(create_layout_cmd)
    subprocess.run(shlex.split(create_layout_cmd),
                   check=True, capture_output=False, text=True)
    copyfile("root.layout", "../develop_repository/layout_file/root.layout")
    os.chdir("..")


def prompt_key(prompt):
    if NO_PROMPT:
        print("\n" + prompt)
        return
    inp = False
    while inp != "":
        try:
            inp = input("\n{} -- press any key to continue".format(prompt))
        except Exception:
            pass


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("-n", "--no-prompt", help="No prompt.",
                        action="store_true")
    parser.add_argument("-c", "--clean",
                        help="Remove files created during demo.",
                        action="store_true")
    parser.add_argument("-l", "--layout",
                        help="create layout script")
    args = parser.parse_args()

    if args.layout:
        create_layout(args.layout)
        sys.exit()

    if args.clean:
        # src/update.cの書き換え
        os.chdir("/home/vagrant/demo2/develop_repository")
        reset_updatec_cmd = "bash src/resetscript.sh"
        print(reset_updatec_cmd)
        subprocess.run(shlex.split(reset_updatec_cmd),
                       check=True, capture_output=False, text=True)

        os.chdir("..")
        print(os.getcwd())
        files_to_delete = [
            "owner_ecu01/root.layout",
            "develop_repository/link_metadata/code.210dcc50.link",
            "develop_repository/link_metadata/build.be06db20.link",
            "develop_repository/link_metadata/package.e5619639.link",
            "develop_repository/layout_file/root.layout",
            "develop_repository/update.tar.gz",
            "develop_repository/final_product/ecu01.pub",
            "develop_repository/final_product/root.layout",
            "develop_repository/final_product/update.tar.gz",
            "develop_repository/final_product/link_metadata",
            "develop_repository/final_product/bin",
            "develop_repository/final_product/oss_lib",
            "develop_repository/final_product/untar.link",
            "develop_repository/bin/update.out",
            "develop_repository/obj/update.o",
            "final_product/ecu01.pub",
            "final_product/owner.pub",
            "final_product/package.e5619639.link",
            "final_product/build.be06db20.link",
            "final_product/root.layout",
            "final_product/update.tar.gz",
            "final_product/bin",
            "final_product/oss_lib",
            "final_product/devil",
            ]

        for path in files_to_delete:
            if os.path.isfile(path):
                os.remove(path)
            elif os.path.isdir(path):
                rmtree(path)

        sys.exit(0)

    if args.no_prompt:
        global NO_PROMPT
        NO_PROMPT = True

    print("◎  前処理 (Link metadata 作成 : Step ex_code, Step import)")
    os.chdir("develop_repository")
    # 2024.11.06 in-totov3.0.0に合わせて変更
    precode_cmd = (
                    "in-toto-run"
                    " --step-name ex_code"
                    " --use-dsse"
                    " --signing-key ../functionary_code/code"
                    " --products src/update.c"
                    " --metadata-directory link_metadata/"
                    " --no-command"
                    )
    print(precode_cmd)
    subprocess.run(shlex.split(precode_cmd),
                   capture_output=True, text=True, check=True)
    precode_cmd = (
                    "in-toto-run"
                    " --step-name import"
                    " --use-dsse"
                    " --signing-key ../functionary_import/import"
                    " --materials"
                    " oss_lib/hello/libhello.so oss_lib/version/version.o"
                    " --products"
                    " oss_lib/hello/libhello.so oss_lib/version/version.o"
                    " --metadata-directory link_metadata/"
                    " --no-command"
                    )
    print(precode_cmd)
    subprocess.run(shlex.split(precode_cmd),
                   capture_output=True, text=True, check=True)
    os.chdir("..")

    supply_chain()


if __name__ == '__main__':
    main()
