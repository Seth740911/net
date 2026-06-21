#!/usr/bin/env python3
"""
尚唯独立 APK 批量构建脚本
基于 sv5-rebuild 模板，为每个服务创建独立 APK
"""
import os, shutil, subprocess, sys, re
from PIL import Image

APK_DIR = r'G:\AI\APK'
TEMPLATE = r'G:\AI\SERVER\apk-template'
ICON_DIR = os.path.join(APK_DIR, 'icons')
OUTPUT_DIR = APK_DIR

# versionCode 自动递增：读取当前值，构建时+1，写回模板
MANIFEST_PATH = os.path.join(TEMPLATE, 'AndroidManifest.xml')

def read_current_version():
    """从模板 AndroidManifest.xml 读取当前 versionCode"""
    with open(MANIFEST_PATH, 'r', encoding='utf-8') as f:
        xml = f.read()
    m = re.search(r'android:versionCode="(\d+)"', xml)
    return int(m.group(1)) if m else 1

def bump_version():
    """versionCode +1，versionName 同步更新"""
    with open(MANIFEST_PATH, 'r', encoding='utf-8') as f:
        xml = f.read()
    m = re.search(r'android:versionCode="(\d+)"', xml)
    if not m:
        print('WARN: versionCode not found in manifest, skipping bump')
        return 1
    old_code = int(m.group(1))
    new_code = old_code + 1
    major = 1
    minor = 0
    patch = new_code
    new_name = f'{major}.{minor}.{patch}'
    xml = re.sub(r'android:versionCode="\d+"', f'android:versionCode="{new_code}"', xml)
    xml = re.sub(r'android:versionName="[^"]*"', f'android:versionName="{new_name}"', xml)
    with open(MANIFEST_PATH, 'w', encoding='utf-8') as f:
        f.write(xml)
    print(f'Version bumped: {old_code} → {new_code} (v{new_name})')
    return new_code

# APK 工具
APKTOOL = f'java -jar {os.path.join(APK_DIR, "apktool.jar")}'
KEYSTORE = os.path.join(APK_DIR, 'debug.keystore')
KEY_ALIAS = 'debugkey'
KEY_PASS = 'android'

# 每个 APK 的配置
APKS = [
    {
        'id': 'gl', 'pkg': 'com.seth.gl', 'name': '尚唯云色',
        'url': 'https://tunnel.sethshi.xyz/gl/', 'icon': 'gl-yunse.jpg',
        'orient': 'unspecified',  # 跟随传感器
        'lan_port': 8081, 'service_prefix': '/gl', 'lan_path': '/',
    },
    {
        'id': 'mv', 'pkg': 'com.seth.mv', 'name': '尚唯云影',
        'url': 'https://tunnel.sethshi.xyz/mv/', 'icon': 'mv-yunying.jpg',
        'orient': 'unspecified',  # 跟随传感器
        'lan_port': 8082, 'service_prefix': '/mv', 'lan_path': '/',
    },
    {
        'id': 'yy', 'pkg': 'com.seth.yy', 'name': '尚唯云音',
        'url': 'https://tunnel.sethshi.xyz/yy/', 'icon': 'yy-yunyin.jpg',
        'orient': 'portrait',
        'lan_port': 8083, 'service_prefix': '/yy', 'lan_path': '/',
    },
    {
        'id': 'pz', 'pkg': 'com.seth.pz', 'name': '尚唯云册',
        'url': 'https://tunnel.sethshi.xyz/pz/', 'icon': 'pz-yunce.jpg',
        'orient': 'portrait',
        'lan_port': 8084, 'service_prefix': '/pz', 'lan_path': '/',
    },
    {
        'id': 'qy', 'pkg': 'com.seth.qy', 'name': '尚唯云听',
        'url': 'https://tunnel.sethshi.xyz/qy/', 'icon': 'qy-yunting.jpg',
        'orient': 'portrait',
        'lan_port': 8085, 'service_prefix': '/qy', 'lan_path': '/',
    },
    {
        'id': 'fifa', 'pkg': 'com.seth.fifa', 'name': 'FIFA 2026',
        'url': 'https://tunnel.sethshi.xyz/fifa/', 'icon': 'fifa.jpg',
        'orient': 'portrait',
        'lan_port': 8086, 'service_prefix': '/fifa', 'lan_path': '/',
    },
    {
        'id': 'mv-tv', 'pkg': 'com.seth.mv.tv', 'name': '尚唯云影TV',
        'url': 'https://tunnel.sethshi.xyz/mv/tv/simple', 'icon': 'mv-yunying.jpg',
        'orient': 'landscape',
        'lan_port': 8082, 'service_prefix': '/mv', 'lan_path': '/tv/simple',
    },
    {
        'id': 'qy-tv', 'pkg': 'com.seth.qy.tv', 'name': '尚唯云听TV',
        'url': 'https://tunnel.sethshi.xyz/qy/tv.html', 'icon': 'qy-yunting.jpg',
        'orient': 'landscape',
        'lan_port': 8085, 'service_prefix': '/qy', 'lan_path': '/tv.html',
    },
    {
        'id': 'pz-tv', 'pkg': 'com.seth.pz.tv', 'name': '尚唯云册TV',
        'url': 'https://tunnel.sethshi.xyz/pz/tv.html', 'icon': 'pz-yunce.jpg',
        'orient': 'landscape',
        'lan_port': 8084, 'service_prefix': '/pz', 'lan_path': '/tv.html',
    },
]

