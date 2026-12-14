import gzip
from Crypto.Cipher import AES
import binascii
import struct
import zlib
import subprocess

LAYTON_SAVE_KEY = b"FBFc74DF0cE645A9b8CB08y559Ac2A6\x00"
HEADER_LENGHT = 12
PADDING = 0x10

# https://github.com/trumank/uesave
UESAVE_PATH = "uesave.exe"

def decrypt_save(encrypted_sav_path, output_clear_path):
    with open(encrypted_sav_path, 'rb') as f:
        encrypted_data = f.read()
    cipher = AES.new(LAYTON_SAVE_KEY, AES.MODE_ECB)
    decrypted_data = cipher.decrypt(encrypted_data)
    decompressed_size, compressed_size, file_hash = struct.unpack("<3I", decrypted_data[:HEADER_LENGHT])    
    target_size = HEADER_LENGHT + compressed_size
    padding_size = (PADDING - (target_size % PADDING)) % PADDING
    
    if (len(decrypted_data) != (target_size + padding_size)):
        raise Exception("Failed to decrypt or invalid file")
    compressed_data = decrypted_data[HEADER_LENGHT:]
    try:
        clear_data = gzip.decompress(compressed_data)
        if (len(clear_data) != decompressed_size):
            raise Exception("Failed to decrypt or decompress (bad header)")
        elif (zlib.crc32(clear_data) != file_hash):
            raise Exception("Failed to decrypt or decompress (bad hash)")
        else:
            with open(output_clear_path, 'wb') as f:
                f.write(clear_data)
    except gzip.BadGzipFile as e:
        raise Exception("Failed to decrypt or decompress (bad data)")

def encrypt_save(to_encrypt, output_encrypted):
    with open(to_encrypt, "rb") as f:
        data = f.read()
    decompressed_size = len(data)
    file_hash = zlib.crc32(data)
    compressed = gzip.compress(data, compresslevel=6, mtime=0)
    compressed_size = len(compressed)
    header = buffer = struct.pack("<III", decompressed_size, compressed_size, file_hash)
    full_size = HEADER_LENGHT + compressed_size
    padding_size = (PADDING - (full_size % PADDING)) % PADDING
    full_data = header + compressed + bytes(padding_size)
    cipher = AES.new(LAYTON_SAVE_KEY, AES.MODE_ECB)
    encrypted_data = cipher.encrypt(full_data)
    with open(output_encrypted, 'wb') as f:
        f.write(encrypted_data)


def deserialize(input_path, output_path):
    subprocess.call([UESAVE_PATH, "to-json", "-i", input_path, "-o", output_path])
def serialize(input_path, output_path):
    subprocess.call([UESAVE_PATH, "from-json", "-i", input_path, "-o", output_path])


def DecodeSave(input_path, output_path):
    try:
        decrypt_save(input_path, output_path)
        deserialize(output_path, output_path)
        print(f":)")
    except Exception as e:
        print("Failed to decode save")

def EncodeSave(input_path, output_path):
    try:
        serialize(input_path, output_path)
        encrypt_save(output_path, output_path)
        print(f":)")
    except Exception as e:
        print("Failed to encode save")


#save_input = r"Slot0.sav" 
#save_output = r"save_json.txt"
#DecodeSave(save_input, save_output)

#save_edited = "save_json.txt"
#save_new = "Slot0.sav.new"
#EncodeSave(save_edited, save_new)