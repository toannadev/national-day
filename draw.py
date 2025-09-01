import turtle as t
from math import ceil
from svgpathtools import svg2paths2
import numpy as np

def read_svg(path="2_9.svg", seg_unit=8):
    paths, attrs, svg_attr = svg2paths2(path)
    
    # Handle width and height that might be percentages or have units
    def parse_dimension(dim_str):
        if dim_str.endswith('%'):
            return 1000  # Default size for percentage
        elif dim_str.endswith('px'):
            return float(dim_str.replace('px',''))
        else:
            return float(dim_str)
    
    # Handle missing width or height
    width = parse_dimension(svg_attr.get('width', '1000'))
    height = parse_dimension(svg_attr.get('height', '1000'))
    svg_size = (width, height)
    
    # Handle viewBox
    if 'viewBox' in svg_attr:
        viewbox = [float(f) for f in svg_attr['viewBox'].split(' ')]
    else:
        # Default viewBox if not present
        viewbox = [0, 0, svg_size[0], svg_size[1]]

    polys = []
    for path in paths:
        poly = []
        for subpaths in path.continuous_subpaths():
            points = []
            for seg in subpaths:
                interp_num = ceil(seg.length()/seg_unit)
                points.append(seg.point(np.arange(interp_num)/interp_num))
            points = np.concatenate(points)
            points = np.append(points, points[0])
            poly.append(points)
        polys.append([[(p.real, p.imag) for p in pl] for pl in poly])
    return (polys, attrs, svg_size, viewbox)



def head_to(t, x, y, draw=True, have_sprite=True):
    wasdown = t.isdown()
    heading = t.towards(x,y)
    t.pen(pendown=draw)
    t.seth(heading)
    t.clearstamps()
    t.goto(x,y)
    t.stamp()
    t.pen(pendown=wasdown)



def draw_polygon(t, poly, fill='black', stroke='black', have_sprite=True):
    if fill=='none':
        fill = 'white'  # Use white instead of black for 'none'
    if stroke=='none':
        stroke = 'black'  # Use black instead of 'none' for stroke
    t.color(stroke,fill)
    p = poly[0]
    head_to(t,p[0],-(p[1]), False, have_sprite)
    for p in poly[1:]: 
        head_to(t,p[0],-(p[1]), have_sprite=have_sprite)
    t.up()



def draw_multipolygon(t, mpoly, fill='black', stroke='black', have_sprite=True):
    p = mpoly[0][0]
    head_to(t,p[0],-(p[1]), False, have_sprite)
    if fill!='none':
        t.begin_fill()
    for i, poly in enumerate(mpoly):
        draw_polygon(t, poly, fill, stroke, have_sprite)
        if i!=0:
            head_to(t,p[0],-(p[1]), False, have_sprite)
    if fill!="none":
        t.end_fill()

def main():
    polys, attrs, svg_size, viewbox = read_svg()
    svg_w, svg_h = (viewbox[2]-viewbox[0], viewbox[3]-viewbox[1])
    svg_m = min(svg_w, svg_h)
    ar = svg_w/svg_h

    window = t.Screen()
    win_m = min(window.window_width(),window.window_height())
    if ar>1:
        window.setup(win_m*ar, win_m)
    else:
        window.setup(win_m, win_m/ar)
    scale = win_m / svg_m

    t.reset()
    t.speed(0)
    t.setworldcoordinates(viewbox[0]*1.1, -viewbox[3]*1.1, viewbox[2]*1.1, -viewbox[1]*1.1)
    t.mode(mode='world')
    t.tracer(n=10, delay=0)

    for poly, attr in zip(polys, attrs):
        if 'style' in attr.keys():
            attr.update({attrs.split(':')[0]:attrs.split(':')[1] for attrs in attr['style'].split(';')})
        if 'stroke' not in attr.keys():
            attr['stroke'] = attr['fill']

        t.pen(outline=0.5*scale)
        if 'stroke-width' in attr.keys():
            t.pen(outline=float(attr['stroke-width'])*scale, pencolor= 'black') # type: ignore

        if 'fill' in attr.keys():
            draw_multipolygon(t, poly, fill=attr['fill'], stroke=attr['stroke'])
        

    t.tracer(n=1, delay=0)
    head_to(t,viewbox[2],-viewbox[3], False)
    t.clearstamps()
    t.penup()
    # t.goto(0, -70)
    # t.write("...............             Made by Skromnyy", align="center", font=("Arial", 12, "normal"))
    
    # Keep the window open after drawing is complete
    t.done()
    window.mainloop()


if __name__ == '__main__':
    main()


