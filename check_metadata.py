from in_toto.models.metadata import Metadata, Envelope, Metablock
from shutil import copyfile, copytree, rmtree
from in_toto.models.layout import Layout
import os

layout = Layout()
layout.set_relative_expiration(days=10)
metablock = Metablock(signed=layout)
print("metablock", type(metablock), metablock)


#ディレクトリコピー、削除テスト
# copytree("develop/link_metadata", "develop/final_product/link_metadata")
# copyfile("develop/bin/update.out", "develop/final_product/update.out")
# dir_to_delete = "develop/final_product/link_metadata" 
# rmtree(dir_to_delete)
# os.remove("develop/final_product/update.out")


# layout = Metadata.load("project_owner/root.layout")
# print("layout: ", layout.get_payload())

# layout = layout.get_payload()
# for step in layout.steps:
#     print("name", step.name)
#     if step.name == "code":
#         code_step = step
#         print("code_step", type(code_step))
#         materials = code_step.expected_materials
#         print("materials: ", materials, type(materials))

# importlink = Metadata.load("develop/link_metadata/import.c4249e1f.link")
# print("import", importlink.payload)
# # print(version.payload_type)
# # print(version.signatures[0].keyid)
# # print(len(version.signatures))
# # print(version.signatures[0].signature)

makefile = Metadata.load("/home/vagrant/demo2/develop/link_metadata/makefile.2f89b927.link")
print("makefile", makefile.payload)
# # print(makefile.signatures[0].keyid)

# ex_code = Metadata.load("develop/link_metadata/ex_code.776a00e2.link")
# print("ex_code", ex_code.payload)

code = Metadata.load("develop/link_metadata/code.776a00e2.link")
print("code", code.payload)

# unfinished_code = Metadata.load("/home/vagrant/demo2/develop/.code.776a00e2.link-unfinished")
# print("unfinished_code: ", unfinished_code.payload)

# build = Metadata.load("develop/link_metadata/build.2f89b927.link")
# print("build", build.payload)
# # # # print(build.signatures)

# package = Metadata.load("develop/link_metadata/package.d2c05b6e.link")
# print("package", package.payload)

# untar = Metadata.load("develop/final_product/untar.link")
# print(untar)

#コマンド
# in-toto-record start --step-name modify_code --use-dsse --key ../functionaryA/funcA --materials src/update.c
# vagrant@vagrant:~/demo2/develop$ bash src/updatescript.sh
# Replacement complete. Check update.c for changes.
# vagrant@vagrant:~/demo2/develop$ in-toto-record stop --step-name modify_code --use-dsse --products src/update.c --ke
# y ../functionaryA/funcA --metadata-directory link_metadata
# vagrant@vagrant:~/demo2/develop$ in-toto-run --step-name build --use-dsse --materials src/update.c oss_lib/version/version.o makefile --products bin/update.out --key ../functionaryB/funcB --metadata-directory link_metadata/ -- make
# vagrant@vagrant:~/demo2/develop$ in-toto-run --step-name package --use-dsse --materials bin/update.out --products bi
# n/update.tar.gz --key ../functionaryC/funcC --metadata-directory link_metadata/ -- tar -cvzf bin/update.tar.gz bin/update.out oss_lib/hello/libhello.so