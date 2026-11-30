// Cyberdeck fit prototype. Units: mm. Export each part with -D 'part="..."'.
part = "assembly"; // [assembly,base,face,divider,dongle_drawer]

width = 126;
length = 145;
front_thickness = 27;
rear_thickness = 32;
skin = 2.4;
floor = 2.4;
wall = 2.6;
corner = 3;
eps = 0.03;
$fn = 32;

keyboard = [114, 60, 9];
keyboard_y = 8;
key_clearance = 0.4;
key_tape = 0.2;
key_projection = 0.8;
key_seat = keyboard[2]-key_projection+key_tape;
key_floor = 1.6;
key_wall = 1.6;
battery = [98.5, 71.5, 6];
battery_edge_inset = 5;
battery_origin = [width-battery_edge_inset-battery[0], 3.6, 4.6];
battery_plug_y = battery_origin[1]+35;
cable_diameter = 3; // estimated flexible jacket
cable_slot = cable_diameter+1.8;
button_y = battery_plug_y-16;
button_z = battery_origin[2]+battery[2]/2; // provisional mid-height
button_length = 7;
button_access_radius = 3.3;

divider_origin = [4, 9, 14.9];
divider_size = [width-6.85, 65, 1.6];
divider_screws = [[7.5,13],[104,78.7]];


// Side drawer for the 32 × 17 × 7 mm Wi-Fi / Bluetooth adapter.
dongle_origin = [0, 93.5, 4.5];
dongle_drawer_size = [27.1, 36.4, 10.2];
magnet_diameter = 7.8;
magnet_thickness = 2.9;
magnet_pocket_diameter = 8.1;
magnet_pocket_depth = 3.05;
magnet_center = [18.2, 5.1]; // [Y,Z] relative to drawer origin
magnet_stop = dongle_drawer_size[0];
magnet_stop_wall = 4.5;
dongle_cell = [18.6, 33.6, 8.5];
drawer_clearance = 0.35;

board_origin = [width-87.5, 82];
board_underside = 11.5;
board_holes = [[3.5,3.5],[61.5,3.5],[3.5,52.5],[61.5,52.5]];
ports_y = 81;
ports_length = 56;
ports_floor = 10.5;
heatsink = [14, 14, 6];

screen_center = [width/2, 111];
screen_window = [60, 36.5];
screen_module = [63.50, 55.88];
screen_hole_pitch = [58.42,50.80];
// Active area starts 8.1 mm down from the header-side PCB edge.
screen_pcb_y = screen_center[1]+8.1+35.28/2-screen_module[1]/2;
glass = [80.3, 50.3, 1.4];
glass_clear = 0.35;
glass_depth = skin;

screen_mount_depth = 7.4;
screen_pilot_d = 2.1;
screen_pilot_depth = 2.65;
screen_boss_d = 5.4;
screen_hole_centers = [
    for (side=[-1,1], col=[-1,1])
        [screen_center[0]+col*screen_hole_pitch[0]/2,
         screen_pcb_y+side*screen_hole_pitch[1]/2]
];

angle = atan((rear_thickness-front_thickness)/length);
face_length = length/cos(angle);
face_z = front_thickness-skin/cos(angle);
case_screws = [[7,80],[width-7,80],[7,140],[width-7,141.2]];

module rounded_rect(w, l, r) {
    hull()
        for (x = [r,w-r], y = [r,l-r])
            translate([x,y]) circle(r=r);
}

// Triangular buttress. The vertical edge is local X=0, the foot extends in +X.
module buttress(run, height, span) {
    rotate([90,0,0]) linear_extrude(span,center=true)
        polygon([[-eps,0],[run,0],[-eps,height]]);
}

module top_limit(extra=0) {
    translate([-1,-1,face_z-tan(angle)+extra])
        rotate([angle,0,0])
            translate([0,0,-45]) cube([width+2,length+5,45]);
}

module side_window(y,z,w,h) {
    hull() for (outer=[0,1], dy=[-1,1], dz=[-1,1])
        translate([outer?width-0.1:width-wall-eps, y+dy*(w/2-1.5),z+dz*(h/2-1.5)])
            rotate([0,90,0]) cylinder(r=1.5+outer*0.8,h=outer?0.2:0.75);
}

