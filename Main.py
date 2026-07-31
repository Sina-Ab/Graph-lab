import random, sys, os, pygame, string,json
from pygame.locals import *
import Dijkstra

pygame.init()

FPS = 200
WINWIDTH = 900
WINHEIGHT = 600
WHITE = (255, 255, 255)
YELLOW = (240, 140, 0)
GRAY = (180,180,180)
NAVY = (0,0,128)
BGCOLOR = WHITE
PRIMARYCOLOR = YELLOW
SECONDRYCOLOR = NAVY
THIRDCOLOR = GRAY
SCALE = 0.5
mode = 0
Save_slot = 1
Load_slot = 1
Save_created = False
Changed = False
algorithem_phase = 0
help_show = True

base_path = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
save_path = os.path.join(base_path, 'DATA/Save')
font_path = f'{base_path}\\DATA\\Font\\Excalifont-Regular.ttf'
image_path = f'{base_path}\\DATA\\Assets'

mode_list = ["[Node Add/Del]","[Node move]","[Edge Add/Del]","[Weight edit]","[RUN]"]
mode_list_help = [["[LMB] Add","[RMB] Del","[M] Change mode","[S] Save","[L] Load","[C] Clear","[H] toggle Help"],
                  [" Drag nodes to move","[M] Change mode","[S] Save","[L] Load","[C] Clear","[H] toggle Help"],
                  ["[LMB] Select nodes","[E] Add/Del edge","[M] Change mode","[S] Save","[L] Load","[C] Clear","[H] toggle Help"],
                  ["[LMB] Select nodes","[E] Edit weight","[Enter] to save weight","[M] Change mode","[S] Save","[L] Load","[C] Clear","[H] toggle Help"],
                  ["[LMB] Select start node","[Space] Start the Alg","[M] Change mode","[S] Save","[L] Load","[C] Clear","[H] toggle Help"],
                  ["[Space] Step","[M] Change mode","[S] Save","[L] Load","[C] Clear","[H] toggle Help"],
                  ["[LMB] Select node to Show path","[M] Change mode","[S] Save","[L] Load","[C] Clear","[H] toggle Help"]]

nodes_to_render = []
nodes_selected = []
node_attached = None
text_input = [False,None,None,None]

node_font = pygame.font.Font(font_path, 30)
mode_font = pygame.font.Font(font_path, 20)
weight_font = pygame.font.Font(font_path, 20)
text_input_font = pygame.font.Font(font_path, 30)
help_font = pygame.font.Font(font_path, 15)
cost_font = pygame.font.Font(font_path, 20)

IMAGESDICT = {'node': pygame.image.load(f'{image_path}\\node.png'),
              'node_selcted': pygame.image.load(f'{image_path}\\node_selected.png'),
              'start_node': pygame.image.load(f'{image_path}\\start_node.png')}

for i in IMAGESDICT:
    W = IMAGESDICT[i].get_width()*SCALE
    H = IMAGESDICT[i].get_height()*SCALE
    image = pygame.transform.scale(IMAGESDICT[i],(W,H))
    IMAGESDICT[i] = image

