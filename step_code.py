"""
実行ディレクトリ: demo2/develop
実行コマンド: python3 ../step_code.py
ファイルパスを記述している箇所: l29, 34, 101, 181, 182
"""

from shutil import copyfile, copytree, rmtree
from in_toto.models.metadata import Metadata, Envelope
from securesystemslib import interface
from in_toto import verifylib
from in_toto.runlib import in_toto_match_products

import os
import sys
import shlex
import subprocess
import in_toto.rulelib
import in_toto.models.link
from in_toto.exceptions import (
    BadReturnValueError,
    LayoutExpiredError,
    RuleVerificationError,
    SignatureVerificationError,
    ThresholdVerificationError,
)
from securesystemslib.gpg.exceptions import KeyExpirationError

def create_layout():
  prompt_key("Define supply chain layout (Project owner)")
  os.chdir("../project_owner")
  create_layout_cmd = "python3 create_layout9.py"
  print(create_layout_cmd)
  subprocess.call(shlex.split(create_layout_cmd))
  copyfile("root.layout", "../develop/layout_file/root.layout")
  os.chdir("../develop")


def step_code():
  #Layout file作成  
  create_layout()

  #Layout fileを取得
  metadata = Metadata.load("../project_owner/root.layout")
  print("metadata: ", type(metadata), metadata) 
  layout_key_dict = {}
  layout_key_dict.update(
    interface.import_publickeys_from_file(
      ["../project_owner/owner.pub"]             #鍵のfile pathはlist型でないといけない
    )
  )

  #Layout fileの検証(署名, 有効期限)  
  verifylib.verify_metadata_signatures(metadata, layout_key_dict)
  layout = metadata.get_payload()
  # print("layout.steps: ", type(layout.steps), layout.steps) 
  verifylib.verify_layout_expiration(layout)

  #Code Stepのexpected_materialsのルール情報を取得
  all_layout_steps = []
  for step in layout.steps:
    if step.name == "code":
      code_step = step
      materials_rules = code_step.expected_materials
      print("materials_rules", materials_rules, type(materials_rules))

      #ルールごとに値を設定する
      for rule in materials_rules:
        rule_data = in_toto.rulelib.unpack_rule(rule)
        print("rule_data: ", type(rule_data), rule_data) 

        links_per_step = {}
        step_metadata = {}
        main_keyid = {}
        verified_key_link_dict = {}
        verified_steps_metadata = {}

        #★match以外の場合の処理も作成しないといけない
        #artifactsに紐づく正しいLink metadataをロードする(Link metadataのpath: link_metadata/)
        if rule_data["rule_type"] == "match":
          match_step_name = rule_data["dest_name"]
          for artifact_step in layout.steps:
            all_layout_steps.append(artifact_step.name)
            if artifact_step.name == match_step_name:
              step_keyid = artifact_step.pubkeys[0]
              # print("match_step_name", type(match_step_name), match_step_name)
          print("all_layout_steps: ", all_layout_steps)

          #funcAのkeyidと同じ鍵をLayout fileから抽出して、その鍵を認証鍵とする
          for main_keyid, main_keyval in layout.keys.items():
            # print("step_keyid", type(step_keyid), step_keyid) #str
            # print("main_keyid", type(main_keyid), main_keyid) #str
            # print(main_keyid == keyid_funcA)
            if main_keyid == step_keyid:
              authorized_keyid = main_keyid
              authorized_key = main_keyval
              # print("authorized_keyid", type(authorized_keyid), authorized_keyid)
              break

          else:
            print("Layout file does not have specified key")
            break

          #Step名とauthorized_keyidに紐づくLink metadataをロード
          filename = in_toto.models.link.FILENAME_FORMAT.format(
            step_name=match_step_name, keyid=authorized_keyid
          )
          link_dir_path : str = "link_metadata/"
          filepath = os.path.join(link_dir_path, filename)
          print("filepath", type(filepath), filepath) 

          try: #error check ok
            link_metadata = Metadata.load(filepath)
            links_per_step[authorized_keyid] = link_metadata
            step_metadata[rule_data["dest_name"]] = links_per_step
            # print("links_per_step", type(links_per_step), links_per_step)
            # print("links_per_step[authorized_keyid]", type(links_per_step[authorized_keyid]), links_per_step[authorized_keyid])
            print("steps_metadata", type(step_metadata), step_metadata)
          
          except OSError as e:
            print(e)
            
          #★threshold分のLink metadataチェックは省いている（参照：def load_links_for_layout）
          # print("links_per_step", type(links_per_step), links_per_step) 
          
          #Link metadataの署名検証
          try:
            link_metadata.verify_signature(authorized_key)        
            # key_funcB = interface.import_rsa_publickey_from_file("functionaryB/funcB.pub")
            # link_metadata.verify_signature(key_funcB) #test用 error1と表示 

          except SignatureVerificationError as e:
            print("SignatureVerificationError")
            print(e)
            continue

          except KeyExpirationError as e:
            print("KeyExpirationError")  
            print(e)
            continue
            
          #materials/products両方の項目にアーティファクトルールの記述がない場合はハッシュ検証に移る
          link_payload = link_metadata.get_payload() #オブジェクトをLink型に
          verified_key_link_dict[authorized_keyid] = link_payload
          verified_steps_metadata[rule_data["dest_name"]] = verified_key_link_dict
          # link metadata情報：verified_steps_metadata　= {step名: {keyid: {stepの内容}}
          print("verified_steps_metadata", type(verified_steps_metadata), verified_steps_metadata)

          #commandの検証(ロードしたLinkのcommandとLayout fileの対象Stepのexpected_commandを比較)
          for artifact_step in layout.steps:
            if artifact_step.expected_materials == None and artifact_step.expected_products == None:
              print("Existing Link metadata")
              break
            else:
              if artifact_step.name == rule_data["dest_name"]:
                expected_command = artifact_step.expected_command
                command = link_payload.command
                verifylib.verify_command_alignment(command, expected_command)

                #materials/productsの検証
                name_link_dict = {} # { <step名> : <link dictオブジェクト> }の形にする
                for step_name, key_link_dict in verified_steps_metadata.items():
                  name_link_dict[step_name] = list(key_link_dict.values())[0]
                print("name_link_dict", type(name_link_dict), name_link_dict)

                verifylib.verify_item_rules(
                  artifact_step.name, "materials", artifact_step.expected_materials, name_link_dict
                )
                print("pass1_materials")
                verifylib.verify_item_rules(
                  artifact_step.name, "products", artifact_step.expected_products, name_link_dict
                )
                print("pass2_products")              
              else:
                pass
          else:
            pass

          print("check完")
                   
          #artifactsとそのLink metadataのproductsのハッシュを比較
          file_path = rule_data["pattern"]
          # dir_path = "develop/"
          # paths = [dir_path + file_path]
          paths =[file_path]
          print(paths)
          only_products, not_in_products, differ = in_toto.runlib.in_toto_match_products(
            link_payload, paths,
          )
          print("only_products: ", type(only_products), only_products)
          print("not_in_products: ", type(not_in_products), not_in_products)
          print("differ: ", type(differ), differ)

          if only_products or not_in_products or differ:
            print("Local artifacts don't match products in passed link.")
            for name in only_products:
              print(f"Only in products: {name}")

            for name in not_in_products:
              print(f"Not in products: {name}")

            for name in differ:
              print(f"Hashes differ: {name}")
            
            sys.exit(1)

          else:
            print("Local artifacts match products in passed link.")
            # sys.exit(0)
            execute_code()


          #Link metadata生成とコマンド実行へ

def execute_code():
  print("Generate Link metadata and run commands.")
  #Step Code
  prompt_key("Modify source code (functionaryA)")
  os.chdir("../develop")
  modify_code_start_cmd = ("in-toto-record"
                    " start"
                    " --verbose"
                    " --use-dsse"
                    " --step-name code" #change modify_code → code
                    " --materials src/update.c" #insert
                    " --key ../functionaryA/funcA")
  print(modify_code_start_cmd)
  subprocess.call(shlex.split(modify_code_start_cmd))

  modify_code = "bash src/updatescript.sh"
  print(modify_code)
  subprocess.call(modify_code, shell=True)

  modify_code_stop_cmd = ("in-toto-record"
                    " stop"
                    " --verbose"
                    " --use-dsse"
                    " --step-name code" #change modify_code → code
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
  step_code()

if __name__ == '__main__':
  main()