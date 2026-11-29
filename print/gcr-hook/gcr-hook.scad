// Millimetres. Print flat as exported.
plug_d = 7.8;
diametral_clearance = 0.2;
wall = 1.35;
band_width = 4;
tongue_reach = 14; // from plug axis
tip_angle = 55;    // half angle of opening, towards +X
$fn = 96;
r = (plug_d + diametral_clearance + wall)/2;
function point(a) = [r*cos(a), r*sin(a)];
module rounded_strip(a,b) {
    hull() for(p=[a,b]) translate(p) circle(d=wall);
}
linear_extrude(band_width) union() {
    steps=80;
    for(i=[0:steps-1])
        rounded_strip(point(tip_angle+(360-2*tip_angle)*i/steps),
                      point(tip_angle+(360-2*tip_angle)*(i+1)/steps));
    hull(){
        translate(point(90)) circle(d=wall);
        for(x=[5,tongue_reach-0.7],y=[r-0.8,r])
            translate([x,y]) circle(r=0.7);
    }
}
