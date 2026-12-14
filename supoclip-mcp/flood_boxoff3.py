import subprocess, re, os
HOME = os.path.expanduser('~')
CLIPS = [
 ('boxoff-cliparena-4ee5021f-01.mp4', "90 Minutes From This Station, It's a Finished Home",
  "A traditional build takes months of framing, wiring and finishing on site. On the @BOXABL line, a home moves station to station — power, paint, lamination, assembly — and the crew on this floor puts it at about 90 minutes from this point to a finished unit. That's not a house being built. That's a house being manufactured.\n\n#Boxabl #TinyHome #Prefab #FactoryBuilt #Casita"),
 ('boxoff-cliparena-4ee5021f-02.mp4', "Your Entire House, Lifted By One Forklift",
  "This is the part that breaks people's brains: the whole @BOXABL home ships folded flat, and one forklift lifts it into position. No months of construction traffic, no framing crew living on your lot — the house arrives, gets lifted, unfolds, and that's the delivery. Welcome home, literally printed on the side.\n\n#Boxabl #TinyHome #Prefab #ModularHome #Casita"),
 ('boxoff-cliparena-4ee5021f-03.mp4', "How Boxabl's Tilt-Out Tech Actually Works",
  "The @BOXABL Casita doesn't get built wider — it arrives folded and the rooms tilt out on site. Standing in front of the unit at Boxabl HQ, this walkthrough breaks down how the tilt-out system turns a shippable box into a full living space with a kitchen, bathroom and bedroom. Folding architecture is how you factory-build a house and still ship it on a normal road.\n\n#Boxabl #TinyHome #TiltOut #Prefab #Innovation"),
]
for fname, title, desc in CLIPS:
    f = f'{HOME}/workspace/supoclip-mcp/clips-batch7/{fname}'
    r = subprocess.run(['python3', f'{HOME}/workspace/whop-clipping/yt_upload.py', '--file', f,
                        '--channel', 'cliphustle', '--title', title, '--description', desc,
                        '--tags', 'Boxabl,tiny home,prefab home,factory built homes,foldable house,Casita',
                        '--campaign', 'boxabl-official', '--window-minutes', '30'],
                       capture_output=True, text=True, timeout=600)
    m = re.search(r'UPLOADED videoId=(\S+)', r.stdout)
    print(('OK ' if m else 'FAIL ') + (m.group(1) if m else 'None') + ' ' + title[:45], flush=True)
    if not m: print((r.stdout + r.stderr)[-250:], flush=True)
print('BOXOFF3_DONE', flush=True)
