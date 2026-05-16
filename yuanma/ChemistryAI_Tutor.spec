# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['/mnt/agents/output/chemistry_ai_tutor/src/main.py'],
    pathex=[],
    binaries=[],
    datas=[('/mnt/agents/output/chemistry_ai_tutor/src/data', 'data')],
    hiddenimports=['src.modules.equation_balancer', 'src.modules.calculator', 'src.modules.periodic_table', 'src.modules.safety_manual', 'src.modules.ai_tutor', 'src.utils.chem_parser', 'src.utils.balancer_engine'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='ChemistryAI_Tutor',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['/mnt/agents/output/chemistry_ai_tutor/assets/icon.ico'],
)
