"""
実行ディレクトリ: demo2/develop
実行コマンド: python3 ../step_code2.py
5/30一次完了
"""

from shutil import copyfile, copytree, rmtree
from in_toto.models.metadata import Metadata, Envelope
from securesystemslib import interface
from in_toto import verifylib
from in_toto.runlib import in_toto_match_products

import os
import sys
import shlex
import glob
import subprocess
import in_toto.rulelib
import in_toto.models.link
from in_toto.exceptions import SignatureVerificationError
from in_toto.models.link import UNFINISHED_FILENAME_FORMAT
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
  for step in layout.steps:
    if step.name == "code":
      code_step = step
      materials_rules = code_step.expected_materials
      print("materials_rules", materials_rules, type(materials_rules))
      
      #materials/productsのルールの記載がなければStepを実行しない
      if not step.expected_materials and not step.expected_products:
        print("Existing Link metadata")
        break
      
      #Code stepのLink metadata作成開始
      execute_code_start()

      verifylib.RULE_TRACE["trace"] =[]

      #仮で作成したLink metadataを取得
      keyid = str(step.pubkeys[0])
      unfinished_fn = UNFINISHED_FILENAME_FORMAT.format(
        step_name=step.name, keyid=keyid
      )
      print("unfinished_fn: ", unfinished_fn)
      unfinishedlink_dir_path : str = "./"
      unfinished_filepath = os.path.join(unfinishedlink_dir_path, unfinished_fn)
      print("unfinished_filepath; ", unfinished_filepath)
      try:
        unfinished_link = Metadata.load(unfinished_filepath)
        unfinished_data = unfinished_link.get_payload()
        print("unfinished_data: ",type(unfinished_data) , unfinished_data)
      except IOError as e:
        print(e)

      for rule in materials_rules:
        #アーティファクトルール毎に値を設定
        rule_data = in_toto.rulelib.unpack_rule(rule)
        print("rule_data: ", type(rule_data), rule_data)
        
        unfinished_link_dict = {}
        consumed = set()

        pattern = rule_data["pattern"]
        unfinished_link_dict[step.name] = unfinished_data
        artifacts = getattr(unfinished_link_dict[step.name], "materials")
        artifacts_queue = set(artifacts.keys())
        # print("pattern: ", pattern)
        # print("artifacts: ", artifacts)
        # print("unfinished_link_dict", unfinished_link_dict)

        #アーティファクトルールがMATCHルールの場合
        #MATCHルールが紐づくLink metadataを取得
        if rule_data["rule_type"] == "match":
          print("match")
          
          #MATCHルールに記載されたStep名をLink metadataのロード
          match_step_name = rule_data["dest_name"]
          for artifact_step in layout.steps:
            if artifact_step.name == match_step_name:
              print("artifacts_step", artifact_step)
              for authorized_keyid in artifact_step.pubkeys:
                filename = in_toto.models.link.FILENAME_FORMAT.format(
                  step_name=match_step_name, keyid=authorized_keyid
                )
                link_dir_path : str = "link_metadata/"
                filepath = os.path.join(link_dir_path, filename)

                try:
                  linkmetadata = Metadata.load(filepath)
                  artifact_link = linkmetadata.get_payload()
                  print("artifact_link: ", type(artifact_link), artifact_link)
                  steps_metadata = {}
                  links_per_step = {}
                  links_per_step[authorized_keyid] = artifact_link
                  steps_metadata[artifact_step.name] = links_per_step #{<step名> : {keyid : <linkオブジェクト>}}
                  print("steps_metadata: ", type(steps_metadata), steps_metadata)

                except IOError:
                  pass
                      
                #Link metadataの署名検証
                authorized_key = layout.keys.get(authorized_keyid)
                print("authorized_key: ", type(authorized_key), authorized_key)
                
                try:
                  linkmetadata.verify_signature(authorized_key)
                  print("link verify")

                except SignatureVerificationError:
                  print(
                    "Skipping link. Broken link signature with keyid '%s'"
                    " for step '%s'",
                    authorized_keyid,
                    artifact_step.name,
                  )
                  continue

                except KeyExpirationError as e:
                  print("Skipping link. %s", e)
                  continue
              
              #もしそのLink metadataがLayout上でmaterials/productsの記載あればcommandとmaterials/products検証を行う
              if not artifact_step.expected_materials and not artifact_step.expected_products:
                print("None")
                pass
              else:
                #command検証
                expected_command = artifact_step.expected_command
                command = linkmetadata.command
                verifylib.verify_command_alignment(command, expected_command)

                #materials/productsの検証
                name_link_dict = {} # { <step名> : <link dictオブジェクト> }の形にする
                for step_name, key_link_dict in steps_metadata.items():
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
              
              print("sigiente")
              
              #作成中のLink metadataとの検証のための形にセット
              name_link_dict = {} # { <step名> : <link dictオブジェクト> }の形にする
              name_link_dict[artifact_step.name] = artifact_link #アーティファクトルールのLink
              print("name_link_dict", type(name_link_dict), name_link_dict)

              #作成中のLink metadataのmaterialsとmatchルールで指定されたLink metadataのartifacts検証
              verifylib.verify_match_rule(rule_data, artifacts_queue, artifacts, name_link_dict)

        #アーティファクトルールがALLOW, DISALLOW, REQUIREルールの場合
        elif rule_data["rule_type"] == "allow":
          verifylib.verify_allow_rule(pattern, artifacts_queue)
          print("allow")

        elif rule_data["rule_type"] == "disallow":
          verifylib.verify_disallow_rule(pattern, artifacts_queue)
          print("disallow")

        elif rule_data["rule_type"] == "require":
          verifylib.verify_require_rule(pattern, artifacts_queue)
          print("require")        
        
        else:
          pass

        artifacts_queue -= consumed
        print("artifacts_queue", type(artifacts_queue), artifacts_queue)
        print("consumed", type(consumed), consumed)              

        verifylib.RULE_TRACE["trace"].append(
          {"rule": rule, "queue": list(artifacts_queue)}
        )

      #code stepのrunコマンド実行とLink metadata生成完了
      execute_code_stop()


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
  step_code()

if __name__ == '__main__':
  main()