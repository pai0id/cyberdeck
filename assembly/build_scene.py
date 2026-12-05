import math
import struct
from pathlib import Path

import bpy
from mathutils import Vector

root = Path(__file__).resolve().parents[1]
out = root / "assembly"
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.unit_settings.length_unit = "MILLIMETERS"

case_width = 126
port_offset = case_width - 110
screen_offset = port_offset / 2

def vec(point):
    return Vector(point) * 0.001

def collection(name):
    group = bpy.data.collections.new(name)
    scene.collection.children.link(group)
    return group

storage = collection("09 · Лоток Wi-Fi/BT и адаптер")
housing = collection("01 · Корпус и крепление Xiaomi")
partition = collection("08 · Съёмная перегородка")
front = collection("02 · Лицевая рамка")
computer = collection("03 · ROCK Pi 4A, eMMC и радиатор")
display = collection("04 · Sharp и акрил")
keys = collection("05 · Клавиатура")
power = collection("06 · Пауэрбанк")
wiring = collection("07 · Провода SPI и USB-C")

def material(name, rgba, metal=0.0, roughness=0.4):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = rgba
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = rgba
    shader.inputs["Alpha"].default_value = rgba[3]
    shader.inputs["Metallic"].default_value = metal
    shader.inputs["Roughness"].default_value = roughness
    if rgba[3] < 1:
        mat.surface_render_method = "BLENDED"
    return mat

case = material("Графитовый корпус", (0.05,0.075,0.105,1))
tray_mat = material("Лоток", (0.12,0.19,0.26,1))
face_mat = material("Матовая серая рамка", (0.20,0.25,0.31,1), roughness=0.55)
divider_mat = material("Перегородка", (0.19,0.28,0.34,1))
acrylic = material("Акрил 1,5 мм", (0.45,0.73,0.88,0.07), roughness=0.28)
green = material("Плата ROCK Pi", (0.025,0.23,0.13,1))
black = material("Корпус разъёма / микросхемы", (0.035,0.044,0.06,1))
steel = material("Корпус разъёмов", (0.55,0.61,0.67,1), 0.68)
aluminum = material("Радиатор", (0.43,0.50,0.53,1), 0.68)
gold = material("Контакты", (0.68,0.43,0.10,1), 0.65)
purple = material("Плата eMMC", (0.25,0.055,0.38,1))
lcd = material("Активная область LCD", (0.52,0.62,0.55,1))
silver = material("Корпус Xiaomi", (0.56,0.64,0.71,1), 0.32)
buyer = material("Клавиатура", (0.06,0.095,0.16,1))
buttons = material("Клавиши", (0.15,0.20,0.27,1))
accent = material("Акцентные клавиши USB", (0.014,0.18,0.36,1))
cable_mat = material("USB-C питание", (0.94,0.31,0.05,1))
rubber = material("Мягкие прокладки", (0.12,0.13,0.14,1))
magnet_mat = material("Магниты", (0.66,0.42,0.14,1), metal=0.65)
label_mat = material("Надписи", (0.77,0.82,0.86,1))

def register(obj, mat, group):
    for current in list(obj.users_collection):
        current.objects.unlink(obj)
    group.objects.link(obj)
    obj.data.materials.append(mat)
    return obj

def mesh(name, vertices, faces, mat, group):
    data = bpy.data.meshes.new(name)
    data.from_pydata([vec(v) for v in vertices], [], faces)
    data.update()
    obj = bpy.data.objects.new(name, data)
    return register(obj, mat, group)

slope = math.atan(5/147)
def on_face(p):
    x,y,d = p
    return x, y*math.cos(slope)+d*math.sin(slope), 29+y*math.sin(slope)-d*math.cos(slope)

def from_stl(filename, name, mat, group, transform=lambda p:p, folder=root/"print"):
    data = (folder/filename).read_bytes()
    vertex_ids = {}
    faces = []
    vertices = []
    total, = struct.unpack_from("<I", data, 80)
    for i in range(total):
        coords = struct.unpack_from("<9f", data, 96+50*i)
        face = []
        for j in (0,3,6):
            p = tuple(coords[j:j+3])
            if p not in vertex_ids:
                vertex_ids[p] = len(vertices)
                vertices.append(transform(p))
            face.append(vertex_ids[p])
        faces.append(face)
    return mesh(name, vertices, faces, mat, group)

