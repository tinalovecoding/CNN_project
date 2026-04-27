import time
import socket
import select
import sys
import string
import indexer
import json
import pickle as pkl
from chat_utils import *
import chat_group as grp

# Comment out PyTorch imports for now - will enable when model is available
# import torch
# import torch.nn as nn
# from torchvision import transforms
# from PIL import Image
# import numpy as np

# LeNet-5 model definition - commented out
# class LeNet5(nn.Module):
#     def __init__(self):
#         super(LeNet5, self).__init__()
#         self.conv1 = nn.Conv2d(1, 6, 5, padding=2)
#         self.pool = nn.MaxPool2d(2, 2)
#         self.conv2 = nn.Conv2d(6, 16, 5)
#         self.fc1 = nn.Linear(16 * 5 * 5, 120)
#         self.fc2 = nn.Linear(120, 84)
#         self.fc3 = nn.Linear(84, 10)
# 
#     def forward(self, x):
#         x = self.pool(torch.relu(self.conv1(x)))
#         x = self.pool(torch.relu(self.conv2(x)))
#         x = x.view(-1, 16 * 5 * 5)
#         x = torch.relu(self.fc1(x))
#         x = torch.relu(self.fc2(x))
#         x = self.fc3(x)
#         return x


class Server:
    def __init__(self):
        self.new_clients = [] #list of new sockets of which the user id is not known
        self.logged_name2sock = {} #dictionary mapping username to socket
        self.logged_sock2name = {} # dict mapping socket to user name
        self.all_sockets = []
        self.group = grp.Group()
        #start server
        self.server=socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server.bind(SERVER)
        self.server.listen(5)
        self.all_sockets.append(self.server)
        #initialize past chat indices
        self.indices={}
        self.users={}
        # sonnet
        self.sonnet = indexer.PIndex("AllSonnets.txt")

        # Comment out LeNet initialization for now
        # self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        # self.model = LeNet5().to(self.device)
        # self.model.load_state_dict(torch.load('lenet5_mnist.pth', map_location=self.device))
        # self.model.eval()
        
        # the data
        # self.transform = transforms.Compose([
        #     transforms.ToTensor(),
        #     transforms.Normalize((0.1307,), (0.3081,))
        # ])

    def new_client(self, sock):
        #add to all sockets and to new clients
        print('new client...')
        sock.setblocking(0)
        self.new_clients.append(sock)
        self.all_sockets.append(sock)

    def login(self, sock):
        #read the msg that should have login code plus username
        try:
            msg = json.loads(myrecv(sock))
            print("login:", msg)
            if len(msg) > 0:
                if msg["action"] == "login":
                    name = msg["name"]
                    password = msg["password"]
                    
                    if self.verify_credentials(name, password):
                        if self.group.is_member(name) != True:
                            #move socket from new clients list to logged clients
                            self.new_clients.remove(sock)
                            #add into the name to sock mapping
                            self.logged_name2sock[name] = sock
                            self.logged_sock2name[sock] = name
                            #load chat history of that user
                            if name not in self.indices.keys():
                                try:
                                    self.indices[name]=pkl.load(open(name+'.idx','rb'))
                                except (IOError, EOFError, pickle.PickleError): #chat index does not exist, then create one
                                    self.indices[name] = indexer.Index(name)
                            print(name + ' logged in')
                            self.group.join(name)
                            mysend(sock, json.dumps({"action":"login", "status":"ok"}))
                        else: #a client under this name has already logged in
                            mysend(sock, json.dumps({"action":"login", "status":"duplicate"}))
                            print(name + ' duplicate login attempt')
                    else:
                        mysend(sock, json.dumps({"action":"login", "status": "auten_fail"}))
                        print(name+" authentication failed")
                else:
                    print ('wrong code received')
            else: #client died unexpectedly
                self.logout(sock)
        except Exception as e:
            print(f"Login error: {e}")
            self.all_sockets.remove(sock)

    #check the password
    def verify_credentials(self,name,password):
        if name in self.users:
            return self.users[name] == password
        else:
            # 如果用户不存在，可以选择直接添加新用户
            print(f"Adding new user: {name}")
            self.users[name] = password
            return True

    def logout(self, sock):
        #remove sock from all lists
        name = self.logged_sock2name[sock]
        # Save index before deleting
        try:
            pkl.dump(self.indices[name], open(name + '.idx','wb'))
        except Exception as e:
            print(f"Error saving index for {name}: {e}")
        del self.indices[name]
        del self.logged_name2sock[name]
        del self.logged_sock2name[sock]
        self.all_sockets.remove(sock)
        self.group.leave(name)
        sock.close()

    # Comment out LENET recognition for now
    # def recognize_digit(self, image_data):
    #     try:
    #         if not isinstance(image_data, np.ndarray):
    #             raise ValueError("Image data must be a numpy array")
    #         if image_data.shape != (28, 28):
    #             raise ValueError(f"Image must be 28x28 pixels, but got shape {image_data.shape}")
    #         if image_data.ndim != 2:
    #             raise ValueError("Image must be grayscale (single channel)")
    #         if image_data.dtype != np.uint8:
    #             if np.max(image_data) <= 1.0:
    #                 image_data = (image_data * 255).astype(np.uint8)
    #             else:
    #                 image_data = image_data.astype(np.uint8)
    #         image = Image.fromarray(image_data, mode='L')
    #         image_tensor = self.transform(image)       
    #         image_tensor = image_tensor.unsqueeze(0)   
    #         image_tensor = image_tensor.to(self.device) 
    #         with torch.no_grad():
    #             output = self.model(image_tensor)
    #             _, predicted = torch.max(output, 1)
    #         return True, predicted.item()
    #     except Exception as e:
    #         print(f"Error in recognize_digit: {e}")
    #         return False, f"Error: {e}"

