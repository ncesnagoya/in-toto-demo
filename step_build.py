"""
実行ディレクトリ: demo2/develop
実行コマンド: python3 ../step_build.py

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
from in_toto.models.link import UNFINISHED_FILENAME_FORMAT, FILENAME_FORMAT
from securesystemslib.gpg.exceptions import KeyExpirationError

def create_layout():
  prompt_key("Define supply chain layout (Project owner)")
  os.chdir("../project_owner")
  create_layout_cmd = "python3 create_layout9.py"
  print(create_layout_cmd)
  subprocess.call(shlex.split(create_layout_cmd))
  copyfile("root.layout", "../develop/layout_file/root.layout")
  os.chdir("../develop")


def step_build():
#   #Layout file作成  
  # create_layout()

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
  up_to_steps = []
  up_to_steps_dict = {}
  for step in layout.steps:
    up_to_steps.append(step.name)
    up_to_steps_dict[step.name] = step
    print("up_to_steps: ", type(up_to_steps), up_to_steps)

    if step.name == "build":
      build_step = step
      materials_rules = build_step.expected_materials
      print("materials_rules", materials_rules, type(materials_rules))
      
      #materials/productsのルールの記載がなければStepを実行しない
      if not step.expected_materials and not step.expected_products:
        print("Existing Link metadata")
        break
      
      #Code stepのLink metadata作成開始
      execute_build_start()

      verifylib.RULE_TRACE["trace"] =[]

      #仮で作成したLink metadataを取得（in-toto-run, in-toto-recordで処理を分ける）  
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
      except IOError as e:
        print("record", e)

        unfinished_fn = FILENAME_FORMAT.format(
          step_name=step.name, keyid=keyid
        )
        print("unfinished_fn: ", unfinished_fn)
        unfinishedlink_dir_path : str = "link_metadata/"
        unfinished_filepath = os.path.join(unfinishedlink_dir_path, unfinished_fn)
        print("unfinished_filepath; ", unfinished_filepath)
        try:
          unfinished_link = Metadata.load(unfinished_filepath)
        except IOError as e:
          print("run", e) #★Errorは出るけど処理が止まらない

      unfinished_data = unfinished_link.get_payload()
      print("unfinished_data: ",type(unfinished_data) , unfinished_data)      


      # Layout fileのStepがCodeStep以前に存在する
      for up_to_step in up_to_steps:
        print("up_to_step; ", up_to_step)

        #Code step 以前のすべてのLink metadataをロード
        artifact_step = up_to_steps_dict[up_to_step]
        # print("??", artifact_step)
        authorized_keyid = str(artifact_step.pubkeys[0])
        # print("authorized_keyid", authorized_keyid)
        filename = in_toto.models.link.FILENAME_FORMAT.format(
          step_name=up_to_step, keyid=authorized_keyid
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
          # print("steps_metadata: ", type(steps_metadata), steps_metadata)

        except IOError:
          print(up_to_step, "link metadata dose not exist.") #★表示は出るが、処理が終わらない
          break

        if up_to_step == "build" :
          print("skip", up_to_step)
          pass      

        else:
          #Link metadataの署名検証
          print("Linkの署名検証")
          authorized_key = layout.keys.get(authorized_keyid)
          # print("authorized_key: ", type(authorized_key), authorized_key)
          
          try:
            linkmetadata.verify_signature(authorized_key)
            print("verified", up_to_step, "link metadata")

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
            command = artifact_link.command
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

        #アーティファクトルール毎に値を設定
      for rule in materials_rules:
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
      execute_build_stop()
      break


def execute_build_start():
  print("Start generate Link metadata.")
  #Step Build
  prompt_key("Build (functionaryB)")
  os.chdir("../develop")
  build_start_cmd = ("in-toto-run"
                    " --verbose"
                    " --use-dsse"
                    " --step-name build"
                    " --key ../functionaryB/funcB"
                    " --materials src/update.c oss_lib/version/version.o makefile"
                    # " --products bin/update.out"
                    " --metadata-directory link_metadata/"
                    " --no-command"
                    )
  print(build_start_cmd)
  subprocess.call(shlex.split(build_start_cmd))

def execute_build_stop():
  print("Generate Link metadata and run commands.")
  build_stop_cmd = ("in-toto-run"
                    " --verbose"
                    " --use-dsse"
                    " --step-name build" 
                    " --key ../functionaryB/funcB"
                    " --materials src/update.c oss_lib/version/version.o makefile"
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