def box(name, origin, size, mat, group, bevel=0.0, fit_face=False):
    shift_x = port_offset if group in (computer,power,wiring) else screen_offset if group == display else 0
    x, y, z = origin
    center = tuple(v + s/2 for v,s in zip((x+shift_x,y,z),size))
    bpy.ops.mesh.primitive_cube_add(size=1, location=vec(on_face(center) if fit_face else center))
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = vec(size)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if fit_face:
        obj.rotation_euler.x = slope
    if bevel:
        mod = obj.modifiers.new("Скругление", "BEVEL")
        mod.width = bevel*0.001
        mod.segments = 3
        mod = obj.modifiers.new("Нормали", "WEIGHTED_NORMAL")
        mod.keep_sharp = True
    return register(obj,mat,group)

def line(name, points, diameter, mat):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.resolution_u = 20
    curve.bevel_depth = diameter*0.0005
    curve.bevel_resolution = 3
    curve.use_fill_caps = True
    spline = curve.splines.new("BEZIER")
    spline.bezier_points.add(len(points)-1)
    for node, coord in zip(spline.bezier_points, points):
        node.co = vec(coord)
        node.handle_left_type = node.handle_right_type = "AUTO"
    obj = bpy.data.objects.new(name,curve)
    register(obj,mat,wiring)
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.convert(target="MESH")
    return obj

def label(name, text, p, size, group):
    font = bpy.data.curves.new(name, "FONT")
    font.body = text
    font.size = size*0.001
    font.extrude = 0.00001
    obj = bpy.data.objects.new(name,font)
    obj.location = vec(p)
    register(obj,label_mat,group)
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.convert(target="MESH")

from_stl("base.stl","Задняя половина v0.7.8",case,housing)
cover = from_stl("face.stl","Съёмная лицевая половина v0.7.8",face_mat,front,lambda p:on_face((126-p[0],p[1],p[2])))
from_stl("divider.stl","Прижимная перегородка",divider_mat,partition,
         lambda p:(123.15-p[0],p[1]+9,17.9-p[2]))
# Vertical M2.5 screw, inserted before the keyboard is taped down.
jx,jy,jz=on_face((63,38.4,8.4))
for title,diam,height,z in (("головка",5,1.5,jz-2.4+0.75),("стержень",2.5,4,jz-2.4-2)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=diam*0.0005,depth=height*0.001,
                                        location=vec((jx,jy,z)))
    register(bpy.context.object,steel,front).name="Центральный винт M2,5 × 4 · "+title
for px,py in ((33,17),(104,17),(33,63),(106,45)):
        box("Прокладка аккумулятора · 1,2 мм",
            (px,py,10.5),(9,7,1.2),rubber,partition,0.15)
for px,py in ((7.5,13),(33,79.8)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=.0025,depth=.0015,
                                        location=vec((px,py,17.25)))
    register(bpy.context.object,steel,partition).name="Винт перегородки M2,5"

usb_drawer = from_stl("dongle_drawer.stl","Боковой лоток Wi-Fi/BT",tray_mat,storage,
                      lambda p:(p[0]-2,p[1]+93.5,p[2]+4.5))
usb_body = box("Wi-Fi/BT · корпус", (4.3,107,6.2),(17,20,7),black,storage,0.85)
usb_plug = box("Wi-Fi/BT · USB-A", (6.75,95,6.75),(12.1,12.3,4.5),steel,storage,0.3)

for x, title, group in (
    (25.95,"Магнит в ящике Ø5 × 2",storage),
    (28.25,"Магнит в направляющей Ø5 × 2",housing),
):
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=.0025,depth=.002,
                                        location=vec((x,111.7,9.6)),
                                        rotation=(0,math.pi/2,0))
    magnet = register(bpy.context.object,magnet_mat,group)
    magnet.name = title
    if group == storage:
        drawer_magnet = magnet

