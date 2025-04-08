import shlex
import subprocess
# デバッグモードを有効にする
# os.environ['SECURESYSTEMSLIB_DEBUG'] = 'True'

# in-toto の実行コード
precode_cmd = (
                "in-toto-run"
                " --step-name test_gpg"
                " --use-dsse"
                " --gpg E99443CD471EC4E6522C3BE4A5D47135808F386E"
                " --gpg-home /home/vagrant/.gnupg"
                " --products test_gpg/test_gpg.py"
                " --no-command"
              )
print(precode_cmd)
subprocess.call(shlex.split(precode_cmd))

# # export SECURESYSTEMSLIB_DEBUG=True
# in-toto-run --step-name test_gpg --use-dsse --products test_gpg/test_gpg.py \
#   --gpg "E99443CD471EC4E6522C3BE4A5D47135808F386E" --gpg-home /home/vagrant/.gnupg --no-command
#   # --signing-key functionary_code/code --no-command
# # --signing-key functionary_code/code
# # --gpg E99443CD471EC4E6522C3BE4A5D47135808F386E --gpg-home /home/vagrant/.gnupg --no-command