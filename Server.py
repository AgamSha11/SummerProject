import socket

from Crypto.Random import get_random_bytes
from Crypto.Protocol.KDF import PBKDF2
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
import os
import threading

def decodeMsg(encryptedRaw):
    iv = encryptedRaw[0:16]
    this_cipher = AES.new(key,AES.MODE_CBC,iv = iv)
    encrypted = encryptedRaw[16:]
    decrypted = unpad(this_cipher.decrypt(encrypted),AES.block_size).decode()
    return decrypted

def manage_person(name,this_address,action):
    if action=="add":
        if name not in name_list:
            name_list.append(name)
        else :
            add = 1
            while str(name + '(' + str(add) + ')') in name_list :
                add +=1
            name_list.append(str(name + '(' + str(add) + ')'))
        address_list.append(this_address)
    else:
        name_list.remove(name)
        address_list.remove(this_address)
        client.close()
        print("REMOVED!HEHE")
    print(name_list)

def find_name(this_address):
    if address_list.index(this_address) != -1:
        return name_list[address_list.index(this_address)]
    return ""

def update_msg(msg,address) :
    this_cipher = AES.new(key, AES.MODE_CBC, iv=os.urandom(16))
    encrypted = this_cipher.encrypt(pad(('"' + msg + '"' + find_name(address)).encode(), AES.block_size))
    for this_client in clients_list:
        this_client.send(this_cipher.iv + encrypted)

def connect_client(client,address) :
    while True:
        input = decodeMsg(client.recv(1024))
        if input[0:4] == 'join':
            manage_person(input[4:], address, "add")
        if input[0:5] == 'remove':
            manage_person(input[5:], address, "remove")
        if input[0:7] == 'sendmsg':
            update_msg(input[7:], address)

#server
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind(('localhost', 50000))
server.listen()

#encryption
salt = b"\xa4<\x99\xb07'\xd6z\xfb\xb1\xfa\xc6\xac\xf0X\xf7\xbe\xf7\xab\xc4 \x84\xe1t\xa74\x0c\xc0\x9e\xf6!w"
password = "jYYOMLsrTt"
key = PBKDF2(password, salt, 16)


sender_list = []
name_list = []
address_list = []
clients_list = []

threading.Thread()
while True:
    client, address = server.accept()
    clients_list.append(client)
    main_thread = threading.Thread(target=connect_client,args=(client,address))
    main_thread.start()