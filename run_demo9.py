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
import time
from shutil import copyfile, copytree, rmtree
import step_code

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

def supply_chain():

  #Layout file作成
  prompt_key("Define supply chain layout (Project owner)")
  os.chdir("project_owner")
  create_layout_cmd = "python3 create_layout9.py"
  print(create_layout_cmd)
  subprocess.call(shlex.split(create_layout_cmd))
  copyfile("root.layout", "../develop/layout_file/root.layout")
  
  #Step Code
  prompt_key("Modify source code (functionaryA)")
  os.chdir("../develop")
    #insert  
  verify_code = "python3 step_code.py"
  print(verify_code)
  subprocess.call(shlex.split(verify_code)) 
    #ここまで

  modify_code_start_cmd = ("in-toto-record"
                    " start"
                    " --verbose"
                    " --use-dsse"
                    " --step-name code" 
                    " --materials src/update.c" 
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
                    " --step-name code"
                    " --key ../functionaryA/funcA"
                    " --products src/update.c"
                    " --metadata-directory link_metadata/")
  print(modify_code_stop_cmd)
  subprocess.call(shlex.split(modify_code_stop_cmd))

  #Step Build
  prompt_key("Build (functionaryB)")
  build_cmd = ("in-toto-run"
                    " --verbose"
                    " --use-dsse"
                    " --step-name build"
                    " --key ../functionaryB/funcB"
                    " --materials src/update.c oss_lib/version/version.o makefile"
                    " --products bin/update.out"
                    " --metadata-directory link_metadata/"
                    " -- make")
  print(build_cmd)
  subprocess.call(shlex.split(build_cmd))

  #copytree("demo-project", "../functionary_carl/demo-project")

  #Step Package
  prompt_key("Package (functionaryC)")
  package_cmd = ("in-toto-run"
                 " --verbose"
                 " --use-dsse"
                 " --step-name package"
                 " --materials bin/update.out oss_lib/hello/libhello.so"
                 " --products update.tar.gz"
                 " --key ../functionaryC/funcC"
                #  " --record-streams"
                 " --metadata-directory link_metadata/"
                 " -- tar -cvzf update.tar.gz bin/update.out oss_lib/hello/libhello.so")
  print(package_cmd)
  subprocess.call(shlex.split(package_cmd))

  #Create final product
  prompt_key("Create final product")
#   os.chdir("..") develop/
  # os.makedirs("final_product/bin")
  # os.makedirs("final_product/oss_lib/hello")
  os.makedirs("final_product/link_metadata")

  copyfile("../project_owner/root.layout", "final_product/root.layout")
  # copytree("link_metadata", "final_product/link_metadata")
  # copyfile("link_metadata/modify_code.776a00e2.link", "final_product/link_metadata/modify_code.776a00e2.link")
  # copyfile("link_metadata/build.2f89b927.link", "final_product/link_metadata/build.2f89b927.link")
  copyfile("link_metadata/package.d2c05b6e.link", "final_product/link_metadata/package.d2c05b6e.link")
  # copyfile("link_metadata/write_code.885940df.link", "final_product/link_metadata/write_code.885940df.link")
  # copyfile("link_metadata/scan_version.c4249e1f.link", "final_product/link_metadata/scan_version.c4249e1f.link")
  # copyfile("link_metadata/scan_libhello.c4249e1f.link", "final_product/link_metadata/scan_libhello.c4249e1f.link")
  # copyfile("link_metadata/makefile.2f89b927.link", "final_product/link_metadata/makefile.2f89b927.link")
  copyfile("update.tar.gz", "final_product/update.tar.gz")

  #verify
  prompt_key("Verify final product (client)")
  os.chdir("final_product")
  copyfile("../../project_owner/owner.pub", "owner.pub")
  verify_cmd = ("in-toto-verify"
                " --verbose"
                " --layout root.layout"
                " --layout-key owner.pub"
                " --link-dir link_metadata/")
  print(verify_cmd)
  retval = subprocess.call(shlex.split(verify_cmd))
  print("Return value: " + str(retval))


  #以下攻撃時
  # prompt_key("Tampering with the supply chain")
  # os.chdir("../functionary_carl")
  # tamper_cmd = "echo 'something evil' >> demo-project/foo.py"
  # print(tamper_cmd)
  # subprocess.call(tamper_cmd, shell=True)


  # prompt_key("Package (Carl)")
  # package_cmd = ("in-toto-run"
  #                " --verbose"
  #                " --use-dsse"
  #                " --step-name package --materials demo-project/foo.py"
  #                " --products demo-project.tar.gz"
  #                " --key carl --record-streams"
  #                " -- tar --exclude '.git' -zcvf demo-project.tar.gz demo-project")
  # print(package_cmd)
  # subprocess.call(shlex.split(package_cmd))


  # prompt_key("Create final product")
  # os.chdir("..")
  # copyfile("owner_alice/root.layout", "final_product/root.layout")
  # copyfile("functionary_bob/clone.776a00e2.link", "final_product/clone.776a00e2.link")
  # copyfile("functionary_bob/update-version.776a00e2.link", "final_product/update-version.776a00e2.link")
  # copyfile("functionary_carl/package.2f89b927.link", "final_product/package.2f89b927.link")
  # copyfile("functionary_carl/demo-project.tar.gz", "final_product/demo-project.tar.gz")


  # prompt_key("Verify final product (client)")
  # os.chdir("final_product")
  # copyfile("../owner_alice/alice.pub", "alice.pub")
  # verify_cmd = ("in-toto-verify"
  #               " --verbose"
  #               " --layout root.layout"
  #               " --layout-key alice.pub")

  # print(verify_cmd)
  # retval = subprocess.call(shlex.split(verify_cmd))
  # print("Return value: " + str(retval))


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


  supply_chain()

if __name__ == '__main__':
  main()
