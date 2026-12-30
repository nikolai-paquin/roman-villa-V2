"""Models one zone of the house. Run: Blender --background --python tools/house/room.py -- <zone>"""
import os, sys
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); Z=sys.argv[sys.argv.index('--')+1]; exec(compile(open(f'{H}/zones/{Z}.py').read(),f'zones/{Z}.py','exec'),dict(__name__='zone'))
