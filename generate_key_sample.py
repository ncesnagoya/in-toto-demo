#in-toto/Dockerfiles/samples/complete_sample.py

from in_toto.models.layout import Layout, Step
from in_toto.models.metadata import Metablock
from securesystemslib import interface

# generate root key (project owner key)
#interface.generate_and_write_unencrypted_rsa_keypair("ecu01")
#key_owner = interface.import_rsa_privatekey_from_file("owner_ecu01")

# Generate two functionary keys
#interface.generate_and_write_unencrypted_rsa_keypair("code")
#key_code = interface.import_rsa_publickey_from_file("functionary_code")
#interface.generate_and_write_unencrypted_rsa_keypair("build")
#key_build = interface.import_rsa_publickey_from_file("functionary_build")
interface.generate_and_write_unencrypted_rsa_keypair("package")
#key_package = interface.import_rsa_publickey_from_file("functionary_package")
#interface.generate_and_write_unencrypted_rsa_keypair("funcZ")
#interface.generate_and_write_unencrypted_rsa_keypair("funcZ")
#key_funcZ = interface.import_rsa_publickey_from_file("keys")
interface.generate_and_write_unencrypted_rsa_keypair("import")
#key_import = interface.import_rsa_publickey_from_file("keys")