for filename,title,mat in (("board","PCB и компоненты",green),("usb2","USB-A верхняя сборка",steel),
       ("usb3","USB-A нижняя сборка",steel),("ethernet","RJ45",steel),("hdmi","HDMI",steel),
       ("audio","Аудиоразъём",black),("usbc","USB-C",steel)):
    from_stl(filename+".stl","STEP 4B · "+title,mat,computer,folder=out/"step-meshes")
from_stl("button.stl","Толкатель Xiaomi",case,housing,
         lambda p:(125.8-p[2],22.6+p[0],7.6-p[1]))
box("GPIO · колодка 2×20", (26,132,13.1),(50.8,5.08,2.5),black,computer)
for i in range(20):
    for j in range(2):
        box("GPIO контакт",(26.99+i*2.54,132.97+j*2.54,15.6),(0.64,0.64,5.1),gold,computer)

box("RK3399 · нижняя сторона платы", (56,104,10.25),(15,15,1.25),black,computer)
box("Радиатор · основание 14×14×6", (56.5,104.5,9.15),(14,14,1.1),aluminum,computer)
for i in range(6):
    box("Радиатор · ребро", (56.7+2.24*i,104.5,4.25),(1,14,4.9),aluminum,computer,0.12)
box("eMMC · плата модуля", (34,94,7.0),(24,17,1.4),purple,computer,0.45)
box("eMMC · микросхема", (36,96.4,5.9),(17,12,1.1),black,computer,0.2)
for x,y in ((26,85.5),(84,85.5),(26,134.5),(84,134.5)):
    box("Винт платы",(x-1.45,y-1.45,13.1),(2.9,2.9,0.8),steel,computer,0.35)

for filename,title,mat in (("sharp-board","Плата",black),("sharp-panel","Стекло LCD",black),
        ("sharp-flex","Шлейф",gold),("sharp-pads","Металлизация",gold),
        ("sharp-parts","Разъём и компоненты",steel)):
    from_stl(filename+".stl","Sharp STEP · "+title,mat,display,folder=out/"step-meshes")
x0, x1 = 63-58.8/2, 63+58.8/2
y0, y1 = 111-35.28/2, 111+35.28/2
terminal = mesh("Sharp · активная область 400×240",[
    on_face((x0,y0,4.93)),on_face((x1,y0,4.93)),
    on_face((x1,y1,4.93)),on_face((x0,y1,4.93))
],[(0,1,2,3)],lcd,display)
uv = terminal.data.uv_layers.new()
for loop, coords in zip(uv.data,((0,0),(1,0),(1,1),(0,1))):
    loop.uv = coords
texture = lcd.node_tree.nodes.new("ShaderNodeTexImage")
texture.image = bpy.data.images.load(str(out/"sharp-terminal-400x240.png"))
texture.interpolation = "Closest"
lcd.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.06
acrylic.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.15
lcd.node_tree.links.new(texture.outputs["Color"],lcd.node_tree.nodes["Principled BSDF"].inputs["Base Color"])

box("Акрил 80,3×50,3×1,4", (55-40.15,111-25.15,2.4),(80.3,50.3,1.4),acrylic,display,0,True)
def display_cylinder(name,x,y,depth,diameter,height):
    bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=diameter*0.0005,
        depth=height*0.001,location=vec(on_face((x,y,depth))),
        rotation=(slope,0,0))
    component=bpy.context.object
    component.name=name
    return register(component,steel,display)

for dx in (-29.235,29.235):
    for dy in (-25.41,25.41):
        x,y=62.97185+dx,109.16365+dy
        display_cylinder("Винт Sharp M2 × 4 · стержень",x,y,6.2,2.0,4)
        display_cylinder("Винт Sharp M2 × 4 · головка",x,y,8.95,3.8,1.5)
for px in (17,95):
    box("Двусторонняя лента 0,2 мм",(px,16,8.2),(14,44,0.2),rubber,keys,0,True)
box("Клавиатура · корпус 114×60×9", (6,8.4,2.0),(114,60,6.2),buyer,keys,1.4,True)
for row in range(5):
    for col in range(8):
        if row == 0 and 2 <= col <= 4:
            continue
        box("Клавиша", (10+13.35*col,13+10.06*row,-0.8),(11.8,8.6,2.95),
            accent if col in (0,7) and row in (0,4) else buttons,keys,0.8,True)
