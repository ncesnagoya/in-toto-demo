"""
実行ディレクトリ: demo2/develop
実行コマンド: python3 ../step_build2.py

"""

from shutil import copyfile, copytree, rmtree
from in_toto.models.metadata import Metadata
from securesystemslib import interface

import os
import shlex
import subprocess
import in_toto.rulelib
import in_toto.runlib
import in_toto.models.link
import step_verify

#6.18 nosho global変数で定義
CREATE_LAYOUT_CMD = "python3 create_layout9.py"
STEPS_VERIFICATION = "build"
ROOT_LAYOUT = "../project_owner/root.layout"
LINK_DIR_PATH = "/home/vagrant/demo2/develop/link_metadata"
SIGNING_KEY = "/home/vagrant/demo2/functionaryB/funcB"


def create_layout():
  prompt_key("Define supply chain layout (Project owner)")
  os.chdir("../project_owner")
  # CREATE_LAYOUT_CMD = "python3 create_layout9.py"
  print(CREATE_LAYOUT_CMD)
  subprocess.call(shlex.split(CREATE_LAYOUT_CMD))
  copyfile("root.layout", "../develop/layout_file/root.layout")
  os.chdir("../develop")


def step_build():
  #Layout fileを取得
  metadata = Metadata.load(ROOT_LAYOUT)

  #Layout fileの検証
  materials_list, products_list, command_list = step_verify.verify_layout(STEPS_VERIFICATION, metadata)
  
  #Build stepのLink metadata作成開始
  key = interface.import_privatekey_from_file(SIGNING_KEY)
  in_toto.runlib.in_toto_record_start(
    step_name=STEPS_VERIFICATION, 
    material_list=materials_list, 
    signing_key=key,
    use_dsse=True
  )  

  #materials検証
  layout = metadata.get_payload()  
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

  #Build stepのrun command実行
  print("run commands")
  step_verify.run_command(command_list)

  #build stepのLink metadata生成完了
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


def execute_build_start():
  print("Start generate Link metadata.")
  #Step Build
  prompt_key("Build (functionaryB)")
  os.chdir("../develop")
  build_start_cmd = ("in-toto-record"
                     " start"
                     " --verbose"
                     " --use-dsse"
                     " --step-name build"
                     " --key ../functionaryB/funcB"
                     " --materials src/update.c oss_lib/version/version.o makefile"
                    )
  print(build_start_cmd)
  subprocess.call(shlex.split(build_start_cmd))

def execute_build_stop():
  print("Generate Link metadata and run commands.")
  build_stop_cmd = ("in-toto-record"
                    " stop"
                    " --verbose"
                    " --use-dsse"
                    " --step-name build" 
                    " --key ../functionaryB/funcB"
                    " --products bin/update.out"                    
                    " --metadata-directory link_metadata/"
                    " -- make"            
                    )
  print(build_stop_cmd)
  subprocess.call(shlex.split(build_stop_cmd))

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
  step_build()

if __name__ == '__main__':
  main()