module base() {
    difference() {
        intersection() {
            union() {
                difference() {
                    linear_extrude(rear_thickness) rounded_rect(width,length,corner);
                    translate([wall,wall,floor])
                        linear_extrude(rear_thickness)
                            rounded_rect(width-2*wall,length-2*wall,1.2);
                }
                for (p=case_screws)
                    translate([p[0],p[1],floor-eps])
                        cylinder(d=7,h=rear_thickness);
                for (p=board_holes)
                    translate([board_origin[0]+p[0],board_origin[1]+p[1],floor-eps])
                        cylinder(d=6.4,h=board_underside-floor+eps);
                divider_supports();
                battery_cradle();
                dongle_drawer_channel();
            }
            top_limit();
        }
        // Clearance for board edges and both nearest port housings.
        translate([board_origin[0]-0.3,board_origin[1]-0.35,board_underside])
            cube([86,56.7,2.05]);
        // Screw pilots for M2.5 case screws and board screws.
        for (p=case_screws)
            translate([p[0],p[1],14]) cylinder(d=2.1,h=21);
        for (p=board_holes)
            translate([board_origin[0]+p[0],board_origin[1]+p[1],5.5])
                cylinder(d=2.1,h=8);
        for (p=divider_screws)
            translate([p[0],p[1],divider_origin[2]-2-5]) cylinder(d=2.1,h=6);
        // Port and button have separate openings, flared towards the outside.
        // Recess for the long elbow shell, leaving 1.8 mm of wall.
        hull() for(y=[battery_plug_y-4.5,battery_plug_y+24])
            translate([width-0.8,y,button_z])rotate([0,90,0])cylinder(d=8.8,h=0.9);
        side_window(battery_plug_y,button_z,13,8);
        side_window(button_y,button_z,button_length+4,2*button_access_radius);
        // Drop the terminated cable into this slot before fitting the faceplate.
        hull() for(z=[12.7,rear_thickness])
            translate([width-wall-eps,71,z]) rotate([0,90,0])
                cylinder(d=cable_slot,h=wall+2*eps);
        // Right side is open at the rim for the USB-A / RJ45 block.
        translate([width-wall-eps,ports_y,ports_floor])
            cube([wall+1,ports_length,25]);
        // Entry for the tray; the drawer comes out through the left side.
        translate([-eps,dongle_origin[1]-drawer_clearance,dongle_origin[2]-drawer_clearance])
            cube([wall+0.2,dongle_drawer_size[1]+2*drawer_clearance,
                  dongle_drawer_size[2]+2*drawer_clearance]);
        // Rear vents near the processor.
        for (x=[width-67:5:width-37])
            translate([x,103,-eps]) cube([2.3,23,floor+2*eps]);
    }
}

module magnet_pocket(x, direction) {
    translate([x-direction*eps,magnet_center[0],magnet_center[1]])
        rotate([0,direction*90,0])
            cylinder(d=magnet_pocket_diameter,h=magnet_pocket_depth+eps);
}

module drawer_magnets() {
    color("#cfaa69")
        for (x=[dongle_drawer_size[0]-magnet_pocket_depth,
                magnet_stop+magnet_pocket_depth-magnet_thickness])
            translate([x,magnet_center[0],magnet_center[1]])
                rotate([0,90,0]) cylinder(d=magnet_diameter,h=magnet_thickness);
}

module dongle_drawer_channel() {
    channel_clearance = drawer_clearance+0.05;
    inside_y = dongle_drawer_size[1]+2*channel_clearance;
    roof_z = dongle_drawer_size[2]+0.6;
    bottom_z = floor-dongle_origin[2]-eps;
    outer_y = -channel_clearance-1.3;
    span = magnet_stop+magnet_stop_wall-wall+eps;
    translate(dongle_origin)
        difference() {
            union() {
                translate([wall-eps,outer_y,bottom_z])
                    cube([span,inside_y+2.6,roof_z+1.8-bottom_z]);
                for(side=[-1,1])
                    translate([wall-eps+span/2,side<0?outer_y:outer_y+inside_y+2.6,bottom_z])
                        rotate([0,0,side*90]) buttress(2.4,roof_z+1.8-bottom_z,span);
            }
            translate([-eps,-channel_clearance,0])
                cube([magnet_stop+eps,inside_y,roof_z]);
            magnet_pocket(magnet_stop,1);
        }
}

