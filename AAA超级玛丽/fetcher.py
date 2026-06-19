import urllib.request, os, sys, time

def fetch_url(url, timeout=10):
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read().decode('utf-8')
    except Exception as e:
        return None

files = [
    'justinmeister/Mario-Level-1/master/constants.py',
    'justinmeister/Mario-Level-1/master/level.py',
    'justinmeister/Mario-Level-1/master/player.py',
    'justinmeister/Mario-Level-1/master/main.py',
    'justinmeister/Mario-Level-1/master/enemy.py',
    'justinmeister/Mario-Level-1/master/powerups.py',
    'justinmeister/Mario-Level-1/master/stuff.py',
    'marblexu/PythonSuperMario/master/main.py',
    'marblexu/PythonSuperMario/master/load.py',
    'marblexu/PythonSuperMario/master/maps/map1.txt',
    'marblexu/PythonSuperMario/master/sprites/mario_bros.png',
]
basedir = os.path.dirname(os.path.abspath(__file__))

# Try multiple mirrors
for filepath in files:
    urls = [
        'https://cdn.jsdelivr.net/gh/' + filepath,
        'https://ghproxy.net/https://raw.githubusercontent.com/' + filepath,
        'https://github.moeyy.xyz/https://raw.githubusercontent.com/' + filepath,
    ]
    for url in urls:
        print('Trying: ' + url)
        result = fetch_url(url)
        if result:
            local_path = os.path.join(basedir, '_ref', filepath.replace('/', os.sep))
            os.makedirs(os.path.dirname(local_path), exist_ok=True)
            with open(local_path, 'w', encoding='utf-8') as f:
                f.write(result)
            print('  OK: ' + str(len(result)) + ' bytes -> ' + local_path)
            break
        else:
            print('  FAILED')
            time.sleep(1)

