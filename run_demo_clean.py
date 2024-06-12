"""
Layout fileのStep(対応run_demo9.py) 
1. code, import, makefile (既存のもの)
2. modify_code
3. build
4. package
    ・5/28時点 
    ・元々のin-toto-verify検証では検証NG
"""
import os
import sys
import shlex
import subprocess
import argparse
from shutil import copyfile, copytree, rmtree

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

# def supply_chain():

#   #Layout file作成
#   prompt_key("Define supply chain layout (Project owner)")
#   os.chdir("project_owner")
#   create_layout_cmd = "python3 create_layout9.py"
#   print(create_layout_cmd)
#   subprocess.call(shlex.split(create_layout_cmd))
#   copyfile("root.layout", "../develop/layout_file/root.layout")


def main():
  parser = argparse.ArgumentParser()
  parser.add_argument("-n", "--no-prompt", help="No prompt.",
      action="store_true")
  parser.add_argument("-c", "--clean", help="Remove files created during demo.",
      action="store_true")
  args = parser.parse_args()

  if args.clean:
    #src/update.cの書き換え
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
    ]

    for path in files_to_delete:
      if os.path.isfile(path):
        os.remove(path)
      elif os.path.isdir(path):
        rmtree(path)

    #事前codeのLink metadata準備
    prompt_key("prepare link code")
    os.chdir("develop")
    precode_cmd = ("in-toto-run"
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

  # supply_chain()

if __name__ == '__main__':
  main()
