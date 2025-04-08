# 2025.03.27
# test_gpg.py

gpg_key = "E99443CD471EC4E6522C3BE4A5D47135808F386E"
gpg_home = "/home/vagrant/.gnupg"


# Link metadata作成（gpg鍵で署名）in-toto-run cmd
# in-toto-run --step-name test_gpg --use-dsse --products test_gpg/test_gpg.py --gpg E99443CD471EC4E6522C3BE4A5D47135808F386E --gpg-home /home/vagrant/.gnupg --no-command