#==============================================================================
# main command switchboard
#==============================================================================
    def handle_msg(self, from_sock):
        #read msg code
        msg = myrecv(from_sock)
        if len(msg) > 0:
#==============================================================================
# handle connect request
#==============================================================================
            msg = json.loads(msg)
            if msg["action"] == "connect":
                to_name = msg["target"]
                from_name = self.logged_sock2name[from_sock]
                if to_name == from_name:
                    msg = json.dumps({"action":"connect", "status":"self"})
                # connect to the peer
                elif self.group.is_member(to_name):
                    to_sock = self.logged_name2sock[to_name]
                    self.group.connect(from_name, to_name)
                    the_guys = self.group.list_me(from_name)
                    msg = json.dumps({"action":"connect", "status":"success"})
                    for g in the_guys[1:]:
                        to_sock = self.logged_name2sock[g]
                        mysend(to_sock, json.dumps({"action":"connect", "status":"request", "from":from_name}))
                else:
                    msg = json.dumps({"action":"connect", "status":"no-user"})
                mysend(from_sock, msg)
#==============================================================================
# handle messeage exchange: one peer for now. will need multicast later
#==============================================================================
            elif msg["action"] == "exchange":
                from_name = self.logged_sock2name[from_sock]
                the_guys = self.group.list_me(from_name)
                #said = msg["from"]+msg["message"]
                said2 = text_proc(msg["message"], from_name)
                self.indices[from_name].add_msg_and_index(said2)
                for g in the_guys[1:]:
                    to_sock = self.logged_name2sock[g]
                    self.indices[g].add_msg_and_index(said2)
                    mysend(to_sock, json.dumps({"action":"exchange", "from":msg["from"], "message":msg["message"]}))
#==============================================================================
#                 listing available peers
#==============================================================================
            elif msg["action"] == "list":
                from_name = self.logged_sock2name[from_sock]
                msg = self.group.list_all()
                mysend(from_sock, json.dumps({"action":"list", "results":msg}))
#==============================================================================
#             retrieve a sonnet
#==============================================================================
            elif msg["action"] == "poem":
                poem_indx = int(msg["target"])
                from_name = self.logged_sock2name[from_sock]
                print(from_name + ' asks for ', poem_indx)
                poem = self.sonnet.get_poem(poem_indx)
                poem = '\n'.join(poem).strip()
                print('here:\n', poem)
                mysend(from_sock, json.dumps({"action":"poem", "results":poem}))
#==============================================================================
#                 time
#==============================================================================
            elif msg["action"] == "time":
                ctime = time.strftime('%d.%m.%y,%H:%M', time.localtime())
                mysend(from_sock, json.dumps({"action":"time", "results":ctime}))
#==============================================================================
#                 search
#==============================================================================
            elif msg["action"] == "search":
                term = msg["target"]
                from_name = self.logged_sock2name[from_sock]
                print('search for ' + from_name + ' for ' + term)
                search_results = self.indices[from_name].search(term)
                search_rslt = '\n'.join([x[-1] for x in search_results])
                print('server side search: ' + search_rslt)
                mysend(from_sock, json.dumps({"action":"search", "results":search_rslt}))
#==============================================================================
# CNN recognition - Temporarily disabled
#==============================================================================
            elif msg["action"] == "recognize":
                # Send back a message that recognition is not available
                mysend(from_sock, json.dumps({"action": "recognize", "status": "failure", "digit": "Recognition feature temporarily disabled"}))

        else:
            #client died unexpectedly
            self.logout(from_sock)

#==============================================================================
# main loop, loops *forever*
#==============================================================================
    def run(self):
        print ('starting server...')
        while(1):
            try:
                read,write,error=select.select(self.all_sockets,[],[])
                print('checking logged clients..')
                for logc in list(self.logged_name2sock.values()):
                    if logc in read:
                        self.handle_msg(logc)
                print('checking new clients..')
                for newc in self.new_clients[:]:
                    if newc in read:
                        self.login(newc)
                print('checking for new connections..')
                if self.server in read :
                    #new client request
                    sock, address=self.server.accept()
                    self.new_client(sock)
            except KeyboardInterrupt:
                print("\nServer shutting down...")
                break
            except Exception as e:
                print(f"Server error: {e}")

def main():
    server=Server()
    server.run()

if __name__ == "__main__":
    main()