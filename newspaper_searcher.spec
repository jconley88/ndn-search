# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

# Analysis of the main script
a = Analysis(
    ['newspaper_searcher.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('config.json', '.'),
        ('icon.png', '.'),
        ('icon.ico', '.'),
    ],
    hiddenimports=[
        'tkinter',
        'tkinter.ttk',
        'tkinter.filedialog',
        'tkinter.messagebox',
        'tkinter.font',
        'tkinter.scrolledtext',
        'tkinter.constants',
        'requests',
        'bs4',
        'lxml',
        'threading',
        'datetime',
        're',
        'urllib.parse',
        'json',
        'os',
        'time',
        'PIL',
        'PIL.Image',
        'PIL.ImageDraw',
        'PIL.ImageFont',
        '_tkinter'
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'matplotlib',
        'numpy',
        'scipy',
        'pandas',
        'jupyter',
        'IPython',
        'notebook'
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

# Process collected files
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

# Create the executable
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='Newspaper Searcher',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,  # No console window
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='icon.ico'
)

# Create the directory bundle
coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='Newspaper Searcher'
)

# Create macOS .app bundle
app = BUNDLE(
    coll,
    name='Newspaper Searcher.app',
    icon='icon.ico',
    bundle_identifier='com.newspapersearcher.app',
    info_plist={
        'CFBundleDisplayName': 'Newspaper Searcher',
        'CFBundleName': 'Newspaper Searcher',
        'CFBundleVersion': '1.0.0',
        'CFBundleShortVersionString': '1.0.0',
        'NSHighResolutionCapable': True,
        'LSMinimumSystemVersion': '10.12',
        'CFBundleDocumentTypes': [],
        'NSRequiresAquaSystemAppearance': False,
    }
)