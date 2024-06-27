"""
functionary.py
2024.06.24 nosho

Stepを実行するためのクラス
（実行時のカレントディレクトリ: demo2/）
<class>
    Functionary
    Client(未：必要であれば作成)
"""
from in_toto.models.metadata import Metadata
from securesystemslib import interface
from in_toto import verifylib
import step_verify
import in_toto.runlib
import os
# import shlex
# import subprocess
# from shutil import copyfile


class Functionary():
    """
    StepでFunctionaryが実行する処理

    <Arguments>
    step_name: 実行するStep名
    layoutfile_path: Layout fileのパス
    link_dir_path: link metadataのファイルパス
    _func_privkey_path: Link metadataに署名するためのFunctionaryの鍵のファイルパス
    pro_pubkey_path: Project ownerの署名検証鍵のファイルパス

    <Return>

    <Exception>


    """
    # 6.26 nosho クラス変数定義 基本的にはdemo2からのpath
    _step_name = ""
    _layoutfile_path = "../project_owner/root.layout"    # demo2/developからのpath
    _link_dir_path = "link_metadata"                # demo2/developからのpath
    _func_privkey_path = ""                         # demo2/developからのpath
    _pro_pubkey_path = "../project_owner/owner.pub"  # demo2/developからのpath

    def __init__(self, name, priv_key_path):
        self._step_name = name
        self._func_privkey_path = priv_key_path

    def set_step(self, name, priv_key_path):
        self._step_name = name
        self._func_privkey_path = priv_key_path

    def set_layout(self, layoutfile_path, pro_pubkey_path):
        self._layoutfile_path = layoutfile_path
        self._pro_pubkey_path = pro_pubkey_path

    def set_linkdir(self, link_dir_path):
        self._link_dir_path = link_dir_path

    def execute_step(self):
        # Stepを実行するディレクトリへ移動（demo2/develop/)
        os.chdir("develop")

        # Layout fileを取得(シーケンス図2.1)
        metadata = Metadata.load(self._layoutfile_path)

        # Layout fileの検証(シーケンス図2.2)
        # Layout fileの署名検証に必要な公開鍵を取得
        # 6.21 nosho Layout file検証の関数を使わないように変更
        layout_key_dict = {}
        layout_key_dict.update(
          interface.import_publickeys_from_file(
            [self._pro_pubkey_path]   # pubは変数で受け取れるように
            # 鍵のfile pathはlist型
          )
        )
        # Layout fileの検証(署名, 有効期限)
        verifylib.verify_metadata_signatures(metadata, layout_key_dict)
        layout = metadata.get_payload()
        verifylib.verify_layout_expiration(layout)

        # 対象Stepのartifacts, command情報を取得する(シーケンス図2.3)
        # 6.21 nosho Step情報を取得する関数に変更
        # 6.27 nosho 関数処理の変更に伴う変更
        materials_list = step_verify.get_step_data(
            self._step_name,
            layout,
            "materials"
            )
        # materials_list = ml
        # products_list = pl
        # command_list = cl   # lintで文字数が多いと怒られたため短い変数用意

        # Code stepのLink metadata作成開始(シーケンス図2.4)
        key = interface.import_privatekey_from_file(self._func_privkey_path)
        in_toto.runlib.in_toto_record_start(
          step_name=self._step_name,
          material_list=materials_list,
          signing_key=key,
          use_dsse=True,
        )

        # materials検証
        # layout = metadata.get_payload()  なし
        # 6.24 nosho
        # materials情報がない場合はmaterials検証を行わないようにする処理はverify_step_materials内に記載
        # if materials_list:
        step_verify.verify_step_materials(
            self._step_name,
            layout,
            self._link_dir_path
        )
        # else:
        #   print("Stepにmaterialsの記載がない")

        # 6.27 nosho 関数処理の変更に伴う追記
        command_list = step_verify.get_step_data(
            self._step_name,
            layout,
            "command"
        )

        # Code stepのrun command実行
        print("run commands")
        step_verify.run_command(command_list)

        # 6.27 nosho 関数処理の変更に伴う追記
        products_list = step_verify.get_step_data(
            self._step_name,
            layout,
            "products"
        )

        # code stepのLink metadata生成完了
        in_toto.runlib.in_toto_record_stop(
          step_name=self._step_name,
          product_list=products_list,
          signing_key=key,
          metadata_directory=self._link_dir_path,
          command=command_list,
        )

        # productsの検証
        step_verify.verify_step_products(
            self._step_name,
            layout,
            self._link_dir_path
        )

        os.chdir("..")  # 最後にdemo2ディレクトリへ戻る

# 6.27 nosho classにする必要がなかったため、layout fileの作成関数はrun_demoXX.pyへ記述
# class ProjectOwner():
#     """
#     layout fileを作成するためのクラス

#     <Arguments>
#     py_cmd: pythonの実行コマンド
#     layout_cmd: layout fileが作成できるコマンド
#     create_layout_cmd: layout fileの作成を実行するコマンド

#     """
#     py_cmd = "python3"
#     # layout_cmd = ""
#     create_layout_cmd = ""

#     def __init__(self, layout_cmd):
#         # self.layout_cmd = layout_cmd
#         self.create_layout_cmd = " ".join([self.py_cmd, layout_cmd])

#     def create_layout(self):
#         print("Define supply chain layout (Project owner)")
#         # self.prompt_key("Define supply chain layout (Project owner)")
#         # pronpt_key()を使う必要がないか？
#         os.chdir("project_owner")
#         # create_layout_cmd = "python3 create_layout9.py"
#         print(self.create_layout_cmd)
#         subprocess.call(shlex.split(self.create_layout_cmd))
#         copyfile("root.layout", "../develop/layout_file/root.layout")
#         os.chdir("..")  # もとのディレクトリに戻る

#     def prompt_key(self, prompt):
#         NO_PROMPT = False
#         if NO_PROMPT:
#             print("\n" + prompt)
#             return
#         inp = False
#         while inp != "":
#             try:
#               inp = input("\n{} -- press any key to continue".format(prompt))
#             except Exception:
#                 pass
