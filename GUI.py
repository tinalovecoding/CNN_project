#!/usr/bin/env python3
# -*- coding: utf-8 -*-


# import all the required  modules
import threading
import select
from tkinter import *
from tkinter import font
from tkinter import ttk
from chat_utils import *
import json
from PIL import Image, ImageDraw, ImageOps
import numpy as np
import io
from tkinter import filedialog, Canvas





# GUI class for the chat
class GUI:
    # constructor method
    def __init__(self, send, recv, sm, s):
        # chat window which is currently hidden
        self.Window = Tk()
        self.Window.withdraw()
        self.send = send
        self.recv = recv
        self.sm = sm
        self.socket = s
        self.my_msg = ""
        self.system_msg = ""
        self.emojis = [ "😅","😂","🤣","😊",
                       "😇","🥰","😢", "😡"]
        self.emoji_images = {}
        self.emoji_window = None 
        

    def login(self):
        # login window
        self.login = Toplevel()
        # set the title
        self.login.title("Login")
        self.login.resizable(width = False, 
                             height = False)
        self.login.configure(width = 400,
                             height = 300)
        # create a Label
        self.pls = Label(self.login, 
                       text = "Please login to continue",
                       justify = CENTER, 
                       font = "Helvetica 14 bold")
          
        self.pls.place(relheight = 0.15,
                       relwidth = 0.8,
                       relx = 0.1, 
                       rely = 0.07)
        # create a Label
        self.labelName = Label(self.login,
                               text = "Name: ",
                               font = "Helvetica 12")
          
        self.labelName.place(relheight = 0.1,
                             relwidth = 0.2,
                             relx = 0.1, 
                             rely = 0.25)
          
        # create a entry box for 
        # tyoing the message
        self.entryName = Entry(self.login, 
                             font = "Helvetica 12")
          
        self.entryName.place(relwidth = 0.5, 
                             relheight = 0.1,
                             relx = 0.3,
                             rely = 0.25)
          
        # set the focus of the curser
        self.entryName.focus()

        # Password label
        self.labelPassword = Label(self.login, text = "Password:", width = "10", font = "Helvetica 12")
        self.labelPassword.place(relheight = 0.1,
                                 relwidth = 0.2,
                                relx = 0.1,
                                rely = 0.4)
        # Password entry
        self.entryPassword = Entry(self.login, show="*", width = 20, font = "Helvetica 12")
        self.entryPassword.place(relwidth = 0.5,
                                relheight = 0.1,
                                relx = 0.3,
                                rely = 0.4)
                
        # create a Continue Button 
        # along with action
        self.go = Button(self.login,
                         text = "CONTINUE", 
                         font = "Helvetica 14 bold", 
                         command = lambda: self.goAhead(self.entryName.get(), self.entryName.get()))
          
        self.go.place(relx = 0.4,
                      rely = 0.55)
        self.Window.mainloop()
  
    def goAhead(self, name, password):
        if len(name) > 0 and len(password) > 0:
            msg = json.dumps({"action":"login", "name": name, "password": password})
            self.send(msg)
            response = json.loads(self.recv())
            if response["status"] == 'ok':
                self.login.destroy()
                self.sm.set_state(S_LOGGEDIN)
                self.sm.set_myname(name)
                self.layout(name)
                self.textCons.config(state = NORMAL)
                # self.textCons.insert(END, "hello" +"\n\n")   
                self.textCons.insert(END, menu +"\n\n")      
                self.textCons.config(state = DISABLED)
                self.textCons.see(END)
                # while True:
                #     self.proc()
            # the thread to receive messages
                process = threading.Thread(target=self.proc)
                process.daemon = True
                process.start()
            else:
                self.pls.config(text="Login failed. Please try again.")

        



    # The main layout of the chat
    def layout(self,name):
        
        self.name = name
        # to show chat window
        self.Window.deiconify()
        self.Window.title("CHATROOM")
        self.Window.resizable(width = True,
                              height = True)
        self.Window.configure(bg = "#17202A")
        

        self.Window.rowconfigure(0, weight=0)  # user_name
        self.Window.rowconfigure(1, weight=0)  # label_line
        self.Window.rowconfigure(2, weight=1)  # chatting
        self.Window.rowconfigure(3, weight=0)  # input_place
        self.Window.columnconfigure(0, weight=1)

        # labelHead
        self.labelHead = Label(self.Window,
                             bg = "#17202A", 
                              fg = "#EAECEE",
                              text = self.name ,
                               font = "Helvetica 13 bold",
                               pady = 5)
        self.labelHead.grid(row=0, column=0, sticky="ew")
        
        #line
        self.line = Label(self.Window,
                          width = 450,
                          bg = "#ABB2B9")
        self.line.grid(row=1, column=0, sticky="ew")
          

          
        self.textCons = Text(self.Window,
                             bg = "#17202A",
                             fg = "#EAECEE",
                             font = "Helvetica 14", 
                             padx = 5,
                             pady = 5,
                             wrap="word",
                             height=30)
        self.textCons.grid(row=2, column=0, sticky="nsew")
          

          
        self.labelBottom = Label(self.Window,
                                 bg = "#ABB2B9")
          
        self.labelBottom.grid(row=3, column=0, sticky="nsew")

        self.labelBottom.grid_rowconfigure(0, weight=1)  # 输入框行
        self.labelBottom.grid_rowconfigure(1, weight=0)  # 按钮行

          
        self.entryMsg = Entry(self.labelBottom,
                              bg = "#2C3E50",
                              fg = "#EAECEE",
                              width = 40,
                              font = "Helvetica 13")

          
        # place the given widget
        # into the gui window
        self.entryMsg.grid(row=0, column=0, columnspan=5, padx=5, pady=5, sticky="nsew")
          
        self.entryMsg.focus()



        for i in range(7):  # 7列
            self.labelBottom.grid_columnconfigure(i, weight=1)
                
        # create a Send Button
        self.buttonMsg = Button(self.labelBottom,
                                text = "Send",
                                font = "Helvetica 8 bold", 
                                bg = "#ABB2B9",
                                command = lambda : self.sendButton(self.entryMsg.get()))
          
        self.buttonMsg.grid(row=1, column=0, padx=5, pady=5, sticky="nsew")
          
        self.textCons.config(cursor = "arrow")

        # create a scroll bar
        self.scrollbar = Scrollbar(self.textCons)
          
        # place the scroll bar 
        # into the gui window
        
        self.scrollbar.pack(side="right", fill="y")
        self.textCons.config(yscrollcommand=self.scrollbar.set)
        self.scrollbar.config(command=self.textCons.yview)   



        #add buttons 

        self.buttonTime = Button(self.labelBottom,text="Time",font="Helvetica 8",
                                 command= lambda: self.sendButton("time"))
        self.buttonTime.grid(row=1, column=1, padx=2, pady=2,sticky="nsew")
        
        self.buttonWho = Button(self.labelBottom,text="Who",font="Helvetica 8",
                                 command= lambda: self.sendButton("who"))
        self.buttonWho.grid(row=1, column=2, padx=2, pady=2, sticky="nsew")
        
        self.buttonSearch = Button(self.labelBottom,text="Search",font="Helvetica 8",
                                 command= lambda: self.sendButton(f"?{self.entryMsg.get()}"))
        self.buttonSearch.grid(row=1, column=3, padx=2, pady=2, sticky="nsew")
        
        self.buttonPoem = Button(self.labelBottom,text="Poem",font="Helvetica 8",
                                 command= lambda: self.sendButton(f"p{self.entryMsg.get()}"))
        self.buttonPoem.grid(row=1, column=4, padx=2, pady=2, sticky="nsew")

        #emoji
        self.buttonEmoji = Button(self.labelBottom, 
                                text="Emoji", 
                                font="Helvetica 8",
                                command=self.show_emojis,
                                relief="flat")
        self.buttonEmoji.grid(row=1, column=5, padx=2, pady=2, sticky="nsew")

        #recognize
        self.buttonDigitRecognizer = Button(self.labelBottom, 
                                text="Digit Recognizer", 
                                font="Helvetica 8",
                                command=self.open_drawing_canvas)
        self.buttonDigitRecognizer.grid(row=1, column=6, padx=2, pady=2, sticky="nsew")








  
    # function to basically start the thread for sending messages
    def sendButton(self, msg):
        self.textCons.config(state = DISABLED)
        self.my_msg = msg
        # print(msg)
        self.entryMsg.delete(0, END)

    #functions for emoji
    def show_emojis(self):
        """window for showing the emojis"""
        if self.emoji_window and self.emoji_window.winfo_exists():
            self.emoji_window.destroy()

        self.emoji_window = Toplevel(self.Window)
        self.emoji_window.title("Choose your emoji")
        self.emoji_window.geometry("300x150")
        self.emoji_window.resizable(False, False)

        for idx, emoji in enumerate(self.emojis):
            btn = Button(self.emoji_window, text=emoji, command=lambda e=emoji: self.insert_emoji(e), bg="#566573", activebackground="#7F8C8D", relief="raised")
            btn.grid(row=idx // 3, column=idx % 3, padx=5, pady=5, sticky="nsew")
            self.emoji_window.columnconfigure(idx % 3, weight=1)

    def insert_emoji(self, emoji):
        self.entryMsg.insert(END, f" {emoji} ")
        if self.emoji_window and self.emoji_window.winfo_exists():
            self.emoji_window.destroy()

    #canvas
    def open_drawing_canvas(self):
        self.drawing_window = Toplevel(self.Window)
        self.drawing_window.title("Draw a digit (0-9)")
        self.drawing_window.geometry("300x500")
        self.canvas = Canvas(self.drawing_window, bg="black", width=280, height=280)
        self.canvas.pack(pady=10)

        self.image1 = Image.new("L", (280, 280), "black")
        self.draw = ImageDraw.Draw(self.image1)

        self.canvas.bind("<B1-Motion>", self.paint)

        btn_frame = Frame(self.drawing_window)
        btn_frame.pack(pady=5)

        Button(btn_frame, text="Recognize", command=self.recognize_drawing).grid(row=0, column=0, padx=5)
        Button(btn_frame, text="Clear", command=self.clear_canvas).grid(row=0, column=1, padx=5)
        Button(btn_frame, text="Close", command=self.drawing_window.destroy).grid(row=0, column=2, padx=5)

    def paint(self, event):
        x1, y1 = (event.x - 8), (event.y - 8)
        x2, y2 = (event.x + 8), (event.y + 8)
        self.canvas.create_oval(x1, y1, x2, y2, fill="white", outline="white")
        self.draw.ellipse([x1, y1, x2, y2], fill="white")

    def clear_canvas(self):
        self.canvas.delete("all")
        self.image1 = Image.new("L", (280, 280), "black")  # 重新创建图像
        self.draw = ImageDraw.Draw(self.image1)  # 重新创建绘图对象
        self.draw.rectangle([0, 0, 280, 280], fill="black")


    def recognize_drawing(self):
        
        try:
            # 图像预处理
            image = self.image1.resize((28, 28))
            image = ImageOps.invert(image)
            image_np = np.array(image, dtype=np.float32) / 255.0
            image_np = (image_np - 0.1307) / 0.3081  # 标准化
            image_data = image_np.tolist()  # 转换为列表，方便 JSON 序列化

            # 发送消息到 server
            msg = json.dumps({"action": "recognize", "image": image_data})
            self.send(msg)        
        except Exception as e:
            print(e)
               


    def proc(self):
        # print(self.msg)
        while True:
            try:
                if self.socket is None:
                    continue
                time.sleep(1)
                # 判断服务器是否连接中
                read, write, error = select.select([self.socket], [], [], 0)
                peer_msg = []
                if self.socket in read:
                    peer_msg = self.recv()
                if len(self.my_msg) > 0:
                    self.system_msg += self.sm.proc(self.my_msg, peer_msg)
                    self.my_msg = ""
                    self.add_txt(self.system_msg)
                elif len(peer_msg) > 0:
                    peer_obj = eval(peer_msg)
                    if peer_obj.get('action') is not None:
                        action = peer_obj['action']
                        status = peer_obj['status']
                        """
                        客户端接受信息规范化， 根据action来判断处理消息头内容
                        """
                        # 图片识别
                        if action == "recognize" :
                            if status == "success":
                                self.add_txt(f"识别的数字是:{peer_obj['digit']}")
                            else:
                                self.add_txt(f"识别失败:{peer_obj['digit']}")
                        elif action == "xxxx":
                            pass
                        
            except Exception as e:
                print(f"Error in proc: {e}")
                break

    def add_txt(self, txt_msg):
        self.textCons.config(state=NORMAL)
        self.textCons.insert(END, txt_msg + "\n\n")
        self.textCons.config(state=DISABLED)
        self.textCons.see(END)


    def run(self):
        self.login()
# create a GUI class object
if __name__ == "__main__": 
    g = GUI()
