# -*- coding: utf-8 -*-

import pickle
import os

class Index:
    def __init__(self, name):
        self.name = name
        self.msgs = []
        self.index = {}
        self.total_msgs = 0
        self.total_words = 0

    def get_total_words(self):
        return self.total_words
        
    def get_msg_size(self):
        return self.total_msgs
        
    def get_msg(self, n):
        return self.msgs[n]
        
    def add_msg(self, m):
        self.msgs.append(m)
        self.total_msgs += 1
        
    def add_msg_and_index(self, m):
        self.add_msg(m)
        line_at = self.total_msgs - 1
        self.indexing(m, line_at)
 
    def indexing(self, m, l):
        words = m.split()
        self.total_words += len(words)
        for wd in words:
            if wd not in self.index:
                self.index[wd] = [l,]
            else:
                self.index[wd].append(l)
                                     
    def search(self, term):
        msgs = []
        if (term in self.index.keys()):
            indices = self.index[term]
            msgs = [(i, self.msgs[i]) for i in indices]
        return msgs



class PIndex(Index):
            def __init__(self, name):
                super().__init__(name)
                # 获取当前脚本所在目录
                script_dir = os.path.dirname(os.path.abspath(__file__))
                # 构建 roman.txt.pk 的绝对路径
                roman_path = os.path.join(script_dir, 'roman.txt.pk')

                # 加载 roman.txt.pk
                with open(roman_path, 'rb') as f:
                    self.int2roman = pickle.load(f)

                self.load_poems()
                import os


        
def load_poems(self):
    try:
        # 指定编码并自动关闭文件
        with open(self.name, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            for line in lines:
                self.add_msg_and_index(line.rstrip())
    except FileNotFoundError:
        print(f"错误：文件 {self.name} 未找到！")
    except PermissionError:
        print(f"错误：无权限读取文件 {self.name}！")
    except UnicodeDecodeError:
        print(f"错误：文件 {self.name} 编码格式不支持！")
    except Exception as e:
        print(f"未知错误：{str(e)}")
    def get_poem(self, p):
        p_str = self.int2roman[p] + '.'
        p_next_str = self.int2roman[p + 1] + '.'
        temp = self.search(p_str)
        if temp:
            [(go_line, m)] = temp
        else:
            return []
        # in case of wrong number
        poem = []
        end = self.get_msg_size()
        while go_line < end:
            this_line = self.get_msg(go_line)
            if this_line == p_next_str:
                break
            poem.append(this_line)
            go_line += 1
        # poem = "\n".join(poem)
        return poem
    
if __name__ == "__main__":
    sonnets = PIndex("AllSonnets.txt")
    p3 = sonnets.get_poem(3)
    print(p3)
    s_love = sonnets.search("love")
    print(s_love)