##################################################################################
class Node:
    def __init__(self,name,pos):
        self.pos = pos
        self.width = IMAGESDICT["node"].get_width()
        self.name = name
        self.selected = False
        self.attached = False
        self.mouse_pos = pos
        self.nodes_c={}

        self.cost = float('inf')
        self.is_known = False
        self.path = None
        self.is_start_node = False

        self.highlight_path = False

    def render_node(self):
        pos = (self.pos[0]-(self.width/2),self.pos[1]-(self.width/2))
        text_surface2 = None
        if algorithem_phase != 0:
            if self.is_start_node:
                text_surface2 = cost_font.render("Start", True, SECONDRYCOLOR)
            else:
                text_surface2 = cost_font.render(str(self.cost), True, SECONDRYCOLOR)

        text_surface = node_font.render(self.name, True, PRIMARYCOLOR)
        if self.selected == False:
            if not self.is_known and algorithem_phase == 1:
                IMAGESDICT['node'].set_alpha(50)
            else:
                IMAGESDICT['node'].set_alpha(255)
            DISPLAYSURF.blit(IMAGESDICT['node'],pos)
            DISPLAYSURF.blit(text_surface,(self.pos[0]-12,self.pos[1]-16))
            if text_surface2: DISPLAYSURF.blit(text_surface2,(self.pos[0],self.pos[1]))
        if self.selected == True:
            if self.attached:
                self.pos = self.mouse_pos
                m_pos = (self.mouse_pos[0]-(self.width/2),self.mouse_pos[1]-(self.width/2))
                DISPLAYSURF.blit(IMAGESDICT["node_selcted"],m_pos)
                if text_surface2: DISPLAYSURF.blit(text_surface2,(self.pos[0],self.pos[1]))
                DISPLAYSURF.blit(text_surface,(self.mouse_pos[0]-12,self.mouse_pos[1]-16))
            else:
                DISPLAYSURF.blit(IMAGESDICT["node_selcted"],pos)
                DISPLAYSURF.blit(text_surface,(self.pos[0]-12,self.pos[1]-16))
                if text_surface2: DISPLAYSURF.blit(text_surface2,(self.pos[0],self.pos[1]))


    def render_edge(self):
        if len(self.nodes_c)!=0:
            for node_i in self.nodes_c.keys():
                if algorithem_phase == 2:
                    pygame.draw.line(DISPLAYSURF, THIRDCOLOR, self.pos, node_i.pos, 10)
                else:
                    pygame.draw.line(DISPLAYSURF, THIRDCOLOR, self.pos, node_i.pos, 10)
                if self.highlight_path and not self.is_start_node:
                    pygame.draw.line(DISPLAYSURF, SECONDRYCOLOR, self.pos, self.path.pos, 15)
                    if self.path.is_start_node == False:
                        self.path.highlight_path = True

                text_surface = weight_font.render(str(self.nodes_c[node_i]), True, SECONDRYCOLOR)
                DISPLAYSURF.blit(text_surface,(abs(self.pos[0] + node_i.pos[0])/2,abs(self.pos[1] + node_i.pos[1])/2))

    def render_Highlight(self):
        if self.highlight_path and not self.is_start_node and self.path != "NoPath":
            pygame.draw.line(DISPLAYSURF, SECONDRYCOLOR, self.pos, self.path.pos, 15)
            if self.path.is_start_node == False:
                 self.path.highlight_path = True

##################################################################################
def clear():
    global nodes_to_render,Save_created
    nodes_to_render = []
    Save_created = False

def search_node(name):
    global nodes_to_render
    for node_i in nodes_to_render:
        if node_i.name == name:
            return node_i

##################################################################################
def save(nodes_to_render):
    global Save_created,Save_slot
    data = {}

    for node in nodes_to_render:
        nodes_c_str = {}
        for node_c_i in node.nodes_c.keys(): # convert objects in nodes_c to str
            nodes_c_str[node_c_i.name] = node.nodes_c[node_c_i]
        data[node.name] = {"pos":node.pos,"nodes_connected":nodes_c_str} #creates json in data


    while True:
        if not os.path.isfile(f"{save_path}\\Graph{Save_slot}.json") or Save_created: # checks if save slot already used
            with open(f"{save_path}\\Graph{Save_slot}.json", "w") as f:
                json.dump(data, f, indent=4)
            print("Data successfully saved to output.json")
            Save_created = True
            break
        else: Save_slot += 1


def load():
    global Load_slot,Save_slot,Save_created
    try:
        with open(f"{save_path}\\Graph{Load_slot}.json", 'r') as file:
            data = json.load(file)
            print(data)
            Save_slot = Load_slot
            number_of_slots = 1
            while True:
                if os.path.isfile(f"{save_path}\\Graph{number_of_slots}.json"):
                    number_of_slots += 1
                else:
                    number_of_slots -= 1
                    break
            print(Load_slot,number_of_slots)
            if Load_slot == number_of_slots:
                Load_slot = 1
            else:
                Load_slot += 1

        clear()
        Save_created = True
        for node_i in data.keys():
            node = Node(node_i,(data[node_i]["pos"][0],data[node_i]["pos"][1]))
            nodes_to_render.append(node)

        for node_i in data.keys():
            node_i_obj = search_node(node_i)
            nodes_c_data = {}
            for i in data[node_i]["nodes_connected"].keys():
                node_i_obj.nodes_c[search_node(i)] = data[node_i]["nodes_connected"][i]
    except:
        pass




