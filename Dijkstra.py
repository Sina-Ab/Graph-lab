import time

current_node = None



class Node:
    def __init__(self, name):
        self.nodes_c = {}
        self.name = name
        self.cost = float('inf')
        self.is_known = False
        self.path = None


class Dijkstra:
    def __init__(self,nodes):
        self.nodes = nodes

    def begin(self,start):
        global current_node
        for node in self.nodes:
            if node.name == start: 
                node.cost = 0
                current_node = node  
            if node.nodes_c == {}:
                node.is_known = True 
                node.path = "NoPath"      
        """
        while True:
            current_node.is_known = True
            flag = False
            for node in self.nodes:
                if node.is_known == False: 
                    flag = True
                    #print(i.name)
            if flag == False: break
            self.update_estimates(current_node)
            min_node = self.find_min_cost()
            current_node = min_node
        
            

        for node in self.nodes:
            print(node.name+":", node.cost)
            self.find_path(node)
        """

    def step(self):
        global current_node
        current_node.is_known = True
        current_node.selected = True
        flag = False
        for node in self.nodes:
            if node.is_known == False: 
                flag = True

        if flag == False: 
            #for node in self.nodes:
                #self.find_path(node)
            print(node.name,node.is_known,node.cost,node.path)
            current_node.selected = False
            return 0
        self.update_estimates(current_node)
        min_node = self.find_min_cost()
        current_node = min_node

    def update_estimates(self,current_node):
        for connected_node in current_node.nodes_c.keys():
            estimation = current_node.cost + int(current_node.nodes_c[connected_node])
            if estimation < connected_node.cost: 
                connected_node.cost = estimation
                connected_node.path = current_node

    def find_min_cost(self):
        min_node = Node("inf")
        for node in self.nodes:
            if (node.is_known == False and node.cost< min_node.cost): min_node = node
        return min_node
    
    def find_path(self,node):
        first_node = node
        path_list = []
        if node.path == "NoPath": print("NoPath")
        else:
            while True:
                path_list.append(node.name)
                if node.path == None: break
                node = node.path
            path_list = path_list[::-1]
            print(first_node.name+":",*path_list)


"""
A = Node("A")
B = Node("B")
C = Node("C")
D = Node("D")
E = Node("E")
F = Node("F")
G = Node("G")
H = Node("H")
A.nodes_c = {B:3,E:9}
B.nodes_c = {F:8,C:7,G:6}
C.nodes_c = {B:7}
D.nodes_c = {}
E.nodes_c = {A:9,G:2}
F.nodes_c = {B:8,H:4}
G.nodes_c = {B:6,E:2,H:2}
H.nodes_c = {F:4,G:2}

dijkstra = Dijkstra([A,B,C,D,E,F,G,H])
dijkstra.begin("A")
"""