module dongle_drawer() {
    difference() {
        union() {
            // Print on the flat floor. The grip protrudes 2 mm.
            cube(dongle_drawer_size);
            translate([-2,13.2,0]) cube([2+eps,10,4]);
        }
        translate([3.5,1.4,1.7]) cube(dongle_cell+[0,0,eps]);
        translate([14,18,-eps]) cylinder(d=12,h=1.7+2*eps);
        magnet_pocket(dongle_drawer_size[0],-1);
    }
}

module screen_cutout() {
    translate([screen_center[0]-screen_window[0]/2,
               screen_center[1]-screen_window[1]/2,-eps])
        linear_extrude(skin+2*eps)
            rounded_rect(screen_window[0],screen_window[1],0.9);
}

module screen_mount_and_guides() {
    root_width = 4.2;
    slot_width = glass[1]+2*glass_clear;
    slot_height = glass[2]+glass_clear;
    slot_y = screen_center[1]-slot_width/2;
    guide_x = screen_center[0]-glass[0]/2-0.8;
    guide_length = glass[0]+1.6;
    glass_edge = screen_center[1]-glass[1]/2;

    difference() {
        union() {
            // Two straight rails share the same slot cut as the screw bases.
            for (y=[glass_edge-1.5,glass_edge+glass[1]-1.2])
                translate([guide_x,y,skin-eps])
                    cube([guide_length,2.7,2.85]);

            for(side=[-1,1])
                translate([guide_x+guide_length/2,side<0?glass_edge-1.5:glass_edge+glass[1]+1.5,skin-eps])
                    rotate([0,0,side*90]) buttress(1.8,2.85,guide_length);
            for (p=screen_hole_centers) {
                side = p[1]<screen_center[1] ? -1 : 1;
                root_y = side<0 ? slot_y-root_width : slot_y+slot_width;
                // A constant vertically extruded profile keeps the boss and foot continuous.
                translate([0,0,skin-eps])
                    linear_extrude(screen_mount_depth-skin+eps)
                        hull() {
                            translate([p[0]-screen_boss_d/2,root_y])
                                square([screen_boss_d,root_width]);
                            translate(p) circle(d=screen_boss_d);
                        }
            }
        }
        translate([guide_x-eps,slot_y,glass_depth])
            cube([guide_length+2*eps,slot_width,slot_height]);
    }

    translate([screen_center[0]+glass[0]/2+glass_clear,
               screen_center[1]-3,glass_depth-eps])
        cube([1.6,6,2.7]);
}

// The screw is vertical in the assembled case. Its head is recessed in the tilted seat.
key_mid = keyboard_y+(keyboard[1]+2*key_clearance)/2;
joint_y = key_mid*cos(angle)+key_seat*sin(angle);
joint_z = front_thickness+key_mid*sin(angle)-key_seat*cos(angle);
joint_drop = joint_z-divider_origin.z-divider_size.z;
head_recess = 1.8;
module seat_axis() {
    translate([width/2,key_mid,key_seat]) rotate([angle,0,0]) children();
}

module face() {
    key_w = keyboard[0]+2*key_clearance;
    key_l = keyboard[1]+2*key_clearance;
    key_x = (width-key_w)/2;
    // Face prints outside down. The exterior is Z=0 in this part.
    difference() {
        union() {
            linear_extrude(skin) rounded_rect(width,face_length,corner);
            screen_mount_and_guides();
            // The full gap is bridged by the faceplate; the divider has a flat bed face.
            seat_axis() translate([0,0,0.7]) cylinder(d=8,h=joint_drop-0.7);
            // Continuous inclined seat with a solid adhesive surface.
            translate([key_x-key_wall,keyboard_y-key_wall,skin-eps])
                linear_extrude(key_seat+key_floor-skin+eps)
                    rounded_rect(key_w+2*key_wall,key_l+2*key_wall,1.2+key_wall);
        }
        translate([key_x,keyboard_y,-eps])
            linear_extrude(key_seat+eps) rounded_rect(key_w,key_l,1.2);
        seat_axis() {
            translate([0,0,-1]) cylinder(d=5.5,h=head_recess+1);
            cylinder(d=2.9,h=joint_drop+eps);
        }
        screen_cutout();
        for (p=screen_hole_centers)
            translate([p[0],p[1],screen_mount_depth-screen_pilot_depth])
                cylinder(d=screen_pilot_d,h=screen_pilot_depth+eps);
        for (p=case_screws)
            translate([p[0],p[1]/cos(angle),-eps]) {
                cylinder(d=2.9,h=skin+2*eps);
                cylinder(d=5.1,h=1.05);
            }
    }
}

