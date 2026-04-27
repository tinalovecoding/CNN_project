from chat_utils import *
import json

class ClientSM:
    def __init__(self, s):
        self.state = S_OFFLINE
        self.peer = ''
        self.me = ''
        self.out_msg = ''
        self.s = s
        self.digit = None
        self.current_image_data = None  # Store image data temporarily

    def set_state(self, state):
        self.state = state

    def get_state(self):
        return self.state

    def set_myname(self, name):
        self.me = name

    def get_myname(self):
        return self.me

    def set_image_data(self, image_data):
        """Set image data for recognition"""
        self.current_image_data = image_data

    def get_image_data(self):
        """Get image data for recognition"""
        return self.current_image_data

    def connect_to(self, peer):
        msg = json.dumps({"action":"connect", "target":peer})
        mysend(self.s, msg)
        response = json.loads(myrecv(self.s))
        if response["status"] == "success":
            self.peer = peer
            self.out_msg += 'You are connected with '+ self.peer + '\n'
            return (True)
        elif response["status"] == "busy":
            self.out_msg += 'User is busy. Please try again later\n'
        elif response["status"] == "self":
            self.out_msg += 'Cannot talk to yourself (sick)\n'
        else:
            self.out_msg += 'User is not online, try again later\n'
        return(False)

    def disconnect(self):
        msg = json.dumps({"action":"disconnect"})
        mysend(self.s, msg)
        self.out_msg += 'You are disconnected from ' + self.peer + '\n'
        self.peer = ''

    def proc(self, my_msg, peer_msg):
        self.out_msg = ''
        
#==============================================================================
# Once logged in, do a few things: get peer listing, connect, search
# And, of course, if you are so bored, just go
# This is event handling instate "S_LOGGEDIN"
#==============================================================================
        if self.state == S_LOGGEDIN:
            # todo: can't deal with multiple lines yet
            if len(my_msg) > 0:

                if my_msg == 'q':
                    self.out_msg += 'See you next time!\n'
                    self.state = S_OFFLINE

                elif my_msg == 'time':
                    mysend(self.s, json.dumps({"action":"time"}))
                    time_in = json.loads(myrecv(self.s))["results"]
                    self.out_msg += "Time is: " + time_in

                elif my_msg == 'who':
                    mysend(self.s, json.dumps({"action":"list"}))
                    logged_in = json.loads(myrecv(self.s))["results"]
                    self.out_msg += 'Here are all the users in the system:\n'
                    self.out_msg += logged_in

                elif my_msg[0] == 'c':
                    peer = my_msg[1:]
                    peer = peer.strip()
                    if self.connect_to(peer) == True:
                        self.state = S_CHATTING
                        self.out_msg += 'Connect to ' + peer + '. Chat away!\n\n'
                        self.out_msg += '-----------------------------------\n'
                    else:
                        self.out_msg += 'Connection unsuccessful\n'

                elif my_msg[0] == '?':
                    term = my_msg[1:].strip()
                    mysend(self.s, json.dumps({"action":"search", "target":term}))
                    search_rslt = json.loads(myrecv(self.s))["results"].strip()
                    if (len(search_rslt)) > 0:
                        self.out_msg += search_rslt + '\n\n'
                    else:
                        self.out_msg += '\'' + term + '\'' + ' not found\n\n'

                elif my_msg[0] == 'p' and len(my_msg) > 1 and my_msg[1:].strip().isdigit():
                    poem_idx = my_msg[1:].strip()
                    mysend(self.s, json.dumps({"action":"poem", "target":poem_idx}))
                    poem = json.loads(myrecv(self.s))["results"]
                    if (len(poem) > 0):
                        self.out_msg += poem + '\n\n'
                    else:
                        self.out_msg += 'Sonnet ' + poem_idx + ' not found\n\n'

                # recognition---CNN
                elif my_msg == "recognize":
                    self.out_msg += "Sending image for recognition...\n"
                    image_data = self.get_image_data()
                    if image_data is not None:
                        msg = json.dumps({"action": "recognize", "image": image_data})
                        mysend(self.s, msg)
                        response = json.loads(myrecv(self.s))
                        if response["action"] == "recognize" and response.get("status") == "success":
                            self.out_msg += f"Recognized digit: {response['digit']}\n"
                        else:
                            self.out_msg += f"[recognition fails: {response.get('digit', 'unknown error')}]\n"
                    else:
                        self.out_msg += "[No image data available]\n"

                else:
                    self.out_msg += menu

            if len(peer_msg) > 0:
                try:
                    peer_msg = json.loads(peer_msg)
                    if peer_msg["action"] == "connect":
                        self.peer = peer_msg["from"]
                        self.out_msg += 'Request from ' + self.peer + '\n'
                        self.out_msg += 'You are connected with ' + self.peer
                        self.out_msg += '. Chat away!\n\n'
                        self.out_msg += '------------------------------------\n'
                        self.state = S_CHATTING
                except json.JSONDecodeError:
                    # Not JSON, ignore
                    pass