SMALI_PKG_OLD = 'com/seth/shangwei'
SMALI_PKG_OLD_DOT = 'com.seth.shangwei'
SMALI_PKG_OLD_SMALI = 'Lcom/seth/shangwei'


def prepare_icon(src_jpg, dst_dir, size=192):
    """将 JPG 图标转为 PNG 并放置到 mipmap 目录"""
    img = Image.open(src_jpg).convert('RGBA')
    # 居中裁剪为正方形
    w, h = img.size
    side = min(w, h)
    left = (w - side) // 2
    top = (h - side) // 2
    img = img.crop((left, top, left + side, top + side))
    img = img.resize((size, size), Image.LANCZOS)
    
    os.makedirs(dst_dir, exist_ok=True)
    dst = os.path.join(dst_dir, 'ic_launcher.png')
    img.save(dst, 'PNG')
    return dst


def patch_manifest(manifest_path, pkg, orient):
    """修改 AndroidManifest.xml"""
    with open(manifest_path, 'r', encoding='utf-8') as f:
        xml = f.read()
    
    # 替换包名
    xml = xml.replace(f'package="{SMALI_PKG_OLD_DOT}"', f'package="{pkg}"')
    
    # 替换屏幕方向
    xml = xml.replace(
        'android:screenOrientation="portrait"',
        f'android:screenOrientation="{orient}"'
    )
    
    # TV 版本添加 leanback launcher category
    if 'tv' in pkg:
        if 'LEANBACK_LAUNCHER' not in xml:
            xml = xml.replace(
                '<category android:name="android.intent.category.LAUNCHER"/>',
                '<category android:name="android.intent.category.LAUNCHER"/>\n                <category android:name="android.intent.category.LEANBACK_LAUNCHER"/>'
            )
    
    with open(manifest_path, 'w', encoding='utf-8') as f:
        f.write(xml)


def patch_strings(strings_path, app_name):
    """修改 strings.xml"""
    with open(strings_path, 'r', encoding='utf-8') as f:
        xml = f.read()
    xml = xml.replace('>尚唯<', f'>{app_name}<')
    with open(strings_path, 'w', encoding='utf-8') as f:
        f.write(xml)


def patch_apktool_yml(yml_path, apk_name):
    """修改 apktool.yml"""
    with open(yml_path, 'r', encoding='utf-8') as f:
        yml = f.read()
    yml = yml.replace('apkFileName: sv5_v3.apk', f'apkFileName: {apk_name}')
    with open(yml_path, 'w', encoding='utf-8') as f:
        f.write(yml)


def patch_main_activity(smali_path, pkg_smali):
    """修改 MainActivity.smali: 替换包名引用
    _pickStartUrl 已在模板中使用三探针动态构造 URL
    onBackPressed 已在模板中实现双击退出逻辑
    """
    with open(smali_path, 'r', encoding='utf-8') as f:
        code = f.read()
    
    # --- 替换包名引用 ---
    code = code.replace(SMALI_PKG_OLD_SMALI, f'L{pkg_smali.replace("/", "/")}')
    code = code.replace(SMALI_PKG_OLD.replace('/', '/'), pkg_smali)
    code = code.replace('Lcom/seth/shangwei/', f'L{pkg_smali}/')
    code = code.replace('com/seth/shangwei/', f'{pkg_smali}/')
    
    with open(smali_path, 'w', encoding='utf-8') as f:
        f.write(code)


