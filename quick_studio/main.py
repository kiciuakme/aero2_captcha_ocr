from PIL import Image
import numpy as np
import requests
import matplotlib.pyplot as plt
import sys

def floor(x, prec=1):
     return int(x/prec)*prec

# print(sys.argv)
im_fna = str(sys.argv[1])
im_tm2 = float(sys.argv[2])

if im_fna.startswith("http"): 
        im_pil = Image.open(requests.get(im_fna, stream=True).raw)
else:   im_pil = Image.open(im_fna)

im_bar = np.array(im_pil).astype(np.float16)
im_bar = im_bar /255 #im_bar.max()
im_arm = np.zeros(im_bar.shape[:2], dtype=bool)
im_byx = (im_bar.shape[0], im_bar.shape[1])
# im_y2x = im_bar.shape[0]/im_bar.shape[1]

memp_yx     = (0, 0)
# mecc_yx     = (im_byx[0], 0)
mecc_yx     = (0, 0)
mecc_mu     = True
def onclick(event):
    print(event.name, event)
    global memp_yx
    global mecc_yx
    global mecc_mu
    global m2px_i

    if      (event.ydata==None): return
    if mecc_mu:
        me_yx = (
            # int(-(event.ydata+m2px_i[0])/m2px_f[0]+im_byx [0]),
            # int((event.xdata+m2px_i[1])/m2px_f[1]),
            int(((((event.ydata)+m2px_i[0])/m2px_f[0])-a3tx_i[0])), #reverse of double transormation below
            int(((((event.xdata)+m2px_i[1])/m2px_f[1])+a3tx_i[1])),
        )
    else:
        me_yx = (int(event.ydata), int(event.xdata))
    print(me_yx, "me_yx")

    if      (event.name=='button_press_event'   and event.button==1 and event.dblclick == False): 
        memp_yx = me_yx
    elif    (event.name=='button_release_event' and event.button==1 and event.dblclick == False):
        memr_yx = me_yx
        im_arm[min(memp_yx[0], memr_yx[0]):max(memp_yx[0], memr_yx[0]),
               min(memp_yx[1], memr_yx[1]):max(memp_yx[1], memr_yx[1])] = True
        # print(memp_yx, memr_yx, "mm",
        #     min(memp_yx[0], memr_yx[0]),max(memp_yx[0], memr_yx[0]),
        #       min(memp_yx[1], memr_yx[1]),max(memp_yx[1], memr_yx[1]), "ss",
        #       im_arm.sum(), im_arm.size)
        redraw()
    elif    (event.name=='button_press_event'   and event.button==1 and event.dblclick == True): 
        im_arm[...] = False
        redraw()
    elif    (event.name=='button_press_event'   and event.button==3 and event.dblclick == False): 
        mecc_yx = me_yx
        redraw()
    elif    (event.name=='button_release_event' and event.button==3 and event.dblclick == True):
        mecc_yx = (0, 0)
        redraw()
    elif    (event.name=='button_press_event'   and event.button==2 and event.dblclick == False): 
        mecc_mu = not mecc_mu
        redraw()
    elif    (event.name=='button_release_event' and event.button==2): pass
    elif    (event.name=='button_press_event'   and event.button==2 and event.dblclick == True): pass



fig, ax = plt.subplots()
fig.tight_layout()
ax.grid(visible=True)
fig.canvas.mpl_connect('button_press_event',    onclick)
fig.canvas.mpl_connect('button_release_event',  onclick)

## anti auto axial trasformation fix - between default imshow and plot
a3tx_f = (-1,           1)
a3tx_i = (-im_byx [0],  0)

mask_f      = np.asarray((1, 0, 0))
m2px_i      = (0, 0)
m2px_f      = (1, 1)
def redraw():
    global m2px_i
    global m2px_f

    ## blend visuals
    # im_blend = np.maximum(0, (im_bar - (im_arm * mask_f.max())) + (im_arm * mask_f[None, None]))
    im_blend = np.maximum(0, (im_bar + (im_arm[..., None] * (mask_f[None, None] - mask_f.max()))))

    ## calc m2px ratio
    px_marked_c = im_arm.sum() or 1
    m2px_f_     = np.sqrt(im_tm2/px_marked_c)
    m2px_f      = (m2px_f_, m2px_f_)
    # m2px_i = (mecc_yx[0]*m2px_f, mecc_yx[1]*m2px_f)
    # m2px_b = (im_byx [0]*m2px_f, im_byx [1]*m2px_f)

    ## apply double tranformation
    mecc_yx_    = ((mecc_yx [0]+a3tx_i[0]), (mecc_yx [1]+a3tx_i[1]))
    im_byx_     = ((im_byx  [0]*a3tx_f[0]), (im_byx  [1]*a3tx_f[1]))
    m2px_i      = ((mecc_yx_[0]*m2px_f[0]), (mecc_yx_[1]*m2px_f[1]))
    m2px_b      = ((im_byx_ [0]*m2px_f[0]), (im_byx_ [1]*m2px_f[1]))

    ## draw
    if mecc_mu:
        # ax.imshow(im_blend, extent=[-m2px_i[1], (m2px_b[1]-m2px_i[1]), -(m2px_b[0]-m2px_i[0]), m2px_i[0]])
        ax.imshow(im_blend, extent=[
            (-m2px_i[1]), (m2px_b[1]-m2px_i[1]), 
            (-m2px_i[0]), (m2px_b[0]-m2px_i[0]),
        ])
        ax.set_title(f"Unit: m_calc = sqrt({im_tm2}m2/{px_marked_c}px2); Center: {(floor(m2px_i[0], 1e-3), floor(m2px_i[1], 1e-3))} f.o.")
    else:   
        ax.imshow(im_blend) #, extent=[0-mecc_yx[1], im_byx[1]-mecc_yx[1], 0-mecc_yx[0], im_byx[0]-mecc_yx[0]])        
        ax.set_title(f"Unit: px; Center: {mecc_yx}")

    fig.canvas.draw()

    # print(m2px_i, "m2px_i")
    # print(m2px_f, "m2px_f")

redraw()
plt.show()


# axu = fig.add_axes(ax.get_position()) #, sharex=ax, sharey=ax)
# axu.imshow(im_arm*1, alpha=0)
# axu.patch.set_alpha(0)
# axu.axis('off')

    # mecc_yx_    = ((mecc_yx [0]*(-1)-a3tx_i[0])*a3tx_f[0],   (mecc_yx [1]-a3tx_i[1])*a3tx_f[1])
    # im_byx_     = ((im_byx  [0]          )*a3tx_f[0],   (im_byx  [1]          )*a3tx_f[1])
    # m2px_i      = ((mecc_yx_[0]*m2px_f[0]),             (mecc_yx_[1]*m2px_f[1]))
    # m2px_b      = ((im_byx_ [0]*m2px_f[0]),             (im_byx_ [1]*m2px_f[1]))




