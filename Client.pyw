import socket

from Crypto.Protocol.KDF import PBKDF2
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
import os
import tkinter
#import atexit
from tkinter import scrolledtext
import threading


def log_in():
    this_cipher = AES.new(key, AES.MODE_CBC, iv=os.urandom(16))
    encrypted = this_cipher.encrypt(pad(("join" + name_box.get()).encode(), AES.block_size))
    client.send((this_cipher.iv + encrypted))

#def log_out():
#    this_cipher = AES.new(key, AES.MODE_CBC, iv=os.urandom(16))
#    encrypted = this_cipher.encrypt(pad("remove".encode(), AES.block_size))
#    client.send((this_cipher.iv + encrypted))

def send_msg():
    if msg_box.get()!="" :
        this_cipher = AES.new(key, AES.MODE_CBC, iv=os.urandom(16))
        encrypted = this_cipher.encrypt(pad(("sendmsg" + msg_box.get()).encode(), AES.block_size))
        client.send((this_cipher.iv + encrypted))
        msg_box.delete(0,'end')

def good_name():
    if name_box.get()=="" or '"' in name_box.get() or '(' in name_box.get() or ')' in name_box.get():
        return False
    for i in name_box.get():
        if i!=" ":
            return True
    return False

def setName():
    if good_name():
        log_in()
        entry.destroy()
        main.deiconify()
    else:
        empty_error.pack(padx=0,pady=15)
        empty_error.after(5000,empty_error.pack_forget)

def decode_msg(encryptedRaw):
    iv = encryptedRaw[0:16]
    this_cipher = AES.new(key,AES.MODE_CBC,iv = iv)
    encrypted = encryptedRaw[16:]
    decrypted = unpad(this_cipher.decrypt(encrypted),AES.block_size).decode()
    return decrypted

def update_msg(msg):
    text = decode_msg(msg)
    original_msg = text[1:text.rfind('"')]
    sender = text[text.rfind('"')+1:]
    new_msg[0] = True
    new_msg[1] = sender + ": " + original_msg


def listen_msgs():
    while True:
        text = client.recv(1024)
        if text != "":
            update_msg(text)
            text = ""

def update_msg_box():
    if new_msg[0] == True:
        messages_area.config(state='normal')
        if messages_area.get("1.0", tkinter.END) == "":
            messages_area.insert(tkinter.INSERT, new_msg[1])
        else:
            messages_area.insert(tkinter.INSERT, '\n' + new_msg[1])
        messages_area.config(state='disabled')
        new_msg[0] = False
    main.after(10,update_msg_box)


#server
client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect(('localhost', 50000))

salt = b"\xa4<\x99\xb07'\xd6z\xfb\xb1\xfa\xc6\xac\xf0X\xf7\xbe\xf7\xab\xc4 \x84\xe1t\xa74\x0c\xc0\x9e\xf6!w"
password = "jYYOMLsrTt"
key = PBKDF2(password, salt, 16)

#atexit.register(log_out)

#tkinter
#name enter
entry = tkinter.Tk()
entry.title("Login into ChatApp")
entry.geometry("350x350")
entry.resizable(False,False)
name_title = tkinter.Label(entry,text = "Enter your name", font=("Calibri", 20))
name_title.pack(padx=0,pady=50)
name_box = tkinter.Entry(entry,width=25,font="Arial,15")
name_box.pack(padx=0,pady=25)
empty_error = tkinter.Label(entry,text = "Your name can't be empty or contain special characters!", font=("Calibri", 10),fg="red")
name_button = tkinter.Button(entry,text="!",command=setName)
name_button.pack(padx=0,pady=25)

#main
main = tkinter.Tk()
main.title("ChatApp")
main.geometry('1280x720')
main.resizable(False,False)
main.config(bg="white")

top_frame = tkinter.Frame(main,width = 1280, height=100,bg="#80D1ED")
top_frame.pack_propagate(False)
text = tkinter.Label(top_frame,text="ChatApp",font=("Calibri", 30),fg="white",bg="#80D1ED")
text.pack(side="left")
top_frame.pack()

messages_frame = tkinter.Frame(main,width = 1280,height=500)
messages_frame.pack_propagate(False)
messages_area = tkinter.scrolledtext.ScrolledText(messages_frame,width=1280,height=220,bg="#f5f5f5",font=("Calibri", 30))
messages_area.config(state='disabled')
messages_area.pack()
messages_frame.pack()


buttom_frame = tkinter.Frame(main,width = 1280, height = 120, bg = "white")
buttom_frame.pack_propagate(False)
msg_box_frame = tkinter.Frame(main,width=900,height=120,bg="white")
msg_box_frame.pack_propagate(False)
msg_box = tkinter.Entry(msg_box_frame,width=90,font="Calibri,78")
send_button = tkinter.Button(buttom_frame,text="Send",command=send_msg,width=380,height=120)
msg_box.pack()
msg_box_frame.pack(side="left")
send_button.pack(side="right")
buttom_frame.pack()
main.withdraw()

new_msg = [False,""]

threading.Thread(target=listen_msgs).start()
main.after(10,update_msg_box)
entry.mainloop()