#==============================================================================
# Start chatting, 'bye' for quit
# This is event handling instate "S_CHATTING"
#==============================================================================
        elif self.state == S_CHATTING:
            if len(my_msg) > 0:     # my stuff going out
                if my_msg == 'bye':
                    self.disconnect()
                    self.state = S_LOGGEDIN
                    self.peer = ''
                elif my_msg == 'q':
                    self.out_msg += 'See you next time!\n'
                    self.state = S_OFFLINE
                else:
                    mysend(self.s, json.dumps({"action":"exchange", "from":"[" + self.me + "]", "message":my_msg}))
                
                # Handle commands even while chatting
                if my_msg == 'time':
                    mysend(self.s, json.dumps({"action":"time"}))
                    time_in = json.loads(myrecv(self.s))["results"]
                    self.out_msg += "Time is: " + time_in

                elif my_msg == 'who':
                    mysend(self.s, json.dumps({"action":"list"}))
                    logged_in = json.loads(myrecv(self.s))["results"]
                    self.out_msg += 'Here are all the users in the system:\n'
                    self.out_msg += logged_in

                elif my_msg[0] == '?' and len(my_msg) > 1:
                    term = my_msg[1:].strip()
                    mysend(self.s, json.dumps({"action":"search", "target":term}))
                    search_rslt = json.loads(myrecv(self.s))["results"].strip()
                    if (len(search_rslt)) > 0:
                        self.out_msg += search_rslt + '\n\n'
                    else:
                        self.out_msg += '\'' + term + '\'' + ' not found\n\n'

                elif my_msg[0] == 'p' and len(my_msg) > 1 and my_msg[1:].strip().isdigit():
                    poem_idx = my_msg[1:].strip()
                    mysend(self.s, json.dumps({"action":"poem", "target":poem_idx}))
                    poem = json.loads(myrecv(self.s))["results"]
                    if (len(poem)) > 0:
                        self.out_msg += poem + '\n\n'
                    else:
                        self.out_msg += 'Sonnet ' + poem_idx + ' not found\n\n'

                elif my_msg == "recognize":
                    self.out_msg += "Sending image for recognition...\n"
                    image_data = self.get_image_data()
                    if image_data is not None:
                        msg = json.dumps({"action": "recognize", "image": image_data})
                        mysend(self.s, msg)
                        response = json.loads(myrecv(self.s))
                        if response["action"] == "recognize" and response.get("status") == "success":
                            self.out_msg += f"Recognized digit: {response['digit']}\n"
                        else:
                            self.out_msg += f"[recognition fails: {response.get('digit', 'unknown error')}]\n"
                    else:
                        self.out_msg += "[No image data available]\n"
                
            if len(peer_msg) > 0:    # peer's stuff, coming in
                try:
                    peer_msg = json.loads(peer_msg)
                    if peer_msg["action"] == "connect":
                        self.out_msg += "(" + peer_msg["from"] + " joined)\n"
                    elif peer_msg["action"] == "disconnect":
                        self.state = S_LOGGEDIN
                        self.out_msg += menu
                    elif peer_msg["action"] == "exchange":
                        self.out_msg += peer_msg["from"] + peer_msg["message"] + "\n"
                except json.JSONDecodeError:
                    # Not JSON, treat as plain text
                    if peer_msg.strip():
                        self.out_msg += peer_msg + "\n"

            # Display the menu again when back to logged in
            if self.state == S_LOGGEDIN:
                self.out_msg += menu
#==============================================================================
# invalid state
#==============================================================================
        else:
            self.out_msg += 'How did you wind up here??\n'
            print_state(self.state)

        return self.out_msg