##################################################################################
def all_nodes_deselect():
    global nodes_to_render,nodes_selected
    for node_i in nodes_to_render:
        node_i.selected = False
        node_i.attached = False
        node_i.highlight_path = False
    nodes_selected = []

################################################################################## mode0
def add_node(x,y):
    global nodes_to_render
    flag = False
    for node_i in nodes_to_render:
        if abs(x-node_i.pos[0]) < 70 and abs(y-node_i.pos[1]) <50:
            flag = True

    if flag==False:
        if len(nodes_to_render) < 21:
            node = Node(string.ascii_uppercase[len(nodes_to_render)],(x,y))
            nodes_to_render.append(node)

def del_node(x,y):
    global nodes_to_render
    for node_i in nodes_to_render:
        if abs(x-node_i.pos[0]) < 30 and abs(y-node_i.pos[1]) < 30:
            if node_i.name == string.ascii_uppercase[len(nodes_to_render)-1]:
                for node_i_i in nodes_to_render:
                    if node_i in node_i_i.nodes_c:
                        node_i_i.nodes_c.pop(node_i)
                nodes_to_render.remove(node_i)

################################################################################### mode1
def node_select_attach(x,y):
    for node_i in nodes_to_render:
        if abs(x-node_i.pos[0]) < 30 and abs(y-node_i.pos[1]) < 30:
            node_i.selected = True
            node_i.attached = True
            nodes_selected.append(node_i)
            return node_i

def node_deselect_deattach(node):
    node.selected = False
    node.attached = False
    node.pos = node.mouse_pos
    nodes_selected.remove(node)
################################################################################### mode2,3
def node_select(x,y,max_selection):
    for node_i in nodes_to_render:
        if abs(x-node_i.pos[0]) < 30 and abs(y-node_i.pos[1]) < 30:
            if node_i.selected == True:
                node_i.selected = False
                nodes_selected.remove(node_i)
            elif node_i.selected == False:
                node_i.selected = True
                if len(nodes_selected) < max_selection:
                    nodes_selected.append(node_i)
                else:
                    nodes_selected[0].selected = False
                    nodes_selected.pop(0)
                    nodes_selected.append(node_i)

def add_edge(node1,node2):
    if node2 in node1.nodes_c and node1 in node2.nodes_c:
        node1.nodes_c.pop(node2)
        node2.nodes_c.pop(node1)
    else:
        node1.nodes_c[node2] = 5
        node2.nodes_c[node1] = 5

def edit_weight(node1,node2):
    global text_input
    text_input = [True,node1,node2,str(node1.nodes_c[node2])]
################################################################################### mode4
def run_dijkstra():
    global nodes_to_render,algorithem_phase,dijkstra,nodes_selected
    if algorithem_phase == 0:
        if len(nodes_selected):
            dijkstra = Dijkstra.Dijkstra(nodes_to_render)
            algorithem_phase = 1
            dijkstra.begin(nodes_selected[0].name)
            nodes_selected[0].is_start_node = True
    elif algorithem_phase == 1:
        all_nodes_deselect()
        out = dijkstra.step()
        if out == 0:
            print("algorithem Ended")
            algorithem_phase = 2


def reset_dijkstra():
    global nodes_to_render,algorithem_phase
    for node_i in nodes_to_render:
        node_i.cost = float('inf')
        node_i.is_known = False
        node_i.path = None
        node_i.is_start_node = False
        node_i.highlight_path = False
    algorithem_phase = 0

