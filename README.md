# in-toto demo [![CI](https://github.com/in-toto/demo/actions/workflows/ci.yml/badge.svg)](https://github.com/in-toto/demo/actions/workflows/ci.yml)

In this demo, we will use in-toto to secure a software supply chain with a very
simple workflow.  Bob is a developer for a project, Carl packages the software, and
Alice oversees the project.  So, using in-toto's names for the parties, 
Alice is the project owner - she creates and signs the software supply chain
layout with her private key - and Bob and Carl are project functionaries -
they carry out the steps of the software supply chain as defined in the layout.

For the sake of demonstrating in-toto, we will have you run all parts of the
software supply chain.
This is, you will perform the commands on behalf of Alice, Bob and Carl as well
as the client who verifies the final product.


## Download and setup in-toto on \*NIX (Linux, OS X, ..)
__Virtual Environments (optional)__

We highly recommend installing `in-toto` and its dependencies in a
[`venv`](https://docs.python.org/3/library/venv.html) Python virtual
environment. Just copy-paste the following snippet to create a virtual
environment:

```bash
# Create the virtual environment
python -m venv in-toto-demo

# Activate the virtual environment
# This will add the prefix "(in-toto-demo)" to your shell prompt
source in-toto-demo/bin/activate
```
__Python環境情報__
python3.8で動作します。

__Get demo files and install in-toto__
```bash
# Fetch the demo repo using git
git clone https://www.nces.i.nagoya-u.ac.jp/gitlab/autosec/in-toto/demo.git

# Change into the demo2 directory
cd demo
cd demo

# ブランチにチェックアウト 
git checkout in-toto-demo

# Install a compatible version of in-toto
pip install -r requirements.txt
```
*Note: If you are having troubles installing in-toto, make sure you have all
the system dependencies. See the [installation guide on
in-toto.readthedocs.io](https://in-toto.readthedocs.io/en/latest/installing.html)
for details.*

## Cleaning up and automated run through
### Tired of copy-pasting commands?
The same script can be used to sequentially execute all commands listed above. Just change into the `demo` directory, run `python run_demo.py` without flags and observe the output.
The same script can be used to sequentially execute all commands listed above. Just change into the `demo` directory, run `python run_demo.py` without flags and observe the output.

```bash
# In the demo2 directory
python run_demo.py
python run_demo.py
```

### Clean slate
If you want to run the demo again, you can use the following script to remove all the files you created above.

```bash
# In the demo2 directory
python run_demo.py -c
python run_demo.py -c
```

Inside the demo directory you will find four directories: `owner_ecu01`,
`functionary_build`, `functionary_code`, `functionary_import`, `functionary_package` and `final_product`. 
デモで利用する鍵は各リポジトリに用意済み
```bash
tree  # If you don't have tree, try 'find .' instead
# the tree command gives you the following output
# .
# ├── README.md
# ├── develop_repository    サプライチェーンで利用するartifacts
# ├── final_product
# ├── functionary_build
# │   ├── build
# │   └── build.pub
# ├── functionary_code
# │   ├── code
# │   └── code.pub
# ├── functionary_import
# │   ├── import
# │   └── import.pub
# ├── functionary_package
# │   ├── package
# │   └── package.pub
# ├── owner_ecu01           layout file作成スクリプト, Layout file, 鍵
# │   ├── ecu01
# │   ├── ecu01.pub
# │   ├── create_layout.py
# │   ├── create_layout.py
# │   └── root.layout
# ├── test                  テストスクリプト
# ├── check_metadata.py     DSSE型(Dead Simple Signing Envelope)の確認用
# ├── functionary.py        Step/Inspection実行するメインスクリプト
# ├── step_verify.py        functionary.py内部で利用する関数群
# ├── requirements.txt
# ├── run_demo.py         サプライチェーンを自動実行するスクリプト
# ├── run_demo.py         サプライチェーンを自動実行するスクリプト
# └── run_demo_md.py
```
*Note: デモで主に利用するディレクトリツリー


## テスト実行方法
今回のテストコードはpytestを使用している.
① pytestのインストール、② gpg鍵の作成、③ テストコードの修正 ④テスト実行

### ① pytestの確認とインストール
pytestの確認方法. pytest, pytest-cov, pytest-mockがインストールされていることを確認. インストール済みの場合は手順②へ
```shell
pip list | grep pytest
# インストール済みの場合はバージョンが確認できる

```
pytestがインストールされていない場合は以下のインストールが必要

__pytestのインストール（pipがインストールされている場合）__
```shell
pip install pytest
pip install pytest-cov
pip install pytest-mock
```

__pipがインストールされていない場合__
pipのバージョン確認
```shell
pip --version
# インストール済みの場合はバージョンが確認できる
```
pipがインストールされていない場合は以下のインストールが必要

__pipのインストール__

【Linux】Debian/Ubuntu系
```shell
sudo apt update
sudo apt install python3-pip
```
__補足：pipのアップグレード__

```shell
# アップグレード
python -m pip install --upgrade pip
```


### ② GPG鍵の確認と作成方法


__gpgの確認（出力なければインストールが必要）__
```shell
# gpgの確認
gpg --version

# gpgのインストール
sudo apt update
sudo apt install gnupg
```

__gpg鍵の確認__
```shell
gpg --list-keys
```
gpg鍵が存在する場合の出力例
```shell
/home/user/.gnupg/pubring.kbx       # .kbx以前のディレクトリまでを--gpg-homeに指定
--------------------------------
pub   rsa2048 2025-03-19 [SC]
      E99443CD471EC4E6522C3BE4A5D47135808F386E      # → keyid
uid           [  究極  ] name <email@example.com>
sub   rsa2048 2025-03-19 [E]
```
gpg鍵がなければ、以下の手順で鍵を生成する

__gpg鍵の生成__
```shell
gpg --full-generate-key

# 鍵の種類を選択　→　例．(1)RSA
# 鍵の長さを選択　→　2048 or 4096
# 鍵の有効期限を選択　→　永久(0), 期限を指定(例．1y)
# ユーザー情報の設定　→　名前, メールアドレス
# passの設定　→　任意のパスワードを入力（秘密鍵を利用する際に必要）

```

### ③ テストコードの変更箇所(gpg)
下記ファイルの各変数のgpg鍵データを変更する
```shell
# test/test_func_execute_step.py > L23, L24
GPG = "作成したgpg鍵のIDに変更"
GPG_HOME = "作成したgpg鍵のパスに変更"

# test/test_func_main.py > L14, 15
GPG = "作成したgpg鍵のIDに変更"
GPG_HOME = "作成したgpg鍵のパスに変更"

# test/test_func_verify_layout.py > L16~18
GPG = "作成したgpg鍵のIDに変更"
GPG_KEYID = ["作成したgpg鍵のIDに変更"]
GPG_HOME = "作成したgpg鍵のパスに変更"

```

### ④ テスト実行
__単体テスト__
functionary.pyの単体テストコードと実行方法。
オプション引数（-s: 失敗時に print 出力をみる）
```shell
# 実行コマンド：
# テストファイル毎に一括実行
pytest -s test/test_func_create_link.py
pytest -s test/test_func_execute_cmd.py
pytest -s test/test_func_execute_step.py
pytest -s test/test_func_main.py
pytest -s test/test_func_verify_layout.py
pytest -s test/test_func_verify_step_materials.py
pytest -s test/test_func_verify_step_products.py

# テストファイル内の関数を個別に実行
pytest -s test/test_func_create_link.py::test_normal_end

```

__結合テスト__
test/test_func_unit.pyを実行する（test_success(), test_error_end()）
各関数のパラメータは適宜変更しつつ実行する
```shell
# 実行コマンド：
# すべて実行
pytest -s test/test_func_unit.py
# 個々で実行：
pytest -s test/test_func_unit.py::test_success
pytest -s test/test_func_unit.py::test_error_end
```

__テストコードの網羅度測定__
```shell
pytest --cov=functionary test/ --cov-report=term-missing
```

-------------------- ここまで 2025/04/21  nosho ----------------------------------------



## Run the demo commands
Note: if you don't want to type or copy & paste commands and would rather watch
a script run through the commands, jump to [the last section of this document](#tired-of-copy-pasting-commands)

### Define software supply chain layout (Alice)
First, we will need to define the software supply chain layout. To simplify this
process, we provide a script that generates a simple layout for the purpose of
the demo.

In this software supply chain layout, we have Alice, who is the project
owner that creates the layout, Bob, who clones the project's repo and
performs some pre-packaging editing (update version number), and Carl, who uses
`tar` to package the project sources into a tarball, which
together with the in-toto metadata composes the final product that will
eventually be installed and verified by the end user.

```shell
# Create and sign the software supply chain layout on behalf of Alice
cd owner_alice
python create_layout.py
```
The script will create a layout, add Bob's and Carl's public keys (fetched from
their directories), sign it with Alice's private key and dump it to `root.layout`.
In `root.layout`, you will find that (besides the signature and other information)
there are three steps, `clone`, `update-version` and `package`, that
the functionaries Bob and Carl, identified by their public keys, are authorized
to perform.

### Clone project source code (Bob)
Now, we will take the role of the functionary Bob and perform the step
`clone` on his behalf, that is we use in-toto to clone the project repo from GitHub and
record metadata for what we do. Execute the following commands to change to Bob's
directory and perform the step.

```shell
cd ../functionary_bob
in-toto-run --step-name clone --use-dsse --products demo-project/foo.py --signing-key bob -- git clone https://github.com/in-toto/demo-project.git
```

Here is what happens behind the scenes:
 1. In-toto wraps the command `git clone https://github.com/in-toto/demo-project.git`,
 1. hashes the contents of the source code, i.e. `demo-project/foo.py`,
 1. adds the hash together with other information to a metadata file,
 1. signs the metadata with Bob's private key, and
 1. stores everything to `clone.[Bob's keyid].link`.

### Update version number (Bob)
Before Carl packages the source code, Bob will update
a version number hard-coded into `foo.py`. He does this using the `in-toto-record` command,
which produces the same link metadata file as above but does not require Bob to wrap his action in a single command.
So first Bob records the state of the files he will modify:

```shell
# In functionary_bob directory
in-toto-record start --step-name update-version --use-dsse --signing-key bob --materials demo-project/foo.py
```

Then Bob uses an editor of his choice to update the version number in `demo-project/foo.py`, e.g.:

```shell
sed -i.bak 's/v0/v1/' demo-project/foo.py && rm demo-project/foo.py.bak
```

And finally he records the state of files after the modification and produces
a link metadata file called `update-version.[Bob's keyid].link`.
```shell
# In functionary_bob directory
in-toto-record stop --step-name update-version --use-dsse --signing-key bob --products demo-project/foo.py
```

Bob has done his work and can send over the sources to Carl, who will create
the package for the user.

```shell
# Bob has to send the update sources to Carl so that he can package them
cp -r demo-project ../functionary_carl/
```

### Package (Carl)
Now, we will perform Carl’s `package` step by executing the following commands
to change to Carl's directory and create a package of the software project

```shell
cd ../functionary_carl
in-toto-run --step-name package --use-dsse --materials demo-project/foo.py --products demo-project.tar.gz --signing-key carl -- tar --exclude ".git" -zcvf demo-project.tar.gz demo-project
```

This will create another step link metadata file, called `package.[Carl's keyid].link`.
It's time to release our software now.


### Verify final product (client)
Let's first copy all relevant files into the `final_product` that is
our software package `demo-project.tar.gz` and the related metadata files `root.layout`,
`clone.[Bob's keyid].link`, `update-version.[Bob's keyid].link` and `package.[Carl's keyid].link`:
```shell
cd ..
cp owner_alice/root.layout functionary_bob/clone.210dcc50.link functionary_bob/update-version.210dcc50.link functionary_carl/package.be06db20.link functionary_carl/demo-project.tar.gz final_product/
```
And now run verification on behalf of the client:
```shell
cd final_product
# Fetch Alice's public key from a trusted source to verify the layout signature
# Note: The functionary public keys are fetched from the layout
cp ../owner_alice/alice.pub .
in-toto-verify --layout root.layout --verification-keys alice.pub
```
This command will verify that
 1. the layout has not expired,
 2. was signed with Alice’s private key,
<br>and that according to the definitions in the layout
 3. each step was performed and signed by the authorized functionary
 4. the recorded materials and products follow the artifact rules and
 5. the inspection `untar` finds what it expects.


From it, you will see the meaningful output `PASSING` and a return value
of `0`, that indicates verification worked out well:
```shell
echo $?
# should output 0
```

### Tampering with the software supply chain
Now, let’s try to tamper with the software supply chain.
Imagine that someone got a hold of the source code before Carl could package it.
We will simulate this by changing `demo-project/foo.py` on Carl's machine
(in `functionary_carl` directory) and then let Carl package and ship the
malicious code.

```shell
cd ../functionary_carl
echo something evil >> demo-project/foo.py
```
Carl thought that this is the genuine code he got from Bob and
unwittingly packages the tampered version of foo.py

```shell
in-toto-run --step-name package --use-dsse --materials demo-project/foo.py --products demo-project.tar.gz --signing-key carl -- tar --exclude ".git" -zcvf demo-project.tar.gz demo-project
```
and ships everything out as final product to the client:
```shell
cd ..
cp owner_alice/root.layout functionary_bob/clone.210dcc50.link functionary_bob/update-version.210dcc50.link functionary_carl/package.be06db20.link functionary_carl/demo-project.tar.gz final_product/
```

### Verifying the malicious product

```shell
cd final_product
in-toto-verify --layout root.layout --verification-keys alice.pub
```
This time, in-toto will detect that the product `foo.py` from Bob's `update-version`
step was not used as material in Carl's `package` step (the verified hashes
won't match) and therefore will fail verification an return a non-zero value:
```shell
echo $?
# should output 1
```


### Wrapping up
Congratulations! You have completed the in-toto demo! This exercise shows a very
simple case in how in-toto can protect the different steps within the software
supply chain. More complex software supply chains that contain more steps can be
created in a similar way. You can read more about what in-toto protects against
and how to use it on [in-toto's Github page](https://in-toto.github.io/).
