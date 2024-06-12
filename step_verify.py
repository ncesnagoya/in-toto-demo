"""
実行ディレクトリ: demo2/develop
実行コマンド: python3 ../step_build.py

"""

from in_toto.models.metadata import Metadata
from securesystemslib import interface
from in_toto import verifylib
from in_toto.runlib import in_toto_match_products
from securesystemslib.exceptions import FormatError, Error

import os
import subprocess
import traceback
import in_toto.rulelib
import in_toto.models.link
from in_toto.exceptions import (
    SignatureVerificationError,
    RuleVerificationError,
)
from in_toto.models.link import UNFINISHED_FILENAME_FORMAT, FILENAME_FORMAT
from securesystemslib.gpg.exceptions import KeyExpirationError

def verify_layout(stepname, metadata):
  """
  Step検証で利用する汎用的な関数
  ・Layout file検証
  ・Layout fileの指定したStepのexpected_materialsを確認できる

  <Arguments>  
    stepname: Stepの検証を実行したいStep名
    metadata: Layout file(Envelope型)

  return:
    Layout fileの指定したStepのexpected_materials情報

  <Exceptions>
    SignatureVerificationError
    LayoutExpiredError
    
  """
  #Layout fileの署名検証に必要な公開鍵を取得
  layout_key_dict = {}
  layout_key_dict.update(
    interface.import_publickeys_from_file(
      ["../project_owner/owner.pub"]             #鍵のfile pathはlist型
    )
  )

  #Layout fileの検証(署名, 有効期限)  
  verifylib.verify_metadata_signatures(metadata, layout_key_dict)
  layout = metadata.get_payload()
  # print("layout.steps: ", type(layout.steps), layout.steps) 
  verifylib.verify_layout_expiration(layout)

  #Code Stepのexpected_materialsのルール情報を取得
  for step in layout.steps:
    if step.name == stepname:
      materials_rules = step.expected_materials
      products_rules = step.expected_products
      command = step.expected_command

      #materials/productsのルールの記載がなければStepを実行しない
      if not step.expected_materials and not step.expected_products:
        print("Existing Link metadata")
        raise EndOfStep(
          "過去に実行したStepであり、今回の開発対象外のStepのため終了"
        )
      
      materials_list = []
      products_list =[]   
      for rule in materials_rules:
        rule_data = in_toto.rulelib.unpack_rule(rule)
        _type = rule_data["rule_type"]
        pattern = rule_data["pattern"]
        if _type == "disallow":
          pass
        else:
          materials_list.append(pattern)
      
      for rule in products_rules:
        rule_data = in_toto.rulelib.unpack_rule(rule)
        _type = rule_data["rule_type"]
        pattern = rule_data["pattern"]
        if _type == "disallow":
          pass
        else:
          products_list.append(pattern)

      return materials_list, products_list, command


