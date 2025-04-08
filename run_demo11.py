"""
run_demo11.py
2025.01.30 nosho リファクタリング

サプライチェーンのデモを実行する
実行ディレクトリ：
    run >> /demo2/develop_repository    python3 ../run_demo11.py
    reset >> /demo2          python3 run_demo11.py -c

<class>

"""
import os
import sys
import shlex
import subprocess
import argparse
from shutil import rmtree, copyfile
import functionary
# import in_toto_run_step2

NO_PROMPT = False
create_layout_path = "create_layout10.py"
layout_path = "../owner_ecu01/root.layout"
verification_keys = ["../owner_ecu01/ecu01.pub"]


# 2024.10.02 nosho キーワード引数をもたせられるように変更
def supply_chain(create_layout_path, timing=None, **kwargs):
    print(create_layout_path)
    create_layout(create_layout_path)

    # 2024.10.02 nosho **kwargs用の処理追記
    ch_layout = kwargs.get("ch_layout", None)
    ch_script = kwargs.get("ch_script", None)
    # print("ch_layout: ", ch_layout, "ch_script: ", ch_script, "timing", timing)

    # 2024.10.07 nosho timingのデータにより処理を分割
    if timing == "code":
        print("codeのif文の中")
        if ch_layout:
            create_layout(ch_layout)
        if ch_script:
            print(ch_script)
            os.chdir("test")
            script_cmd = ["bash", ch_script]
            subprocess.run(script_cmd, timeout=1)
            os.chdir("..")

    # codeのStep実行
    # ▲2025.02.19 nosho msgの見直し（レビュー記録表_20250218.xlsx L54）
    # ▲print("code Step開始")
    os.chdir("develop_repository")

    # ▲2025.01.30 nosho Functionaryクラス解体
    functionary.execute_step(
        "code",
        layout_path=layout_path,
        verification_keys=verification_keys,
        signing_key="../functionary_code/code",
        link_dir_path="link_metadata",
        metadata_directory="link_metadata",
    )
    # ▲step = Functionary(
    # ▲    name="code",
    # ▲    priv_key_path="../functionary_code/code",
    # ▲    )
    # ▲2025.01.30 nosho リファクタリングに伴いStep実行関数変更
    # ▲step.in_toto_run_step()
    os.chdir("..")

# ▲2025.01.30 nosho l57~156まで実装チェックのため一時的にコメントアウト
    # ▲→解除
    # 2024.10.07 nosho timingのデータにより処理を分割
    if timing == "code_build":
        print("code_buildのif文の中")
        if ch_script:
            print(ch_script)
            os.chdir("test")
            script_cmd = ["bash", ch_script]
            subprocess.run(script_cmd, timeout=1)
            os.chdir("..")
        if ch_layout:
            create_layout(ch_layout)

    # buildのStep実行
    # ▲2025.02.19 nosho msgの見直し（レビュー記録表_20250218.xlsx L54）
    # ▲print("build Step開始")
    os.chdir("develop_repository")

    # 2025.02.19 nosho Functionaryクラス解体
    functionary.execute_step(
        "build",
        layout_path=layout_path,
        verification_keys=verification_keys,
        signing_key="../functionary_build/build",
        link_dir_path="link_metadata",
        metadata_directory="link_metadata",
    )

    # #▲ 2024.10.10 nosho no156のテスト用
    # #▲ step = Functionary(
    # ▲step.set_step(
    # ▲    name="build",
    # ▲    priv_key_path="../functionary_build/build",
    # ▲)
    # #▲ 2025.01.30 nosho リファクタリングに伴いStep実行関数変更
    # ▲step.in_toto_run_step()
    os.chdir("..")

    # 2024.10.07 nosho timingのデータにより処理を分割
    if timing == "build_pack":
        print("build_packのif文の中")
        if ch_layout:
            create_layout(ch_layout)
        if ch_script:
            print(ch_script)
            os.chdir("test")
            script_cmd = ["bash", ch_script]
            subprocess.run(script_cmd, timeout=1)
            os.chdir("..")

    # packageのStep実行
    # ▲2025.02.19 nosho msgの見直し（レビュー記録表_20250218.xlsx L54）
    # ▲print("package Step開始")
    os.chdir("develop_repository")

    # ▲2025.02.19 nosho Functionaryクラス解体
    functionary.execute_step(
        "package",
        layout_path=layout_path,
        verification_keys=verification_keys,
        signing_key="../functionary_package/package",
        link_dir_path="link_metadata",
        metadata_directory="link_metadata",
    )

    # ▲step.set_step(
    # ▲    name="package",
    # ▲    priv_key_path="../functionary_package/package",
    # ▲)
    # #▲ 2025.01.30 nosho リファクタリングに伴いStep実行関数変更
    # ▲step.in_toto_run_step()
    os.chdir("..")

    # 2024.10.07 nosho timingのデータにより処理を分割
    if timing == "pack":
        print("packのif文の中")
        if ch_layout:
            create_layout(ch_layout)
        if ch_script:
            print(ch_script)
            os.chdir("test")
            script_cmd = ["bash", ch_script]
            subprocess.run(script_cmd, timeout=1)
            os.chdir("..")