box("Пробел",(36.7,13,-0.8),(38.5,8.6,2.95),buttons,keys,0.8,True)
box("Xiaomi MDY-20-EB · 98,5×71,5×6", (6.5,3.6,4.6),(98.5,71.5,6),silver,power,1.5)
box("Кнопка Xiaomi · положение по центру высоты условное",(104.94,19.1,6.6),(0.56,7,2),black,power,0.08)
box("Гнездо Xiaomi",(104.95,35.3,6.48),(0.12,6.6,2.25),black,power,0.32)
label("Маркировка Xiaomi","Xiaomi 5000",(80.7,38,10.62),4.5,power)

box("GCR · корпус со стороны Xiaomi", (110.3,33.6,3.75),(7.7,29,7.7),cable_mat,wiring,0.9)
box("GCR · шейка к гнезду Xiaomi", (104.95,34.8,4.65),(5.7,7.6,5.9),cable_mat,wiring,0.65)
box("GCR · корпус со стороны ROCK Pi", (26.5,67.5,10.95),(29,7.7,7.7),cable_mat,wiring,0.9)
box("GCR · шейка к гнезду ROCK Pi", (27.6,74.9,11.85),(8.6,7.1,5.9),cable_mat,wiring,0.65)
def power_cable(parked=False):
    # Coordinates include a broad service loop below the keyboard partition.
    if parked:
        path=[(71.45,71.35,14.8),(78,71,12.9),(86,60,12.7),
              (93,58,12.7),(107,69,12.7),(119,71,12.7),(126,71,12.7),
              (138,75,11),(141,85,9),(147,85,8),(148.15,80.55,7.6)]
    else:
        path=[(71.45,71.35,14.8),(78,71,12.9),(84,59,12.7),
              (86,45,12.7),(92,44,12.7),(104,57,12.7),(117,70,12.7),
              (125,71,12.7),(130,69,11),(130.15,62.55,7.6)]
    return line("USB-C PD · кабель Ø3 мм",path,3,cable_mat)

lead=power_cable()

# Contacts use physical pin numbering with pin 1 at the left of the rear row.
signals = [
    ("VIN → 1",0,1,(0.91,0.06,0.07,1)),
    ("GND → 6",2,6,(0.024,0.024,0.033,1)),
    ("CLK → 7",3,7,(0.97,0.76,0.06,1)),
    ("DI → 29",4,29,(0.09,0.63,0.24,1)),
    ("CS → 33",5,33,(0.11,0.45,0.86,1))
]
for route,(name,pad,pin,rgba) in enumerate(signals):
    start = on_face((52.7105+2.54*pad,134.5336,8.4))
    gx = 27.31+(pin-1)//2*2.54
    gy = 135.83 if pin%2 else 133.29
    row = 138.65+route*0.36
    mat = material(name,rgba)
    x = gx+port_offset
    line("SPI2 · "+name, [start, (start[0],row,23.8),
         (start[0]+3,row,21),(x+1,row,16),(x,row,10),
         (x,gy+0.8,10.3),(x,gy,11.25)],0.72,mat)
    box("Пайка снизу · "+name,(gx-0.65,gy-0.65,10.95),(1.3,1.3,0.55),steel,wiring,0.19)

# Nominal envelopes of installed brass sleeves. The bore is shown without threads.
brass=material("Латунь",(0.67,0.42,0.13,1),metal=0.75)
def insert(name,top,axis,group):
    axis=Vector(axis).normalized()
    u=Vector((1,0,0)); v=axis.cross(u)
    rings=[]
    rout,rin=2.0,1.05
    for depth,r in ((0,rout),(-5,rout),(-5,rin),(0,rin)):
        for i in range(32):
            a=2*math.pi*i/32
            rings.append(Vector(top)+axis*depth+r*(u*math.cos(a)+v*math.sin(a)))
    polys=[(k*32+i,(k+1)%4*32+i,(k+1)%4*32+(i+1)%32,k*32+(i+1)%32)
           for k in range(4) for i in range(32)]
    return mesh(("Вставка M2 · " if name=="дисплей" else "Вставка M2,5 · ")+name,rings,polys,brass,group)