def verify_step_materials(stepname, layout, link_dir_path):
  """
  Step検証で利用する汎用的な関数②
  ・Link metadataのロード
  ・ロードしたLink metadata検証
  ・実行するStepのLayout fileのmaterials検証

  stepname: 実行したいStepの名前
  layout: Layout file（layout型）
  link_dir_path: Link metadataのディレクトリパス

  return: 
    0: 検証成功
    1: 検証失敗、なんのエラーか返す

  """
  up_to_steps = []
  up_to_steps_dict = {}
  for step in layout.steps:
    up_to_steps.append(step.name)
    up_to_steps_dict[step.name] = step
    # print("up_to_steps: ", type(up_to_steps), up_to_steps)

    if step.name == stepname:
      verifylib.RULE_TRACE["trace"] =[]

      #仮で作成したLink metadataを取得（in-toto-run, in-toto-recordで処理を分ける）  
      keyid = str(step.pubkeys[0])
      unfinished_fn = UNFINISHED_FILENAME_FORMAT.format(
        step_name=step.name, keyid=keyid
      )
      # print("unfinished_fn: ", unfinished_fn)
      unfinishedlink_dir_path : str = "./"
      unfinished_filepath = os.path.join(unfinishedlink_dir_path, unfinished_fn)
      # print("unfinished_filepath; ", unfinished_filepath)
      try:
        unfinished_link = Metadata.load(unfinished_filepath)
      except IOError as e:
        print("record", e)

        unfinished_fn = FILENAME_FORMAT.format(
          step_name=step.name, keyid=keyid
        )
        # print("unfinished_fn: ", unfinished_fn)
        unfinishedlink_dir_path : str = link_dir_path
        unfinished_filepath = os.path.join(unfinishedlink_dir_path, unfinished_fn)
        # print("unfinished_filepath; ", unfinished_filepath)
        try:
          unfinished_link = Metadata.load(unfinished_filepath)
        except IOError as e:
          print("run", e) #★Errorは出るけど処理が止まらない
          return 1

      unfinished_data = unfinished_link.get_payload()
      # print("unfinished_data: ",type(unfinished_data) , unfinished_data.name) 

      # Layout fileのStepがCodeStep以前に存在する
      links_per_step = {}          
      steps_metadata = {}
      chain_link_dict = {}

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
        filepath = os.path.join(link_dir_path, filename)

        try:
          linkmetadata = Metadata.load(filepath)
          artifact_link = linkmetadata.get_payload()
          # print("artifact_link: ", type(artifact_link), artifact_link)
          links_per_step[authorized_keyid] = artifact_link
          steps_metadata[artifact_step.name] = links_per_step #{<step名> : {keyid : <linkオブジェクト>}}
          chain_link_dict[up_to_step] = artifact_link #{<step名> : <linkオブジェクト>}
          # print("chain_link_dict", chain_link_dict)
          # reduced_chain_link_dict.update(chain_link_dict) 
          # print("reduced_chain_link_dict1 ", reduced_chain_link_dict)
          # print("steps_metadata: ", type(steps_metadata), steps_metadata)

        except IOError:
          print(up_to_step, "link metadata dose not exist.") #★表示は出るが、処理が終わらない
          break

        if up_to_step == stepname :
          print("chain_link_dict", chain_link_dict)
          print("skip", up_to_step)
          pass      

        else:
          #Link metadataの署名検証
          authorized_key = layout.keys.get(authorized_keyid)
          # print("authorized_key: ", type(authorized_key), authorized_key)
          
          try:
            linkmetadata.verify_signature(authorized_key)
            print(up_to_step, "Link metadataの署名検証OK")
            # print("verified", up_to_step, "link metadata")

          except SignatureVerificationError:
            print(
              "Skipping link. Broken link signature with keyid '%s'"
              " for step '%s'",
              authorized_keyid,
              artifact_step.name,
            )
            return 1

          except KeyExpirationError as e:
            print("Skipping link. %s", e)
            return 1

          #もしそのLink metadataがLayout上でmaterials/productsの記載あればcommandとmaterials/products検証を行う
          if not artifact_step.expected_materials and not artifact_step.expected_products:
            print("既存のLink metadataのため検証skip")
            pass
          else:
            #command検証
            expected_command = artifact_step.expected_command
            command = artifact_link.command
            try:  
              verify_command(command, expected_command)
            except ExecutingDiffCommandError as e:
              print("commandの不一致")
              return 1

            #materials/productsの検証
            try:
              verifylib.verify_item_rules(
                artifact_step.name, "materials", artifact_step.expected_materials, chain_link_dict
              )
              print("pass1_materials")
              verifylib.verify_item_rules(
                artifact_step.name, "products", artifact_step.expected_products, chain_link_dict
              )
              print("pass2_products") 
            except FormatError as e:
              t = traceback._format_final_exc_line(type(e), e)
              print(t, type(t))
              return 1
            except RuleVerificationError as e:
              t = traceback._format_final_exc_line(type(e), e)
              print(t, type(t))
              return 1
            except Exception as e:
              t = traceback._format_final_exc_line(type(e), e)
              print(t)
              return 1
            else:
              print("step_verify.今回の開発で作成したLink metadata検証OK")          
          # print("次のLink metadata検証")

      #現在のStepのmaterials検証
      unfinishedlink_dict = {stepname : unfinished_data}
      chain_link_dict.update(unfinishedlink_dict)

      try:
        verifylib.verify_item_rules(
          stepname, "materials", step.expected_materials, chain_link_dict
        )
      except FormatError as e:
        t = traceback._format_final_exc_line(type(e), e)
        print(t)
        return 1
      except RuleVerificationError as e:
        t = traceback._format_final_exc_line(type(e), e)
        print(t)
        return 1
      except Exception as e:
        t = traceback._format_final_exc_line(type(e), e)
        print(t)
        return 1
      else:
        print("step_verify.materials検証OK")
        return 0
      

