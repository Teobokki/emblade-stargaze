import sys
from panda3d.core import loadPrcFileData, Filename
loadPrcFileData('', 'window-type none')
loadPrcFileData('', 'audio-library-name null')
from direct.showbase.ShowBase import ShowBase
b = ShowBase()
for n in sys.argv[1:]:
    m = b.loader.load_model(Filename.from_os_specific('/workspace/emblade-stargaze/assets/models/%s.bam' % n))
    print('==', n)
    for nm in ['skin','tank','trousers','belt','hair','armR','foreR','handR','sleeveR','legR','legL','eyes','ffR']:
        x = m.find('**/' + nm)
        if x.is_empty(): continue
        bb = x.get_tight_bounds(m)
        pos = x.get_pos(m)
        print(nm, 'pos', tuple(round(v,3) for v in pos), 'min', tuple(round(v,3) for v in bb[0]) if bb else None, 'max', tuple(round(v,3) for v in bb[1]) if bb else None)