################################################################################### event_handler
def event_handler(event):
    global mode,mode_list,nodes_selected,node_attached,text_input,Changed,algorithem_phase,help_show
    x,y = pygame.mouse.get_pos()
    if node_attached:
        node_attached.mouse_pos=(x,y)

    if event.type == MOUSEBUTTONDOWN:
        if event.button == 1:
            if mode == 0:
                add_node(x,y)
                Changed = True
            elif mode == 1:
                node_attached = node_select_attach(x,y)
                Changed = True
            elif mode == 2:
                node_select(x,y,2)
            elif mode == 3:
                node_select(x,y,2)
            elif mode == 4:
                if algorithem_phase == 0:
                    node_select(x,y,1)
                if algorithem_phase == 2:
                    all_nodes_deselect()
                    node_select(x,y,1)
                    if len(nodes_selected) != 0:
                        nodes_selected[0].highlight_path = True
        if event.button == 3:
            if mode ==0:
                del_node(x,y)
                Changed = True

    if event.type == MOUSEBUTTONUP:
        if mode == 1:
            if len(nodes_selected) == 1:
                node_deselect_deattach(nodes_selected[0])
                Changed = True
                node_attached = None

    if event.type == KEYDOWN:
        if text_input[0]:
            if event.key == pygame.K_RETURN:
                if text_input[3].isdigit():
                    text_input[0] = False
                    text_input[1].nodes_c[text_input[2]] = text_input[3]
                    text_input[2].nodes_c[text_input[1]] = text_input[3]
                    Changed = True

            elif event.key == pygame.K_BACKSPACE:
                text_input[3] = text_input[3][:-1]
            else:
                text_input[3] += event.unicode

        else:
            if event.key == K_m:
                all_nodes_deselect()
                reset_dijkstra()
                if mode < len(mode_list)-1:
                    mode += 1

                else:
                    mode = 0

            if event.key == K_e:
                if mode == 2 and len(nodes_selected) == 2:
                    add_edge(nodes_selected[0],nodes_selected[1])
                    Changed = True
                elif mode == 3 and len(nodes_selected) == 2:
                    if nodes_selected[1] in nodes_selected[0].nodes_c.keys():
                        edit_weight(nodes_selected[0],nodes_selected[1])
                        Changed = True

            if event.key == K_s:
                save(nodes_to_render)
                Changed = False

            if event.key == K_l:
                load()
                Changed = False

            if event.key == K_c:
                clear()
                Changed = False

            if event.key == K_r:
                reset_dijkstra()

            if event.key == K_h:
                help_show = not help_show

            if event.key == K_SPACE:
                if mode == 4:
                    run_dijkstra()

################################################################################### render
def render_save_overlay():
    global Save_created,Save_slot,Changed,algorithem_phase
    if Save_created:
        if Changed:
            text_surface = mode_font.render(f"Graph{Save_slot}(Unsaved)", True, SECONDRYCOLOR)
        else:
            text_surface = mode_font.render(f"Graph{Save_slot}", True, SECONDRYCOLOR)
    else:
        text_surface = mode_font.render(f"Untiteled", True, SECONDRYCOLOR)
    DISPLAYSURF.blit(text_surface,(0,WINHEIGHT-20))

def render_mode_overlay():
    text_surface = mode_font.render(mode_list[mode], True, SECONDRYCOLOR)
    DISPLAYSURF.blit(text_surface,(0,0))
    y = 25
    if help_show:
        for help_i in mode_list_help[mode+algorithem_phase]:
            helpsurf = help_font.render(help_i, True, PRIMARYCOLOR)
            DISPLAYSURF.blit(helpsurf,(0,y))
            y += 20


def render_text_input():
    global text_input
    text_surface = text_input_font.render(f"{text_input[1].name}-{text_input[2].name}: {text_input[3]}", True, SECONDRYCOLOR)
    DISPLAYSURF.blit(text_surface,(430,20))

def screen_render():
    global nodes_to_render,text_input
    for node in nodes_to_render:
        node.render_edge()
    for node in nodes_to_render:
        node.render_Highlight()
    for node in nodes_to_render:
        node.render_node()

    render_mode_overlay()
    render_save_overlay()
    if text_input[0]==True:
        render_text_input()

################################################################################### main
def Setup():
    global DISPLAYSURF
    DISPLAYSURF = pygame.display.set_mode((WINWIDTH, WINHEIGHT))
    pygame.display.set_caption('Graph Editor')
    pygame.display.set_icon(IMAGESDICT["node"])
    DISPLAYSURF.fill(BGCOLOR)

def Terminate():
    pygame.quit()
    sys.exit()

def main():
    Setup()

    while True:
        DISPLAYSURF.fill(BGCOLOR)
        screen_render()

        for event in pygame.event.get():
            event_handler(event)
            if event.type == QUIT:
                Terminate()
            if event.type == KEYDOWN:
                if event.key == K_ESCAPE:
                    Terminate()
        pygame.display.update()
        pygame.time.Clock().tick(FPS)

main()