def verify_step_products(stepname, layout, link_dir_path):
  """
  Stepで作成したLink metadataに対して、
  Layout file通りにproductsが作成されたかを確認する

  stepname: 実行したStep名
  layout: Layout file（Layout型）
  """

  for step in layout.steps:
    if step.name == stepname:
      keyid = str(step.pubkeys[0])
      filename = in_toto.models.link.FILENAME_FORMAT.format(
        step_name=step.name, keyid=keyid
      )
      filepath = os.path.join(link_dir_path, filename)

      try:
        metadata = Metadata.load(filepath)
        finished_link = metadata.get_payload()
      except IOError as e:
        print("Error", e)
        pass

      #command検証
      expected_command = step.expected_command
      command = finished_link.command
      try:
        verify_command(command, expected_command)
      except ExecutingDiffCommandError as e:
        t = traceback._format_final_exc_line(type(e), e)
        print(t)
        return 1
      
      # verifylib.verify_command_alignment(command, expected_command)

      #アーティファクトルール検証
      finished_link_dict = {}
      finished_link_dict[step.name] = finished_link # { <step名> : <link dictオブジェクト> }の形
      print("finished_link_dict", finished_link_dict)
      try:
        verifylib.verify_item_rules(
          step.name, "products", step.expected_products, finished_link_dict
        )
      except FormatError as e:
        t = traceback._format_final_exc_line(type(e), e)
        print(t)
        return 1
      except RuleVerificationError as e:
        t = traceback._format_final_exc_line(type(e), e)
        print(t)
        return 1
      except Exception as e:
        t = traceback._format_final_exc_line(type(e), e)
        print(t)
        return 1
      else:
        print("step_verify.products検証OK")
        return 0

def run_command(command_list):
  """
  run commandを実行するための関数
  
  <Arguments>
    command_list:
      Layout fileに記載されたexpected_commandのリスト

  """

  try:
      subprocess.run(command_list, check=True, timeout=5)
      print(f"{command_list}が正常に実行されました。")
  except subprocess.CalledProcessError:
      print(f"{command_list}の実行中にエラーが発生しました。")
  # print("run_command", type(command_list), command_list)
  # print("run command実行完了")


def verify_command(command, expected_command):
  """
  commandを比較することが可能

  <Arguments>
    command:
      Link metadataに記載されたコマンドのリスト
    excepted_command:
      Layout fileに記載されたコマンドのリスト

  <Exceptions>
    ExecutingDiffCommandError
    
  """

  if command != expected_command:
    raise ExecutingDiffCommandError(
      "Run command '%s' differs from expected command '%s'".format(
        command, expected_command
      )
    )


class ExecutingDiffCommandError(Error):
  """Error when executing different commands"""

class MaterialsVerificationError(Error):
  """Stepのmaterials検証でのエラー"""

class ProductsVerificationError(Error):
  """Stepのproducts検証でのエラー"""

class EndOfStep(Error):
  """Stepの処理を実行しないエラー"""

class StepNotFoundError(Error):
  """指定したStepがLayout file上に存在しないエラー"""