# ▲2024.12.2 l142~178までリファクタリングの動作確認により一時的にコメントアウト
    # ★以下final_product作成とinspect検証
    print("final products作成")
    copyfile("develop_repository/update.tar.gz",
             "final_product/update.tar.gz")  # test no160でコメントアウト
    # os.makedirs("final_product/devil")    # test no.13用
    # copyfile("develop_repository/update.tar.gz",
    #          "final_product/devil/update.tar.gz")
    # os.makedirs("final_product/bin")    # test no.160用
    # copyfile("develop_repository/bin/update.out",
    #          "final_product/bin/update.out")    # test no.160用
    # copyfile("develop_repository/link_metadata/build.be06db20.link",
    #          "final_product/build.be06db20.link")  # test no.160用
    copyfile("develop_repository/layout_file/root.layout",
             "final_product/root.layout")
    copyfile("develop_repository/link_metadata/package.e5619639.link",
             "final_product/package.e5619639.link")  # test no160でコメントアウト
    copyfile("owner_ecu01/ecu01.pub", "final_product/ecu01.pub")
    print("final products作成完了")

    # print(os.getcwd())

    # print("Final_products検証(Inspection開始)")
    os.chdir("final_product")
    # step.set_step(
    #     name="untar",
    #     priv_key_path=None,
    #     inspect=True
    # )
    # step.set_layout(
    #     layout_path="root.layout",
    #     verification_keys="ecu01.pub",
    # )
    # step.set_linkdir(
    #     link_dir_path="."
    # )

    # 2025.01.30 nosho リファクタリングに伴いStep実行関数変更
    # step.in_toto_run_step()

    # ▲2025.02.19 nosho Functionaryクラス解体
    functionary.execute_step(
        "untar",
        layout_path=layout_path,
        verification_keys=verification_keys,
        # signing_key=None,
        # link_dir_path="link_metadata",
        metadata_directory="link_metadata",
        inspect=True,
    )

    return "検証完了"


def create_layout(*val):
    print("Define supply chain layout (Project owner)")
    os.chdir("owner_ecu01")
    print(os.getcwd())
    py_cmd = "python3"
    create_layout_cmd = ""

    for cmd in val:
        create_layout_cmd = " ".join([py_cmd, cmd])
    print(create_layout_cmd)
    subprocess.call(shlex.split(create_layout_cmd))
    copyfile("root.layout", "../develop_repository/layout_file/root.layout")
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
        os.chdir("/home/vagrant/demo2/develop_repository")
        reset_updatec_cmd = "bash src/resetscript.sh"
        print(reset_updatec_cmd)
        subprocess.call(shlex.split(reset_updatec_cmd))

        os.chdir("..")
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

        # os.chdir("develop_repository")
        sys.exit(0)

    if args.no_prompt:
        global NO_PROMPT
        NO_PROMPT = True

    # 前処理：事前codeのLink metadata準備
    """# 10.1 nosho
        prompt_key()でプロンプト上でインプットを求めるように
        要求されており、そこで引っかかってsubprocessのテスト
        が通らなかった。print文へ変更
    """
    print("prepare link code")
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
    subprocess.call(shlex.split(precode_cmd))
    precode_cmd = (
                    "in-toto-run"
                    " --step-name import"
                    " --use-dsse"
                    " --signing-key ../functionary_import/import"
                    " --materials oss_lib/hello/libhello.so oss_lib/version/version.o"
                    " --products oss_lib/hello/libhello.so oss_lib/version/version.o"
                    " --metadata-directory link_metadata/"
                    " --no-command"
    )
    print(precode_cmd)
    subprocess.call(shlex.split(precode_cmd))
    os.chdir("..")

    supply_chain(
        create_layout_path,
        # "code",
        # ch_layout="test_create_layout142.py",
        # ch_script="test_no131.sh",
        )


if __name__ == '__main__':
    main()