def patch_other_smali(smali_path, pkg_smali):
    """修改其他 smali 文件的包名引用"""
    with open(smali_path, 'r', encoding='utf-8') as f:
        code = f.read()
    code = code.replace('Lcom/seth/shangwei/', f'L{pkg_smali}/')
    code = code.replace('com/seth/shangwei/', f'{pkg_smali}/')
    with open(smali_path, 'w', encoding='utf-8') as f:
        f.write(code)


def patch_sv_wvc(smali_path, lan_port, service_prefix, lan_path, pkg_smali):
    """修改 SVWVC.smali: 设置 LAN_PORT, SERVICE_PREFIX, LAN_PATH, 包名"""
    with open(smali_path, 'r', encoding='utf-8') as f:
        code = f.read()

    # 1. 设置 LAN_PORT (替换 <clinit> 中的 sput 0)
    # 找到: const/4 v0, 0x0 \n sput v0, ...->LAN_PORT:I
    # 替换为: const/16 v0, LAN_PORT_VALUE \n sput v0, ...->LAN_PORT:I
    old_lan_port = '''    const/4 v0, 0x0

    sput v0, Lcom/seth/shangwei/SVWVC;->LAN_PORT:I'''

    new_lan_port = f'''    const/16 v0, 0x{lan_port:x}

    sput v0, Lcom/seth/shangwei/SVWVC;->LAN_PORT:I'''

    if old_lan_port in code:
        code = code.replace(old_lan_port, new_lan_port)
        print(f'  [OK] SVWVC LAN_PORT set to {lan_port}')
    else:
        print(f'  [WARN] SVWVC LAN_PORT pattern not found!')

    # 2. 设置 SERVICE_PREFIX (替换 <clinit> 中的 "")
    # 找到: const-string v1, "" \n sput-object v1, ...->SERVICE_PREFIX
    # (寄存器可能是 v0 或 v1，取决于 <clinit> 修改历史)
    old_prefix = '''    const-string v1, ""

    sput-object v1, Lcom/seth/shangwei/SVWVC;->SERVICE_PREFIX:Ljava/lang/String;'''

    new_prefix = f'''    const-string v1, "{service_prefix}"

    sput-object v1, Lcom/seth/shangwei/SVWVC;->SERVICE_PREFIX:Ljava/lang/String;'''

    if old_prefix in code:
        code = code.replace(old_prefix, new_prefix)
        print(f'  [OK] SVWVC SERVICE_PREFIX set to "{service_prefix}"')
    else:
        print(f'  [WARN] SVWVC SERVICE_PREFIX pattern not found!')

    # 3. 设置 LAN_PATH (替换 <clinit> 中的 "/")
    # 模板默认: const-string v3, "/" \n sput-object v3, ...->LAN_PATH
    old_lan_path = '''    const-string v3, "/"

    sput-object v3, Lcom/seth/shangwei/SVWVC;->LAN_PATH:Ljava/lang/String;'''

    new_lan_path = f'''    const-string v3, "{lan_path}"

    sput-object v3, Lcom/seth/shangwei/SVWVC;->LAN_PATH:Ljava/lang/String;'''

    if old_lan_path in code:
        code = code.replace(old_lan_path, new_lan_path)
        print(f'  [OK] SVWVC LAN_PATH set to "{lan_path}"')
    else:
        # TV APK 可能已经被 patch 过变成了 /tv.html，尝试反向匹配
        # 用更宽松的匹配：const-string v3, "xxx" 后面跟 LAN_PATH sput
        import re
        m = re.search(r'    const-string v3, "([^"]*)"\n\n    sput-object v3, Lcom/seth/shangwei/SVWVC;->LAN_PATH:Ljava/lang/String;', code)
        if m and m.group(1) != lan_path:
            code = code.replace(
                f'    const-string v3, "{m.group(1)}"\n\n    sput-object v3, Lcom/seth/shangwei/SVWVC;->LAN_PATH:Ljava/lang/String;',
                f'    const-string v3, "{lan_path}"\n\n    sput-object v3, Lcom/seth/shangwei/SVWVC;->LAN_PATH:Ljava/lang/String;'
            )
            print(f'  [OK] SVWVC LAN_PATH updated from "{m.group(1)}" to "{lan_path}"')
        else:
            print(f'  [WARN] SVWVC LAN_PATH pattern not found, manual check needed!')

    # 4. 替换包名引用
    code = code.replace('Lcom/seth/shangwei/', f'L{pkg_smali}/')
    code = code.replace('com/seth/shangwei/', f'{pkg_smali}/')

    with open(smali_path, 'w', encoding='utf-8') as f:
        f.write(code)


