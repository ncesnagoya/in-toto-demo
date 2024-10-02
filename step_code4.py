"""
実行ディレクトリ: demo2/develop
実行コマンド: python3 ../step_code4.py

"""

from shutil import copyfile, copytree, rmtree
from in_toto.models.metadata import Metadata
from securesystemslib import interface
from in_toto import verifylib

import os
import shlex
import subprocess
import in_toto.rulelib
import in_toto.runlib
import in_toto.models.link
import step_verify

#6.18 nosho global変数で定義
CREATE_LAYOUT_CMD = "python3 create_layout9.py"
STEPS_VERIFICATION = "code" #CODE
ROOT_LAYOUT = "/home/vagrant/demo2/project_owner/root.layout" #6.19 nosho 相対パスから絶対パスに変更
LINK_DIR_PATH = "/home/vagrant/demo2/develop/link_metadata"
SIGNING_KEY = "/home/vagrant/demo2/functionaryA/funcA"


def create_layout():
  prompt_key("Define supply chain layout (Project owner)")
  os.chdir("../project_owner")
  # create_layout_cmd = "python3 create_layout9.py"
  print(CREATE_LAYOUT_CMD)
  subprocess.call(shlex.split(CREATE_LAYOUT_CMD))
  copyfile("root.layout", "../develop/layout_file/root.layout")
  os.chdir("../develop")

#classを作ってオーバーライドさせる、クラスの初期化時に
def step_code():
  #Layout fileを取得(シーケンス図2.1)
  metadata = Metadata.load(ROOT_LAYOUT) #METADATAをLAYOUT_MATADATAに？


  #Layout fileの検証(シーケンス図2.2)
    #Layout fileの署名検証に必要な公開鍵を取得 
    #6.21 nosho Layout file検証の関数を使わないように変更
  layout_key_dict = {}
  layout_key_dict.update(
    interface.import_publickeys_from_file(
      ["../project_owner/owner.pub"]             #鍵のfile pathはlist型
    )
  )
    #Layout fileの検証(署名, 有効期限)  
  verifylib.verify_metadata_signatures(metadata, layout_key_dict)
  layout = metadata.get_payload()
  verifylib.verify_layout_expiration(layout)


  #対象Stepのartifacts, command情報を取得する(シーケンス図2.3)
  #6.21 nosho Step情報を取得する関数に変更
  materials_list, products_list, command_list = step_verify.get_info_Step(STEPS_VERIFICATION, layout)


  #Code stepのLink metadata作成開始(シーケンス図2.4)
  key = interface.import_privatekey_from_file(SIGNING_KEY)  
  in_toto.runlib.in_toto_record_start(
    step_name=STEPS_VERIFICATION, 
    material_list=materials_list, 
    signing_key=key,
    use_dsse=True,
  )

  #materials検証
  #layout = metadata.get_payload()  なし
  if materials_list:
    step_verify.verify_step_materials(STEPS_VERIFICATION, layout, LINK_DIR_PATH)
    
    """6.12 nosho 不要とのこと
    # if result == 0:
    #   print("materials検証OK")
    # else:
    #   raise step_verify.MaterialsVerificationError(
    #     result, "materials検証NG"
    #   )
    """
  else:
    print("Stepにmaterialsの記載がない")    

  #Code stepのrun command実行
  print("run commands")
  step_verify.run_command(command_list)

  #code stepのLink metadata生成完了
  in_toto.runlib.in_toto_record_stop(
    step_name=STEPS_VERIFICATION,
    product_list=products_list,
    signing_key=key,
    metadata_directory=LINK_DIR_PATH,
    command=command_list,
  )

  #productsの検証
  step_verify.verify_step_products(STEPS_VERIFICATION, layout, LINK_DIR_PATH)
  """6.12 nosho 不要とのこと
  if result == 0:
    print("products検証OK")
  else:
    raise step_verify.ProductsVerificationError(
      result, "products検証NG"
    )
  """
    

def execute_code_start():
  print("Start generate Link metadata.")
  #Step Code
  prompt_key("Modify source code (functionaryA)")
  os.chdir("../develop")
  modify_code_start_cmd = ("in-toto-record"
                    " start"
                    " --verbose"
                    " --use-dsse"
                    " --step-name code" 
                    " --materials src/update.c" 
                    " --key ../functionaryA/funcA")
  print(modify_code_start_cmd)
  subprocess.call(shlex.split(modify_code_start_cmd))

def execute_code_stop():
  print("Generate Link metadata and run commands.")
  modify_code = "bash src/updatescript.sh"
  print(modify_code)
  subprocess.call(modify_code, shell=True)

  modify_code_stop_cmd = ("in-toto-record"
                    " stop"
                    " --verbose"
                    " --use-dsse"
                    " --step-name code" 
                    " --key ../functionaryA/funcA"
                    " --products src/update.c"
                    " --metadata-directory link_metadata/")
  print(modify_code_stop_cmd)
  subprocess.call(shlex.split(modify_code_stop_cmd))

NO_PROMPT = False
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
  create_layout()
  step_code()

if __name__ == '__main__':
  main()