module battery_cradle() {
    // Rails lift the pack 2.2 mm from the inner floor.
    for (x=[battery_origin[0]+12,battery_origin[0]+79])
        translate([x,8,floor-eps]) cube([7,62,battery_origin[2]-floor+eps]);

    for(y=[17,68]){
        translate([battery_origin[0]-2.4,y,floor-eps]) rotate([0,0,180]) buttress(2.4,7.2,6);
        // The right stops merge directly into the outer wall.
    }
    for(x=[50.5,89.5])
        translate([x,battery_origin[1]+battery[1]+1.9,floor-eps])
            rotate([0,0,90]) buttress(2.4,7.2,9);
    // The front stops already overlap the perimeter wall.
    // Small edge stops leave the entire USB-C side opening accessible.
    for (y=[14,65]) {
        translate([battery_origin[0]-2.4,y,floor-eps]) cube([2,6,7.2]);
        translate([battery_origin[0]+battery[0]+0.4,y-(y==14?8:0),floor-eps]) cube([battery_edge_inset-wall-0.4+eps,6,7.2]);
    }
    for (x=[46,85]) {
        translate([x,battery_origin[1]-1.9,floor-eps]) cube([9,1.5,7.2]);
        translate([x,battery_origin[1]+battery[1]+0.4,floor-eps]) cube([9,1.5,7.2]);
    }
}

module divider_supports() {
    for (p=divider_screws)
        translate([p[0],p[1],floor-eps])
            cylinder(d=6.2,h=divider_origin[2]-2-floor+eps);
    translate([7.5,70,floor-eps]) cylinder(d=5.5,h=divider_origin[2]-floor+eps);
    // Shelf anchored to the right wall above the pack; sloping underside.
    hull(){
        translate([width-wall-0.1,10,10.95]) cube([0.2,8,divider_origin[2]-10.95]);
        translate([width-battery_edge_inset+0.45,10,divider_origin[2]-0.9]) cube([0.3,8,0.9]);
    }
}

module divider() {
    // The thick landing pads print facing up and face the battery when installed.
    difference() {
        union() {
            linear_extrude(divider_size[2])
                rounded_rect(divider_size[0],divider_size[1],1);
            translate([width/2-divider_origin.x,joint_y-divider_origin.y,divider_size.z-eps])
                cylinder(d=8,h=4-divider_size.z+eps);
            hull() for(y=[72,78.7]) translate([104-divider_origin.x,y-divider_origin.y,0]) cylinder(d=8,h=divider_size.z);
            for (p=divider_screws)
                translate([p[0]-divider_origin[0],p[1]-divider_origin[1],divider_size[2]-eps])
                    cylinder(d=6.1,h=2+eps);
            for (p=[[33,17],[104,17],[33,63],[106,45]])
                translate([p[0]-divider_origin[0],p[1]-divider_origin[1],
                           divider_size[2]-eps])
                    cube([9,7,3.2+eps]);
        }
        for (p=divider_screws)
            translate([p[0]-divider_origin[0],p[1]-divider_origin[1],-eps]) {
                cylinder(d=2.8,h=4);
                cylinder(d=5.1,h=1.43);
            }
        // Clearance for the measured ROCK Pi plug and the right-side cable.
        translate([40-divider_origin[0],66-divider_origin[1],-eps])
            cube([39,10,divider_size[2]+2*eps]);
        translate([width/2-divider_origin.x,joint_y-divider_origin.y,-eps])
            cylinder(d=2.1,h=2.9+eps);
    }
}

module assembled_divider() {
    translate(divider_origin+[0,0,divider_size[2]]) mirror([0,0,1]) divider();
}

module assembled_face() {
    translate([0,0,front_thickness])
        rotate([angle,0,0]) mirror([0,0,1]) face();
}

if (part == "base") base();
if (part == "face") face();
if (part == "divider") divider();
if (part == "dongle_drawer") translate([2,0,0]) dongle_drawer();
if (part == "assembly") {
    color("#323b48") base();
    color("#a9b4bf") assembled_face();
    color("#ad7747") assembled_divider();
    translate(dongle_origin) {
        color("#56728b") dongle_drawer();
        %drawer_magnets();
    }
}
