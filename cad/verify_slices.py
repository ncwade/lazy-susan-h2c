import zipfile, json, re, hashlib, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'sliced'))  # sliced output folder, not stored in git
names={'bottom':'lazy_susan_265_bottom_plate.gcode.3mf','top':'lazy_susan_265_top_plate.gcode.3mf','cage':'lazy_susan_265_bearing_cage.gcode.3mf','rollers':'lazy_susan_265_rollers_38.gcode.3mf'}
total=0
for p,n in names.items():
    src=f'{p}/{p}.gcode.3mf'
    if os.path.exists(src): os.rename(src, f'{p}/{n}')
    f=f'{p}/{n}'
    z=zipfile.ZipFile(f); bad=z.testzip()
    ps=json.loads(z.read('Metadata/project_settings.config'))
    si=z.read('Metadata/slice_info.config').decode()
    g=z.read('Metadata/plate_1.gcode').decode()
    pj=json.loads(z.read('Metadata/plate_1.json'))
    s=g[g.index('EXECUTABLE_BLOCK_START'):g.index('MACHINE_START_GCODE_END')]
    loads=len(re.findall(r'^M620 S0A', s, re.M)); t0=len(re.findall(r'^T0 H-1', s, re.M)); unl=len(re.findall(r'^M621 S0A', s, re.M))
    m109=sorted(set(re.findall(r'^\s*M109 S(\d+)', s, re.M)))
    fil=re.search(r'<filament id="1"[^>]*>', si).group(0)
    noz=re.search(r'<nozzle [^>]*>', si).group(0)
    fm=re.search(r'filament_maps" value="(\d+)"', si).group(1)
    t=re.search(r'; model printing time: ([^;]+); total estimated time: (.+)', g)
    w=float(re.search(r'; total filament weight \[g\] : ([\d.]+)', g).group(1)); total+=w
    md5=hashlib.md5(open(f,'rb').read()).hexdigest()
    print(n, 'ziptest', 'ok' if bad is None else bad)
    print('  project filament_map', ps['filament_map'], ps['filament_map_mode'], '| brim', ps['brim_type'], ps['brim_width'], '| layer', ps['layer_height'], '| support', ps['enable_support'], '| colour', ps['filament_colour'], ps['filament_ids'])
    print('  slice_info filament_maps', fm, '|', noz, '|', re.sub(r'\s+',' ',fil))
    print('  startup: M620 S0A x%d, T0 H-1 x%d, M621 S0A x%d, M109 temps %s' % (loads,t0,unl,m109))
    print('  time', t.group(1).strip(), '| total', t.group(2).strip(), '| weight', w, '| bbox', [round(v,2) for v in pj['bbox_all']], '| objects', len(pj['bbox_objects']))
    b=pj['bbox_all']; print('  inside right area:', b[0]>=25 and b[2]<=330 and b[1]>=0 and b[3]<=320)
    print('  md5', md5, 'size', os.path.getsize(f))
print('total grams', round(total,2))