def rename_smali_dir(base_dir, pkg_smali):
    """重命名 smali 包目录"""
    old_dir = os.path.join(base_dir, 'smali', SMALI_PKG_OLD)
    new_dir = os.path.join(base_dir, 'smali', pkg_smali)
    if os.path.exists(old_dir):
        # 确保父目录存在
        os.makedirs(os.path.dirname(new_dir), exist_ok=True)
        shutil.move(old_dir, new_dir)
        # 移除空的 com/seth 目录（如果为空）
        seth_dir = os.path.join(base_dir, 'smali', 'com', 'seth')
        com_dir = os.path.join(base_dir, 'smali', 'com')
        try:
            os.rmdir(seth_dir)
            os.rmdir(com_dir)
        except OSError:
            pass  # 目录不为空，保留
    return new_dir


def build_apk(project_dir, output_apk):
    """使用 apktool 构建并签名"""
    # 1. apktool build
    print(f'  [1/3] Building with apktool...')
    result = subprocess.run(
        f'{APKTOOL} b "{project_dir}" -o "{output_apk}.unsigned.apk"',
        shell=True, capture_output=True, encoding='utf-8', errors='replace', timeout=120
    )
    if result.returncode != 0:
        print(f'  [ERROR] apktool build failed:')
        err = (result.stderr or '') + (result.stdout or '')
        if err:
            print(err[-1000:])
        else:
            print('  (no output from apktool)')
        return False
    
    # 2. jarsigner 签名
    print(f'  [2/3] Signing...')
    result = subprocess.run(
        f'jarsigner -verbose -sigalg SHA256withRSA -digestalg SHA-256 '
        f'-keystore "{KEYSTORE}" -storepass {KEY_PASS} '
        f'-keypass {KEY_PASS} -signedjar "{output_apk}.signed.apk" '
        f'"{output_apk}.unsigned.apk" {KEY_ALIAS}',
        shell=True, capture_output=True, encoding='utf-8', errors='replace', timeout=60
    )
    if result.returncode != 0:
        print(f'  [ERROR] jarsign failed:')
        err = (result.stderr or '') + (result.stdout or '')
        if err:
            print(err[-1000:])
        else:
            print('  (no output from jarsigner)')
        return False
    
    # 3. zipalign
    print(f'  [3/3] Aligning...')
    # 查找 zipalign
    zipalign = None
    for p in [
        r'D:\AI\Android\Sdk\build-tools\34.0.0\zipalign.exe',
        r'C:\Android\sdk\build-tools\34.0.0\zipalign.exe',
        r'C:\Android\sdk\build-tools\33.0.2\zipalign.exe',
        r'C:\Android\sdk\build-tools\30.0.3\zipalign.exe',
    ]:
        if os.path.exists(p):
            zipalign = p
            break
    
    if zipalign:
        result = subprocess.run(
            f'"{zipalign}" -f 4 "{output_apk}.signed.apk" "{output_apk}"',
            shell=True, capture_output=True, encoding='utf-8', errors='replace', timeout=30
        )
        if result.returncode != 0:
            print(f'  [WARN] zipalign failed, using signed APK directly')
            shutil.copy2(f'{output_apk}.signed.apk', output_apk)
    else:
        print(f'  [WARN] zipalign not found, copying signed APK')
        shutil.copy2(f'{output_apk}.signed.apk', output_apk)
    
    # 清理中间文件
    for f in [f'{output_apk}.unsigned.apk', f'{output_apk}.signed.apk']:
        try:
            os.remove(f)
        except:
            pass
    
    size = os.path.getsize(output_apk)
    print(f'  [DONE] {output_apk} ({size:,} bytes)')
    return True


