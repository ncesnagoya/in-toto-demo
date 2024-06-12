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
from in_toto.exceptions import SignatureVerificationError
from in_toto.models.link import UNFINISHED_FILENAME_FORMAT, FILENAME_FORMAT
from securesystemslib.gpg.exceptions import KeyExpirationError
import step_verify

def create_layout():
  prompt_key("Define supply chain layout (Project owner)")
  os.chdir("../project_owner")
  create_layout_cmd = "python3 create_layout9.py"
  print(create_layout_cmd)
  subprocess.call(shlex.split(create_layout_cmd))
  copyfile("root.layout", "../develop/layout_file/root.layout")
  os.chdir("../develop")


def step_build():
  build = "build"

  #Layout fileを取得
  metadata = Metadata.load("../project_owner/root.layout")

  #Layout fileの検証
  link_dir_path = "/home/vagrant/demo2/develop/link_metadata"
  materials_list, products_list, command_list = step_verify.verify_layout(build, metadata)
  
  #Layout fileのbuild step情報を取得
  signing_key = "/home/vagrant/demo2/functionaryB/funcB"
  key = interface.import_privatekey_from_file(signing_key)
  layout = metadata.get_payload()

  #Build stepのLink metadata作成開始
  in_toto.runlib.in_toto_record_start(
    step_name=build, 
    material_list=materials_list, 
    signing_key=key,
    use_dsse=True
  )  

  #materials検証
  if not materials_list:
    print("Stepにmaterialsの記載がない")
    pass
  else:
    result = step_verify.verify_step_materials(build, layout, link_dir_path)
    if result == 0:
      print("materials検証OK")
    else:
      raise step_verify.MaterialsVerificationError(
        result, "materials検証NG"
      )

  #Build stepのrun command実行
  print("run commands")
  step_verify.run_command(command_list)
  # run = command_list
  # print(run)
  # subprocess.call(run, shell=True)

  #build stepのLink metadata生成完了
  in_toto.runlib.in_toto_record_stop(
    step_name=build,
    product_list=products_list,
    signing_key=key,
    metadata_directory=link_dir_path,
    command=command_list,
  )

  #productsの検証
  result =step_verify.verify_step_products(build, layout, link_dir_path)
  # print("result", result)
  if result == 0:
    print("products検証OK")
  else:
    raise step_verify.ProductsVerificationError(
      result, "products検証NG"
    )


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