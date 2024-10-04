"""
run_demo10.py
2024.06.25 nosho

サプライチェーンのデモを実行する
実行ディレクトリ：
    run >> /demo2/develop    python3 ../run_demo10.py
    reset >> /demo2          python3 run_demo10.py -c

<class>

"""
import os
import sys
import shlex
import subprocess
import argparse
from shutil import rmtree, copyfile
from functionary import Functionary

NO_PROMPT = False
layout_path = "create_layout10.py"


# 2024.10.02 nosho キーワード引数をもたせられるように変更
def supply_chain(layout_path):
    # def supply_chain(layout_path, **kwargs):
    print(layout_path)
    create_layout(layout_path)     # 7.26

    # 2024.10.02 nosho **kwargs用の処理追記（Step code前の改ざん）
    # print(kwargs)
    # if "c_layout" in kwargs:
    #     ch_layout = kwargs["c_layout"]
    #     create_layout(ch_layout)

    # elif "c_script" in kwargs:
    #     ch_script = kwargs["c_script"]
    #     subprocess.run(ch_script, timeout=1)

    # codeのStep実行
    # 2024.20.4 nosho 追記 Stepを実行するディレクトリへ移動（demo2/develop/)
    os.chdir("develop")
    step = Functionary(
        name="code",
        priv_key_path="../functionaryA/funcA",
        )
    step.execute_step()
    # 2024.20.4 nosho 追記 最後にdemo2ディレクトリへ戻る
    os.chdir("..")

    # 2024.10.01 nosho Step間を表現するための入力待ち処理を追記
    print("Code Stepが終了、Build Step実行待ち")
    input_prompt()

    # buildのStep実行
    # 2024.20.4 nosho 追記 Stepを実行するディレクトリへ移動（demo2/develop/)
    os.chdir("develop")
    step.set_step(
        name="build",
        priv_key_path="../functionaryB/funcB",
    )
    step.execute_step()
    # 2024.20.4 nosho 追記 最後にdemo2ディレクトリへ戻る
    os.chdir("..")

    # 2024.10.01 nosho Step間を表現するための入力待ち処理を追記
    print("Build Stepが終了、Package Step実行待ち")
    input_prompt()

    # packageのStep実行
    # 2024.20.4 nosho 追記 Stepを実行するディレクトリへ移動（demo2/develop/)
    os.chdir("develop")
    step.set_step(
        name="package",
        priv_key_path="../functionaryC/funcC",
    )
    step.execute_step()
    # 2024.20.4 nosho 追記 最後にdemo2ディレクトリへ戻る
    os.chdir("..")

    # 2024.9.19 print文→sys.exit()に変更
    # return "Step検証完了"
    print("Step検証完了")

    # ★以下final_product作成とinspect検証
    # print("final products作成")
    # copyfile("develop/update.tar.gz", "final_product/update.tar.gz")
    # copyfile("develop/layout_file/root.layout", "final_product/root.layout")
    # copyfile("develop/link_metadata/package.d2c05b6e.link",
    #          "final_product/package.d2c05b6e.link")
    # copyfile("project_owner/owner.pub", "final_product/owner.pub")
    # print("final_products作成完了")

    # print(os.getcwd())

    # print("Final_products検証")
    # step.set_step(
    #     name="untar",
    #     priv_key_path=None,
    #     inspect=True
    # )
    # step.set_layout(
    #     layoutfile_path="final_product/root.layout",
    #     pro_pubkey_path="final_product/owner.pub",
    # )
    # step.set_linkdir(
    #     link_dir_path="final_product"
    # )
    # step.execute_step()

    # print("Inspect検証完了")


# 6.27 nosho classにする必要がないためクラス定義はしない
def create_layout(*val):
    print("Define supply chain layout (Project owner)")
    os.chdir("project_owner")

    py_cmd = "python3"
    create_layout_cmd = ""

    for cmd in val:
        create_layout_cmd = " ".join([py_cmd, cmd])
    print(create_layout_cmd)
    subprocess.call(shlex.split(create_layout_cmd))
    copyfile("root.layout", "../develop/layout_file/root.layout")
    os.chdir("..")  # もとのディレクトリに戻る


def prompt_key(prompt):
    if NO_PROMPT:
        print("\n" + prompt)
        return
    inp = False
    while inp != "":
        try:
            print("while/tryの中")
            inp = input("\n{} -- press any key to continue".format(prompt))
        except Exception:
            pass


def input_prompt():
    layout = False
    while layout != "":
        try:
            layout = input("create_layout_fileのpathを入力: ")
            print(layout)
            if layout:
                create_layout(layout)
                print("root.layoutを書き換えました")
                break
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
        os.chdir("develop")
        reset_updatec_cmd = "bash src/resetscript.sh"
        print(reset_updatec_cmd)
        subprocess.call(shlex.split(reset_updatec_cmd))

        os.chdir("..")
        files_to_delete = [
            "project_owner/root.layout",
            "develop/link_metadata/code.776a00e2.link",
            "develop/link_metadata/build.2f89b927.link",
            "develop/link_metadata/package.d2c05b6e.link",
            "develop/layout_file/root.layout",
            "develop/update.tar.gz",
            "develop/final_product/owner.pub",
            "develop/final_product/root.layout",
            "develop/final_product/update.tar.gz",
            "develop/final_product/link_metadata",
            "develop/final_product/bin",
            "develop/final_product/oss_lib",
            "develop/final_product/untar.link",
            "develop/link_metadata/code.776a00e2.link",
            "develop/bin/update.out",
            "develop/obj/update.o",
            ]

        for path in files_to_delete:
            if os.path.isfile(path):
                os.remove(path)
            elif os.path.isdir(path):
                rmtree(path)

        # 事前codeのLink metadata準備
        """# 10.1 nosho
            prompt_key()でプロンプト上でインプットを求めるように
            要求されており、そこで引っかかってsubprocessのテスト
            が通らなかった。print文へ変更
        """
        # prompt_key("prepare link code")
        print("prepare link code")
        os.chdir("develop")
        precode_cmd = (
                        "in-toto-run"
                        " --verbose"
                        " --use-dsse"
                        " --step-name ex_code"
                        " --key ../functionaryA/funcA"
                        " --products src/update.c"
                        " --metadata-directory link_metadata/"
                        " --no-command"
                        )
        print(precode_cmd)
        subprocess.call(shlex.split(precode_cmd))

        sys.exit(0)
    if args.no_prompt:
        global NO_PROMPT
        NO_PROMPT = True

    supply_chain(layout_path)


if __name__ == '__main__':
    main()