def create_apk(cfg):
    """为单个服务创建 APK"""
    apk_id = cfg['id']
    pkg = cfg['pkg']
    pkg_smali = pkg.replace('.', '/')
    app_name = cfg['name']
    service_url = cfg['url']
    orient = cfg['orient']
    lan_port = cfg.get('lan_port', 0)
    service_prefix = cfg.get('service_prefix', '')
    lan_path = cfg.get('lan_path', '/')
    icon_src = os.path.join(ICON_DIR, cfg['icon'])
    apk_name = f'sv-{apk_id}.apk'
    
    print(f'\n{"="*60}')
    print(f'Building: {app_name} ({pkg})')
    print(f'{"="*60}')
    
    # 创建工作目录
    work_dir = os.path.join(APK_DIR, '.temp', f'build-{apk_id}')
    if os.path.exists(work_dir):
        shutil.rmtree(work_dir)
    shutil.copytree(TEMPLATE, work_dir)
    
    # 1. 替换图标
    print(f'  [1/7] Preparing icon...')
    mipmap_dir = os.path.join(work_dir, 'res', 'mipmap-xxxhdpi')
    if os.path.exists(mipmap_dir):
        # 清除旧图标
        for f in os.listdir(mipmap_dir):
            os.remove(os.path.join(mipmap_dir, f))
    prepare_icon(icon_src, mipmap_dir)
    
    # 2. 修改 AndroidManifest.xml
    print(f'  [2/7] Patching manifest...')
    patch_manifest(os.path.join(work_dir, 'AndroidManifest.xml'), pkg, orient)
    
    # 3. 修改 strings.xml
    print(f'  [3/7] Patching strings...')
    patch_strings(os.path.join(work_dir, 'res', 'values', 'strings.xml'), app_name)
    
    # 4. 修改 apktool.yml
    print(f'  [4/7] Patching apktool.yml...')
    patch_apktool_yml(os.path.join(work_dir, 'apktool.yml'), apk_name)
    
    # 5. 重命名 smali 包目录
    print(f'  [5/7] Renaming smali package...')
    new_pkg_dir = rename_smali_dir(work_dir, pkg_smali)
    
    # 6. 修改 smali 文件
    print(f'  [6/7] Patching smali...')
    main_smali = os.path.join(new_pkg_dir, 'MainActivity.smali')
    if os.path.exists(main_smali):
        patch_main_activity(main_smali, pkg_smali)
    else:
        print(f'  [ERROR] MainActivity.smali not found at {main_smali}')
        return False
    
    for fname in os.listdir(new_pkg_dir):
        fpath = os.path.join(new_pkg_dir, fname)
        if fname.endswith('.smali') and fname != 'MainActivity.smali':
            if fname == 'SVWVC.smali':
                patch_sv_wvc(fpath, lan_port, service_prefix, lan_path, pkg_smali)
            else:
                patch_other_smali(fpath, pkg_smali)
    
    # 也修改 android/ 下的 stub 文件（保持不变，它们不引用我们的包名）
    
    # 7. 构建和签名
    print(f'  [7/7] Building APK...')
    output_apk = os.path.join(OUTPUT_DIR, apk_name)
    success = build_apk(work_dir, output_apk)
    
    return success


def main():
    print('尚唯独立 APK 批量构建')
    print(f'模板: {TEMPLATE}')
    print(f'输出: {OUTPUT_DIR}')
    print(f'APK数量: {len(APKS)}')
    
    # 检查前置条件
    if not os.path.exists(TEMPLATE):
        print(f'ERROR: 模板目录不存在: {TEMPLATE}')
        sys.exit(1)
    
    if not os.path.exists(KEYSTORE):
        print(f'ERROR: 签名密钥不存在: {KEYSTORE}')
        sys.exit(1)
    
    # 自动递增 versionCode
    ver_code = bump_version()
    
    # 检查图标
    for cfg in APKS:
        icon_path = os.path.join(ICON_DIR, cfg['icon'])
        if not os.path.exists(icon_path):
            print(f'WARN: 图标不存在: {icon_path}')
    
    results = {}
    for cfg in APKS:
        success = create_apk(cfg)
        results[cfg['id']] = success
    
    # 汇总
    print(f'\n{"="*60}')
    print('Build Summary:')
    print(f'{"="*60}')
    for apk_id, success in results.items():
        status = 'OK' if success else 'FAILED'
        apk_name = f'sv-{apk_id}.apk'
        path = os.path.join(OUTPUT_DIR, apk_name)
        size = os.path.getsize(path) if os.path.exists(path) else 0
        print(f'  {apk_id:10s} {status:6s} {size:>10,} bytes  {apk_name}')


if __name__ == '__main__':
    main()
