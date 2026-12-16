import sys
from panda3d.core import loadPrcFileData, Filename, MaterialAttrib
loadPrcFileData('', 'window-type none')
loadPrcFileData('', 'audio-library-name null')
from direct.showbase.ShowBase import ShowBase
b = ShowBase()
for n in sys.argv[1:]:
    m = b.loader.load_model(Filename.from_os_specific('/workspace/emblade-stargaze/assets/models/%s.bam' % n))
    print('==', n, m.get_tight_bounds())
    def walk(np, d=0):
        info = ''
        if np.node().get_type().get_name() == 'GeomNode':
            gn = np.node(); cols = []
            for i in range(gn.get_num_geoms()):
                ma = gn.get_geom_state(i).get_attrib(MaterialAttrib)
                if ma is not None and ma.get_material() is not None and ma.get_material().has_base_color(): cols.append(tuple(round(c,2) for c in list(ma.get_material().get_base_color())[:3]))
            info = str(gn.get_num_geoms()) + 'g ' + str(cols[:3])
        print('  ' * d + np.get_name(), info)
        for c in np.get_children(): walk(c, d + 1)
    walk(m)