for x in (42,100):
    for y in (85.5,134.5):insert("плата",(x,y,11.5),(0,0,1),housing)
for x,y in ((7.5,13),(33,79.8)):insert("перегородка",(x,y,14.3),(0,0,1),housing)
for x,y in ((7,80),(119,80),(7,140),(119,142)):
    insert("рамка",on_face((x,y/math.cos(slope),2.4)),(0,-math.sin(slope),math.cos(slope)),housing)
# Independent objects are grouped in collections so parts can be hidden during inspection.
scene.world.color = (0.25,0.25,0.25)
target=vec((case_width/2,73,12))
def look_at(obj, point):
    obj.rotation_euler=(point-obj.location).to_track_quat("-Z","Y").to_euler()

bpy.ops.object.camera_add(location=vec((216,-140,268)))
cam=bpy.context.object
look_at(cam,target)
cam.data.type="ORTHO"
cam.data.ortho_scale=0.198
cam.data.clip_start=0.001
scene.camera=cam

def light(name, location, energy, size):
    bpy.ops.object.light_add(type="AREA",location=vec(location))
    obj=bpy.context.object
    obj.name=name
    obj.data.energy=energy
    obj.data.shape="DISK"
    obj.data.size=size*0.001
    look_at(obj,target)
    return obj

lights = [
    light("Большой мягкий свет", (75,20,280), 20, 205),
    light("Заполняющий свет", (-110,100,210), 10, 160),
    light("Боковой свет", (190,205,150), 14, 105)
]
scene.render.engine="CYCLES"
scene.cycles.samples=32
scene.cycles.use_denoising=False
scene.render.resolution_x=1120
scene.render.resolution_y=1000
scene.render.resolution_percentage=100
scene.view_settings.view_transform="AgX"
scene.view_settings.exposure=-2.45
scene.world.use_nodes=True
scene.world.node_tree.nodes["Background"].inputs["Color"].default_value=(0.19,0.21,0.25,1)
scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value=0.55
for area in bpy.context.screen.areas:
    if area.type=="VIEW_3D":
        view=area.spaces.active
        view.clip_start=0.001
        view.region_3d.view_distance=0.24
        view.region_3d.view_location=target
        view.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
        view.shading.type="MATERIAL"
bpy.ops.object.select_all(action="DESELECT")
bpy.context.preferences.filepaths.save_version=0
# Group GLB nodes so the cover and each internal layer can be hidden.
for group in [housing,front,computer,display,keys,power,wiring,partition,storage]:
    children = list(group.objects)
    pivot = bpy.data.objects.new(group.name,None)
    group.objects.link(pivot)
    for obj in children:
        obj.parent = pivot
        obj.select_set(True)
    pivot.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out/"cyberdeck-v0.7.8.glb"),export_format="GLB",use_selection=True,export_draco_mesh_compression_enable=False)



# Side elevation of the revised port opening.
saved_camera=cam.matrix_world.copy()
saved_scale=cam.data.ortho_scale
cam.location=vec((260,108,28))
look_at(cam,vec((124,108,18)))
cam.data.ortho_scale=0.075
scene.render.resolution_y=635
scene.render.filepath=str(out/"ports.png")
bpy.ops.render.render(write_still=True)
cam.matrix_world=saved_camera
cam.data.ortho_scale=saved_scale
scene.render.resolution_y=1000

# Open housing for inspection of the full-width post reinforcements.
previous_view=cam.matrix_world.copy()
previous_scale=cam.data.ortho_scale
visible_parts=[o for o in scene.objects if o.type=="MESH" and not o.hide_render and not o.name.startswith("Задняя половина")]
for o in visible_parts: o.hide_render=True
cam.location=vec((155,-75,350))
look_at(cam,vec((63,72,5)))
cam.data.ortho_scale=0.195
scene.render.filepath=str(out/"base-posts.png")
bpy.ops.render.render(write_still=True)
cam.matrix_world=previous_view
cam.data.ortho_scale=previous_scale
for o in visible_parts: o.hide_render=False


# Inspect the loaded side drawer with the face and divider removed.
saved_view=cam.matrix_world.copy()
saved_scale=cam.data.ortho_scale
visible_parts=[o for o in scene.objects if o.type=="MESH" and not o.hide_render and not (o.name.startswith("Задняя половина") or o in (usb_drawer,usb_body,usb_plug,drawer_magnet))]
for o in visible_parts: o.hide_render=True
cam.location=vec((55,76,151))
look_at(cam,vec((15,111,10)))
cam.data.ortho_scale=0.064
scene.render.filepath=str(out/"drawer-detail.png")
bpy.ops.render.render(write_still=True)
cam.matrix_world=saved_view
cam.data.ortho_scale=saved_scale
for o in visible_parts: o.hide_render=False

# Second assembly with the cord clear of the charging jack.
lead.hide_render=True
lead.select_set(False)
spare=power_cable(True)
for o in bpy.context.selected_objects: o.select_set(False)
for group in [housing,front,computer,display,keys,power,wiring,partition,storage]:
    for obj in group.objects:
        obj.select_set(obj!=lead)
loose=[o for o in wiring.objects if o.name.startswith(("GCR · корпус со стороны Xiaomi","GCR · шейка к гнезду Xiaomi"))]
for o in loose: o.location+=vec((18,18,0))
charger=box("Габарит зарядного штекера · условный 11,5 × 6,5 мм",(105.02,32.85,4.35),(22,11.5,6.5),steel,wiring,0.7)
charger.select_set(True)
# box() changes the selection. Rebuild the export set explicitly.
for group in [housing,front,computer,display,keys,power,wiring,partition,storage]:
    for obj in group.objects: obj.select_set(obj!=lead)
bpy.ops.export_scene.gltf(filepath=str(out/"charging-access.glb"),export_format="GLB",use_selection=True)
original_camera=cam.matrix_world.copy()
original_scale=cam.data.ortho_scale
cam.location=vec((210,48,35))
look_at(cam,vec((122,53,11)))
cam.data.ortho_scale=0.105
scene.render.filepath=str(out/"charging-detail.png")
bpy.ops.render.render(write_still=True)
cam.matrix_world=original_camera
cam.data.ortho_scale=original_scale
bpy.data.objects.remove(charger,do_unlink=True)
for o in loose: o.location-=vec((18,18,0))
bpy.data.objects.remove(spare,do_unlink=True)
lead.hide_render=False
scene.render.filepath=str(out/"closed.png")
bpy.ops.render.render(write_still=True)

# Close-up from the inside of the faceplate.
for obj in bpy.context.scene.objects:
    if obj.type == "MESH" and obj != cover:
        obj.hide_render = True
cam.location=vec((140,40,-108))
look_at(cam,vec((63,108,23)))
underside_light = light("Подсветка опор", (49,65,-100), 9, 125)
look_at(underside_light,vec((63,108,23)))
cam.data.ortho_scale=0.116
scene.render.filepath=str(out/"screen-supports.png")
bpy.ops.render.render(write_still=True)
underside_light.hide_render=True
for obj in bpy.context.scene.objects:
    if obj.type == "MESH":
        obj.hide_render = False
cover.hide_render=True
for group, shift in ((display,(-50,43,26)), (keys,(-70,-33,22))):
    for obj in group.objects:
        if obj.type == "EMPTY":
            obj.location += vec(shift)
for obj in partition.objects:
    if obj.type == "EMPTY":
        obj.location += vec((40,-68,14))
for obj in (usb_drawer,usb_body,usb_plug,drawer_magnet):
    obj.location.x -= 0.023

# The assembled GLB retains the wired connections.
for obj in wiring.objects:
    if obj.name.startswith("SPI2"):
        obj.hide_render=True

cam.location=vec((-85,-138,370))
look_at(cam,vec((54,56,22)))
cam.data.ortho_scale=0.325
scene.render.filepath=str(out/"exploded.png")
bpy.ops.render.render(write_still=True)
