# -*- coding: utf-8 -*-

import sys
sys.path.append('..')
import json
import time
import random
import hashlib
import base64
import urllib.parse
import urllib.request
import threading

try:
    from base.spider import Spider
except ImportError:
    from spider import Spider

try:
    import requests
except Exception:
    requests = None

_PARAM_KEY = b"pa42en68iszeygvy"
_IFACE_KEY_B64 = "dkV1a0EmdzE1ejRWQUQza0FZI2ZrTCNyQm5VIVdEaE4="
#站点要用iphone才能打开，安卓安装x浏览器，菜单栏里找到切换UA改为iphone，检测不到iPhone自动跳百度。
_SITE = "https://h5.rykamuzw.ink"
_VER = "1.1.261208"
_CDN = "https://ioscdn25yd.kphtugcy.cn"
_CDNS = ["https://ioscdn25yd.kphtugcy.cn", "https://ydcdn22ios.ygpguirl.cn", "https://pzjxjg.lwlbukres.top"]
_PIC_OLD_HOSTS = ("azvaoa05aw.utpsezgsm.cn", "ios03shevstxq.rwojrajy.cn", "tzrmkv.lwlbukres.top")
_CDN_NAMES = ["默认", "备选", "备用"]
#---------------------域名候选池（换域名时改这里；也可以在 ext 里传 {"site":"https://新域名"}）----------------
_SITE_POOL = [
    "https://h5.rykamuzw.ink",
    "https://guussgj.lzrjtdp3.cc",
]
#---------------------这里填写token---------------------
_DEFAULT_TOKEN = ""
#----------------------token失效源就空了----------------


#-------------------------分类-------------------------------------
# 一级分类：顺序照小程序（/modules/list 返回顺序，表里只是断网兜底）；二级分类挂在各自一级下面，顺序 = 筛选器顺序。
# 二级分类只走 homeContent 的 filters（『全部』v=一级 tid，子项 v=s:<mid>:<sid>），不铺进顶部 tab。
_ALL_ONLY = {"6839a5129c02c870a54452d2"}   # 黑料吃瓜：筛选器只写「全部」，不再拆子类
# 源站已把「黑料吃瓜」从 modules/list 撤掉，小程序里它现在是「推荐」下的子类（16320 条 / 544 页）。
# 这里保留旧一级 tid 当入口，点击后指向真正的那条子类，内容才和小程序一致。
_ALIAS_TABS = [
    ("黑料吃瓜", "6839a5129c02c870a54452d2", "s:67d716798d6a5c89f96d008a:67d7167a8d6a5c89f96d0090"),
]
_TID_ALIAS = {_a: _c for _n, _a, _c in _ALIAS_TABS}
_CAT_RAW = [
    ("🔥推荐", "67d716798d6a5c89f96d008a", [
        ("嫩穴萝莉", "67efea18236ee4dbbbde5c5d"),
        ("禁忌乱伦", "67d716798d6a5c89f96d008c"),
        ("迷奸强奸", "67d716798d6a5c89f96d008d"),
        ("黑料吃瓜", "67d7167a8d6a5c89f96d0090"),
        ("校园霸凌", "67d7167a8d6a5c89f96d0092"),
        ("原创自拍", "67efeb33c7a2abe10988c3d6"),
        ("颜值美女", "67efeb98c7a2abe10988c3e4"),
        ("反差母狗", "67d7167b8d6a5c89f96d009a"),
        ("骚女媚黑", "67d7167a8d6a5c89f96d008f"),
        ("网红直播", "67d7167a8d6a5c89f96d0094"),
        ("偷拍盗摄", "67d7167a8d6a5c89f96d0096"),
        ("淫荡孕妇", "67d7167b8d6a5c89f96d0098"),
        ("绿帽淫妻", "67d7167a8d6a5c89f96d0091"),
        ("人兽大战", "67d7167a8d6a5c89f96d0093"),
        ("缅北禁区", "67d7167a8d6a5c89f96d0095"),
        ("按摩探店", "67d716798d6a5c89f96d008e"),
    ]),
    ("深网", "67d7168a8d6a5c89f96d0101", [
        ("重口调教", "67d7168a8d6a5c89f96d0103"),
        ("人兽杂交", "67d7168b8d6a5c89f96d0104"),
        ("百科杂谈", "67d7168b8d6a5c89f96d0108"),
        ("重口猎奇", "67d7168b8d6a5c89f96d0105"),
        ("街射涂鸦", "67d7168b8d6a5c89f96d0106"),
        ("情色恐怖", "67d7168b8d6a5c89f96d0107"),
        ("真实奸尸", "67d7168b8d6a5c89f96d010a"),
        ("世界禁片", "67d7168b8d6a5c89f96d0109"),
        ("足拳脚", "67d7168b8d6a5c89f96d010b"),
    ]),
    ("暗网", "67d716888d6a5c89f96d00f8", [
        ("人间鬼父", "67d716898d6a5c89f96d00f9"),
        ("N号房", "67d716898d6a5c89f96d00fa"),
        ("恶心恐怖", "67d716898d6a5c89f96d00fb"),
        ("暴力奸杀", "67d716898d6a5c89f96d00fc"),
        ("战火纷飞", "67d716898d6a5c89f96d00fd"),
        ("事故现场", "67d716898d6a5c89f96d00fe"),
        ("灵异玄幻", "67d7168a8d6a5c89f96d0100"),
        ("残暴虐杀", "67d716898d6a5c89f96d00ff"),
    ]),
    ("热门", "67d717b4b1072484bd5cdc7c", [
        ("幼女萝莉", "68e8b4527240eff73f7d5244"),
        ("真实乱伦", "67d717b5b1072484bd5cdc7e"),
        ("黑料曝光", "67d717b5b1072484bd5cdc7f"),
        ("反差母狗", "67d717b5b1072484bd5cdc80"),
        ("淫妻分享", "67d717b5b1072484bd5cdc81"),
        ("原创自拍", "67f3d9147b2ce40b1ddd07fa"),
    ]),
    ("萝莉岛", "67efe8ec0b23099debd44245", [
         ("破处", "67efe9370b23099debd4424c"),
         ("初中", "67efe97b0b23099debd44250"),
         ("小学", "67efe9a00b23099debd44255"),
         ("小马", "67efe9b2236ee4dbbbde5c55"),
         ("萝莉", "67efe9c3236ee4dbbbde5c58"),
    ]),
    ("发现", "68537a49afbcbae61b431860", [
        ("最新", "6853b9deafbcbae61b431904"),
        ("学生", "68537a9aafbcbae61b43186d"),
        ("ai短剧", "6a9a820218eca31e49ff6a4f"),
        ("巨乳", "68537a7cafbcbae61b431865"),
        ("美臀", "68537a89afbcbae61b431868"),
        ("女儿", "68537aa7afbcbae61b431870"),
        ("乱伦", "68538020afbcbae61b43189f"),
        ("白虎", "68538037afbcbae61b4318a2"),
        ("内射", "68538046afbcbae61b4318a5"),
        ("颜值", "68538055afbcbae61b4318a8"),
        ("少妇", "68538062afbcbae61b4318ab"),
        ("裸贷", "69674598daf84e612068173e"),
    ]),
    ("分享交友", "67d717b5b1072484bd5cdc82", [
        ("绿友换妻", "67d717b6b1072484bd5cdc84"),
        ("自拍分享", "67d717b6b1072484bd5cdc83"),
        ("单男交友", "67d717b6b1072484bd5cdc85"),
        ("单女撩汉", "67d717b6b1072484bd5cdc87"),
        ("同性交友", "67d717b6b1072484bd5cdc88"),
        ("同城交友", "67d717b6b1072484bd5cdc86"),
    ]),
    ("伦理", "67d7167b8d6a5c89f96d009b", [
        ("母子通奸", "67d7167b8d6a5c89f96d009c"),
        ("父女忌恋", "67d7167b8d6a5c89f96d009d"),
        ("兄妹相爱", "67d7167c8d6a5c89f96d009e"),
        ("姐弟情深", "67d7167c8d6a5c89f96d009f"),
        ("偷腥嫂子", "67d7167c8d6a5c89f96d00a0"),
        ("舅侄畸恋", "67d7167d8d6a5c89f96d00a6"),
        ("偷欢小姨子", "67d7167c8d6a5c89f96d00a4"),
        ("儿媳诱惑", "67d7167c8d6a5c89f96d00a2"),
        ("全家乱P", "67d7167c8d6a5c89f96d00a1"),
        ("最爱岳母", "67d7167d8d6a5c89f96d00a7"),
        ("祖孙乱伦", "67d7167c8d6a5c89f96d00a5"),
        ("师生淫乱", "67d7167c8d6a5c89f96d00a3"),
    ]),
    ("恐怖百科", "67d717b6b1072484bd5cdc89", [
        ("重口猎奇", "67d717b7b1072484bd5cdc8a"),
        ("奇趣百科", "67d717b8b1072484bd5cdc94"),
        ("街射抄底", "67d717b7b1072484bd5cdc8e"),
        ("孕妇母乳", "67d717b7b1072484bd5cdc8b"),
    ]),
    ("黑料吃瓜", "6839a5129c02c870a54452d2", [
    ]),
    ("发现精彩", "67d717b8b1072484bd5cdc90", [
        ("AI短剧", "67d717b7b1072484bd5cdc8c"),
        ("直播裸聊", "67d717b8b1072484bd5cdc95"),
        ("品茶约炮", "67d717b9b1072484bd5cdc96"),
        ("唯美写真", "67f3da4d7b2ce40b1ddd0808"),
        ("春药迷奸", "67d717b7b1072484bd5cdc8d"),
        ("捉奸霸凌", "67d717b7b1072484bd5cdc8f"),
    ]),
    ("少女", "67f09972ef55fec5dc6071d6", [
        ("学生", "67f09988ef55fec5dc6071d9"),
        ("自慰", "67f099a0ef55fec5dc6071dc"),
        ("潮喷", "67f099b3ef55fec5dc6071df"),
        ("巨乳", "67f099c4ef55fec5dc6071e2"),
        ("白虎", "67f099dfef55fec5dc6071e5"),
        ("足交", "67f099f0ef55fec5dc6071e8"),
        ("内射", "67f09a02ef55fec5dc6071eb"),
        ("百合", "67f09a0eef55fec5dc6071ee"),
    ]),
    ("制服", "67d7168c8d6a5c89f96d010c", [
        ("洛丽塔秀", "67d7168c8d6a5c89f96d010d"),
        ("JK嫩妹", "67d7168c8d6a5c89f96d010e"),
        ("风骚空姐", "67d7168c8d6a5c89f96d010f"),
        ("OL职场", "67d7168c8d6a5c89f96d0110"),
        ("性感丝袜", "67d7168c8d6a5c89f96d0111"),
        ("古风情缘", "67d7168c8d6a5c89f96d0112"),
        ("性奴女仆", "67d7168d8d6a5c89f96d0113"),
        ("纯情护士", "67d7168d8d6a5c89f96d0114"),
        ("浪荡婚纱", "67d7168d8d6a5c89f96d0115"),
        ("学妹校服", "67d7168d8d6a5c89f96d0116"),
        ("兔女诱惑", "67d7168d8d6a5c89f96d0117"),
        ("次元来袭", "67d7168d8d6a5c89f96d0118"),
    ]),
    ("国产", "67d7167d8d6a5c89f96d00a8", [
        ("SM调教", "67d7167f8d6a5c89f96d00b5"),
        ("勾引搭讪", "67d7167e8d6a5c89f96d00ad"),
        ("群P群战", "67d7167e8d6a5c89f96d00ac"),
        ("美乳巨臀", "67d7167e8d6a5c89f96d00af"),
        ("女子SPA", "67d7167e8d6a5c89f96d00b1"),
        ("裸聊实录", "67d7167e8d6a5c89f96d00b4"),
        ("熟女少妇", "67d7167e8d6a5c89f96d00b2"),
        ("车震野战", "67d7167d8d6a5c89f96d00ab"),
        ("偷窥偷拍", "67eff3e779a2550b8ca64f3d"),
        ("高潮喷水", "67d7167d8d6a5c89f96d00a9"),
        ("TS伪娘", "67d7167f8d6a5c89f96d00b9"),
        ("彩虹天堂", "67d7167f8d6a5c89f96d00bc"),
        ("探花大神", "67d7167e8d6a5c89f96d00b0"),
        ("明星淫梦", "67d7167f8d6a5c89f96d00b8"),
        ("经典三级", "67d7167f8d6a5c89f96d00bb"),
        ("成人综艺", "67d7167f8d6a5c89f96d00ba"),
    ]),
    ("禁漫", "67d716808d6a5c89f96d00bd", [
        ("AI短剧", "67eff5ce79a2550b8ca64f59"),
        ("H动漫", "67d716808d6a5c89f96d00bf"),
        ("3D动画", "67d716808d6a5c89f96d00be"),
        ("原神", "67d716808d6a5c89f96d00c0"),
        ("崩坏", "67d716808d6a5c89f96d00c1"),
        ("斗罗大陆", "67d716808d6a5c89f96d00c2"),
        ("连载动漫", "67d716818d6a5c89f96d00c3"),
        ("守望先锋", "67d716818d6a5c89f96d00c5"),
        ("王者荣耀", "67d716818d6a5c89f96d00c4"),
        ("MMD", "67d716818d6a5c89f96d00c7"),
        ("VAM", "67d716818d6a5c89f96d00c6"),
        ("绝区零", "67eff5b979a2550b8ca64f56"),
    ]),
    ("网黄", "67d716868d6a5c89f96d00e6", [
        ("玩偶姐姐", "67d716868d6a5c89f96d00e8"),
        ("柚子猫", "67d716878d6a5c89f96d00ed"),
        ("刘玥", "67d716868d6a5c89f96d00e9"),
        ("Cola酱", "67d716888d6a5c89f96d00f6"),
        ("辛尤里", "67d716878d6a5c89f96d00eb"),
        ("NicoLove", "67d716888d6a5c89f96d00f5"),
        ("台北娜娜", "67d716868d6a5c89f96d00ea"),
        ("唐伯虎", "67d716868d6a5c89f96d00e7"),
        ("粉色情人", "67d716878d6a5c89f96d00ec"),
        ("Daisybaby", "67d716888d6a5c89f96d00f4"),
        ("台湾粉红兔", "67d716878d6a5c89f96d00ef"),
        ("棒棒糖", "67d716878d6a5c89f96d00f0"),
    ]),
    ("AV", "67d716818d6a5c89f96d00c8", [
        ("精选无码", "67d716828d6a5c89f96d00ca"),
        ("中文字幕", "67d716828d6a5c89f96d00c9"),
        ("家庭乱伦", "67d716828d6a5c89f96d00cc"),
        ("无码FC2", "67d716828d6a5c89f96d00cd"),
        ("水果派", "67d716838d6a5c89f96d00d2"),
        ("VR人妻", "67d716828d6a5c89f96d00cb"),
        ("黑鬼巨根", "67d716828d6a5c89f96d00ce"),
        ("群交轮奸", "67d716828d6a5c89f96d00d0"),
        ("职场侵犯", "67d716828d6a5c89f96d00cf"),
        ("素人搭讪", "67d716838d6a5c89f96d00d4"),
        ("电车痴汉", "67d716838d6a5c89f96d00d1"),
        ("日韩三级", "67d716838d6a5c89f96d00d3"),
    ]),
    ("欧美", "67f0a541ef55fec5dc607298", [
        ("欧美精选", "67f0a55bef55fec5dc60729b"),
        ("欧美剧情", "67f0a56fef55fec5dc60729e"),
        ("多P群交", "67f0a587ef55fec5dc6072a1"),
        ("黑鬼大屌", "67f0a599ef55fec5dc6072a4"),
        ("街头搭讪", "67f0a5a9ef55fec5dc6072a7"),
        ("欧美女同", "67f0a5bfef55fec5dc6072aa"),
        ("欧美人兽", "67f0a5cfef55fec5dc6072ad"),
        ("欧美人妖", "67f0a5ddef55fec5dc6072b0"),
    ]),
    ("传媒", "67d716838d6a5c89f96d00d5", [
        ("麻豆传媒", "67d716838d6a5c89f96d00d6"),
        ("蜜桃传媒", "67d716848d6a5c89f96d00da"),
        ("91制片厂", "67d716848d6a5c89f96d00d7"),
        ("糖心Vlog", "67d716848d6a5c89f96d00d9"),
        ("精东影业", "67d716848d6a5c89f96d00dc"),
        ("性视界", "67d716848d6a5c89f96d00dd"),
        ("JVID", "67d716858d6a5c89f96d00e1"),
        ("兔子先生", "67d716848d6a5c89f96d00de"),
        ("天美传媒", "67d716848d6a5c89f96d00db"),
        ("爱豆传媒", "67f09d4bef55fec5dc607224"),
        ("SA国际", "67d716858d6a5c89f96d00e2"),
        ("星空无限", "67d716848d6a5c89f96d00d8"),
        ("SWAG", "67d716858d6a5c89f96d00e3"),
        ("扣扣传媒", "67d716848d6a5c89f96d00df"),
        ("果冻传媒", "67d716858d6a5c89f96d00e0"),
        ("皇家华人", "67d716858d6a5c89f96d00e4"),
    ]),
]

_BLOCK_WORDS = ("gggt6", "tty6", "初tt66", "小ttrr", "tttr马", "55tt年")
# 二级分类是否也铺成顶部 tab（False=只走筛选器，推荐；True 顶部会多出上百个 tab）
_SUB_AS_TAB = False
# 顶部一级 tab 的来源：False=固定用 _CAT_RAW（小程序现在显示的这 18 个）；True=改用接口完整模块表
# （接口已改版，含 50+ 个漫画类栏目，选 True 会一次铺出全部）
_TABS_FROM_API = False


def _cat_blocked(name):
    _s = str(name or "")
    return any(_w in _s for _w in _BLOCK_WORDS)


_CAT_TREE = [(n, m, [(sn, sid) for sn, sid in subs if not _cat_blocked(sn)])
             for n, m, subs in _CAT_RAW if not _cat_blocked(n)]
LABELS = [(n, m) for n, m, _subs in _CAT_TREE]
_SUBS = {m: [sid for _sn, sid in subs] for n, m, subs in _CAT_TREE}
_SUB_NAME = {sid: sn for n, m, subs in _CAT_TREE for sn, sid in subs}
_SUB_TOTAL = {}
_PIC_CACHE = {}
_CARD = {"type": "rect", "ratio": 1.78}

_AES_SBOX = [
    0x63,0x7c,0x77,0x7b,0xf2,0x6b,0x6f,0xc5,0x30,0x01,0x67,0x2b,0xfe,0xd7,0xab,0x76,
    0xca,0x82,0xc9,0x7d,0xfa,0x59,0x47,0xf0,0xad,0xd4,0xa2,0xaf,0x9c,0xa4,0x72,0xc0,
    0xb7,0xfd,0x93,0x26,0x36,0x3f,0xf7,0xcc,0x34,0xa5,0xe5,0xf1,0x71,0xd8,0x31,0x15,
    0x04,0xc7,0x23,0xc3,0x18,0x96,0x05,0x9a,0x07,0x12,0x80,0xe2,0xeb,0x27,0xb2,0x75,
    0x09,0x83,0x2c,0x1a,0x1b,0x6e,0x5a,0xa0,0x52,0x3b,0xd6,0xb3,0x29,0xe3,0x2f,0x84,
    0x53,0xd1,0x00,0xed,0x20,0xfc,0xb1,0x5b,0x6a,0xcb,0xbe,0x39,0x4a,0x4c,0x58,0xcf,
    0xd0,0xef,0xaa,0xfb,0x43,0x4d,0x33,0x85,0x45,0xf9,0x02,0x7f,0x50,0x3c,0x9f,0xa8,
    0x51,0xa3,0x40,0x8f,0x92,0x9d,0x38,0xf5,0xbc,0xb6,0xda,0x21,0x10,0xff,0xf3,0xd2,
    0xcd,0x0c,0x13,0xec,0x5f,0x97,0x44,0x17,0xc4,0xa7,0x7e,0x3d,0x64,0x5d,0x19,0x73,
    0x60,0x81,0x4f,0xdc,0x22,0x2a,0x90,0x88,0x46,0xee,0xb8,0x14,0xde,0x5e,0x0b,0xdb,
    0xe0,0x32,0x3a,0x0a,0x49,0x06,0x24,0x5c,0xc2,0xd3,0xac,0x62,0x91,0x95,0xe4,0x79,
    0xe7,0xc8,0x37,0x6d,0x8d,0xd5,0x4e,0xa9,0x6c,0x56,0xf4,0xea,0x65,0x7a,0xae,0x08,
    0xba,0x78,0x25,0x2e,0x1c,0xa6,0xb4,0xc6,0xe8,0xdd,0x74,0x1f,0x4b,0xbd,0x8b,0x8a,
    0x70,0x3e,0xb5,0x66,0x48,0x03,0xf6,0x0e,0x61,0x35,0x57,0xb9,0x86,0xc1,0x1d,0x9e,
    0xe1,0xf8,0x98,0x11,0x69,0xd9,0x8e,0x94,0x9b,0x1e,0x87,0xe9,0xce,0x55,0x28,0xdf,
    0x8c,0xa1,0x89,0x0d,0xbf,0xe6,0x42,0x68,0x41,0x99,0x2d,0x0f,0xb0,0x54,0xbb,0x16
]
_AES_INV_SBOX = [0] * 256
for _i, _v in enumerate(_AES_SBOX):
    _AES_INV_SBOX[_v] = _i
_AES_RCON = [0x01,0x02,0x04,0x08,0x10,0x20,0x40,0x80,0x1b,0x36,0x6c,0xd8,0xab,0x4d]

def _xtime(a):
    return ((a << 1) ^ 0x1b) & 0xff if a & 0x80 else (a << 1) & 0xff

def _gmul(a, b):
    r = 0
    for _ in range(8):
        if b & 1:
            r ^= a
        a = _xtime(a)
        b >>= 1
    return r

def _aes_expand(key):
    nk = len(key) // 4
    nr = nk + 6
    w = [int.from_bytes(key[i*4:(i+1)*4], "big") for i in range(nk)]
    for i in range(nk, 4 * (nr + 1)):
        t = w[i-1]
        if i % nk == 0:
            t = (_AES_SBOX[(t >> 16) & 0xff] << 24 |
                 _AES_SBOX[(t >> 8) & 0xff] << 16 |
                 _AES_SBOX[t & 0xff] << 8 |
                 _AES_SBOX[(t >> 24) & 0xff]) ^ (_AES_RCON[i // nk - 1] << 24)
        elif nk > 6 and i % nk == 4:
            t = (_AES_SBOX[(t >> 24) & 0xff] << 24 |
                 _AES_SBOX[(t >> 16) & 0xff] << 16 |
                 _AES_SBOX[(t >> 8) & 0xff] << 8 |
                 _AES_SBOX[t & 0xff])
        w.append(w[i-nk] ^ t)
    return w, nr

def _sub_bytes(s):
    return [_AES_SBOX[x] for x in s]

def _inv_sub_bytes(s):
    return [_AES_INV_SBOX[x] for x in s]

def _shift_rows(s):
    return [s[0], s[5], s[10], s[15], s[4], s[9], s[14], s[3], s[8], s[13], s[2], s[7], s[12], s[1], s[6], s[11]]

def _inv_shift_rows(s):
    return [s[0], s[13], s[10], s[7], s[4], s[1], s[14], s[11], s[8], s[5], s[2], s[15], s[12], s[9], s[6], s[3]]

def _mix_col(s):
    o = [0] * 16
    for c in range(4):
        a = s[4*c:4*c+4]
        o[4*c+0] = _gmul(a[0], 2) ^ _gmul(a[1], 3) ^ a[2] ^ a[3]
        o[4*c+1] = a[0] ^ _gmul(a[1], 2) ^ _gmul(a[2], 3) ^ a[3]
        o[4*c+2] = a[0] ^ a[1] ^ _gmul(a[2], 2) ^ _gmul(a[3], 3)
        o[4*c+3] = _gmul(a[0], 3) ^ a[1] ^ a[2] ^ _gmul(a[3], 2)
    return o

def _inv_mix_col(s):
    o = [0] * 16
    for c in range(4):
        a = s[4*c:4*c+4]
        o[4*c+0] = _gmul(a[0], 14) ^ _gmul(a[1], 11) ^ _gmul(a[2], 13) ^ _gmul(a[3], 9)
        o[4*c+1] = _gmul(a[0], 9) ^ _gmul(a[1], 14) ^ _gmul(a[2], 11) ^ _gmul(a[3], 13)
        o[4*c+2] = _gmul(a[0], 13) ^ _gmul(a[1], 9) ^ _gmul(a[2], 14) ^ _gmul(a[3], 11)
        o[4*c+3] = _gmul(a[0], 11) ^ _gmul(a[1], 13) ^ _gmul(a[2], 9) ^ _gmul(a[3], 14)
    return o

def _add_rk(s, w, rnd):
    rk = []
    for i in range(4):
        rk.extend(w[rnd*4+i].to_bytes(4, "big"))
    return [a ^ b for a, b in zip(s, rk)]

_EXPAND_CACHE = {}
def _aes_expand_cached(key):
    c = _EXPAND_CACHE.get(key)
    if c is None:
        c = _aes_expand(key)
        if len(_EXPAND_CACHE) < 8:
            _EXPAND_CACHE[key] = c
    return c


def _tt_xtime(a):
    return ((a << 1) ^ 0x1b) & 0xff if a & 0x80 else (a << 1) & 0xff

def _tt_gmul(a, b):
    r = 0
    for _ in range(8):
        if b & 1:
            r ^= a
        a = _tt_xtime(a)
        b >>= 1
    return r

def _tt_build_td():
    td0, td1, td2, td3 = [], [], [], []
    for x in range(256):
        v = _AES_INV_SBOX[x]
        m9 = _tt_gmul(v, 0x09)
        mb = _tt_gmul(v, 0x0b)
        md = _tt_gmul(v, 0x0d)
        me = _tt_gmul(v, 0x0e)
        td0.append(me | (m9 << 8) | (md << 16) | (mb << 24))
        td1.append(mb | (me << 8) | (m9 << 16) | (md << 24))
        td2.append(md | (mb << 8) | (me << 16) | (m9 << 24))
        td3.append(m9 | (md << 8) | (mb << 16) | (me << 24))
    return td0, td1, td2, td3

_TTD0, _TTD1, _TTD2, _TTD3 = _tt_build_td()

def _tt_key_exp(key):
    nk = len(key) // 4
    nr = nk + 6
    w = [int.from_bytes(key[i*4:(i+1)*4], "big") for i in range(nk)]
    for i in range(nk, 4 * (nr + 1)):
        t = w[i-1]
        if i % nk == 0:
            t = (_AES_SBOX[(t >> 16) & 0xff] << 24 | _AES_SBOX[(t >> 8) & 0xff] << 16 | _AES_SBOX[t & 0xff] << 8 | _AES_SBOX[(t >> 24) & 0xff]) ^ (_AES_RCON[i // nk - 1] << 24)
        elif nk > 6 and i % nk == 4:
            t = (_AES_SBOX[(t >> 24) & 0xff] << 24 | _AES_SBOX[(t >> 16) & 0xff] << 16 | _AES_SBOX[(t >> 8) & 0xff] << 8 | _AES_SBOX[t & 0xff])
        w.append(w[i-nk] ^ t)
    return [b"".join(x.to_bytes(4, "big") for x in w[i:i+4]) for i in range(0, 4 * (nr + 1), 4)], nr

def _tt_inv_mix(a0, a1, a2, a3):
    return (_tt_gmul(a0, 0x0e) ^ _tt_gmul(a1, 0x0b) ^ _tt_gmul(a2, 0x0d) ^ _tt_gmul(a3, 0x09),
            _tt_gmul(a0, 0x09) ^ _tt_gmul(a1, 0x0e) ^ _tt_gmul(a2, 0x0b) ^ _tt_gmul(a3, 0x0d),
            _tt_gmul(a0, 0x0d) ^ _tt_gmul(a1, 0x09) ^ _tt_gmul(a2, 0x0e) ^ _tt_gmul(a3, 0x0b),
            _tt_gmul(a0, 0x0b) ^ _tt_gmul(a1, 0x0d) ^ _tt_gmul(a2, 0x09) ^ _tt_gmul(a3, 0x0e))

def _tt_inv_rks(rks, nr):
    irks = []
    for rnd in range(nr + 1):
        rk = rks[rnd]
        words = []
        for c in range(4):
            a0, a1, a2, a3 = rk[4*c], rk[4*c+1], rk[4*c+2], rk[4*c+3]
            if 1 <= rnd <= nr - 1:
                b0, b1, b2, b3 = _tt_inv_mix(a0, a1, a2, a3)
            else:
                b0, b1, b2, b3 = a0, a1, a2, a3
            words.append(b0 | (b1 << 8) | (b2 << 16) | (b3 << 24))
        irks.append(words)
    return irks

def _tt_dec_block(irks, block, nr):
    w0 = int.from_bytes(block[0:4], "little") ^ irks[nr][0]
    w1 = int.from_bytes(block[4:8], "little") ^ irks[nr][1]
    w2 = int.from_bytes(block[8:12], "little") ^ irks[nr][2]
    w3 = int.from_bytes(block[12:16], "little") ^ irks[nr][3]
    for rnd in range(nr - 1, 0, -1):
        rk = irks[rnd]
        w0, w1, w2, w3 = (
            _TTD0[w0 & 0xff] ^ _TTD1[(w3 >> 8) & 0xff] ^ _TTD2[(w2 >> 16) & 0xff] ^ _TTD3[(w1 >> 24) & 0xff] ^ rk[0],
            _TTD0[w1 & 0xff] ^ _TTD1[(w0 >> 8) & 0xff] ^ _TTD2[(w3 >> 16) & 0xff] ^ _TTD3[(w2 >> 24) & 0xff] ^ rk[1],
            _TTD0[w2 & 0xff] ^ _TTD1[(w1 >> 8) & 0xff] ^ _TTD2[(w0 >> 16) & 0xff] ^ _TTD3[(w3 >> 24) & 0xff] ^ rk[2],
            _TTD0[w3 & 0xff] ^ _TTD1[(w2 >> 8) & 0xff] ^ _TTD2[(w1 >> 16) & 0xff] ^ _TTD3[(w0 >> 24) & 0xff] ^ rk[3])
    rk = irks[0]
    o = [_AES_INV_SBOX[w0 & 0xff] ^ (rk[0] & 0xff),
         _AES_INV_SBOX[(w3 >> 8) & 0xff] ^ ((rk[0] >> 8) & 0xff),
         _AES_INV_SBOX[(w2 >> 16) & 0xff] ^ ((rk[0] >> 16) & 0xff),
         _AES_INV_SBOX[(w1 >> 24) & 0xff] ^ ((rk[0] >> 24) & 0xff),
         _AES_INV_SBOX[w1 & 0xff] ^ (rk[1] & 0xff),
         _AES_INV_SBOX[(w0 >> 8) & 0xff] ^ ((rk[1] >> 8) & 0xff),
         _AES_INV_SBOX[(w3 >> 16) & 0xff] ^ ((rk[1] >> 16) & 0xff),
         _AES_INV_SBOX[(w2 >> 24) & 0xff] ^ ((rk[1] >> 24) & 0xff),
         _AES_INV_SBOX[w2 & 0xff] ^ (rk[2] & 0xff),
         _AES_INV_SBOX[(w1 >> 8) & 0xff] ^ ((rk[2] >> 8) & 0xff),
         _AES_INV_SBOX[(w0 >> 16) & 0xff] ^ ((rk[2] >> 16) & 0xff),
         _AES_INV_SBOX[(w3 >> 24) & 0xff] ^ ((rk[2] >> 24) & 0xff),
         _AES_INV_SBOX[w3 & 0xff] ^ (rk[3] & 0xff),
         _AES_INV_SBOX[(w2 >> 8) & 0xff] ^ ((rk[3] >> 8) & 0xff),
         _AES_INV_SBOX[(w1 >> 16) & 0xff] ^ ((rk[3] >> 16) & 0xff),
         _AES_INV_SBOX[(w0 >> 24) & 0xff] ^ ((rk[3] >> 24) & 0xff)]
    return bytes(o)

def _tt_cbc_decrypt(key, iv, data):
    data = data[:len(data) - len(data) % 16]
    if len(data) < 16:
        return b""
    rks, nr = _tt_key_exp(key)
    irks = _tt_inv_rks(rks, nr)
    out = b""
    prev = iv
    for i in range(0, len(data), 16):
        blk = data[i:i+16]
        dec = _tt_dec_block(irks, blk, nr)
        out += bytes(a ^ b for a, b in zip(dec, prev))
        prev = blk
    return _pkcs7_unpad(out)

def _aes_encrypt_block(key, block):
    w, nr = _aes_expand_cached(key)
    s = _add_rk(list(block), w, 0)
    for rnd in range(1, nr):
        s = _sub_bytes(s)
        s = _shift_rows(s)
        s = _mix_col(s)
        s = _add_rk(s, w, rnd)
    s = _sub_bytes(s)
    s = _shift_rows(s)
    s = _add_rk(s, w, nr)
    return bytes(s)

def _aes_decrypt_block(key, block):
    w, nr = _aes_expand_cached(key)
    s = _add_rk(list(block), w, nr)
    for rnd in range(nr-1, 0, -1):
        s = _inv_shift_rows(s)
        s = _inv_sub_bytes(s)
        s = _add_rk(s, w, rnd)
        s = _inv_mix_col(s)
    s = _inv_shift_rows(s)
    s = _inv_sub_bytes(s)
    s = _add_rk(s, w, 0)
    return bytes(s)

def _pkcs7_pad(data):
    pad = 16 - len(data) % 16
    return data + bytes([pad]) * pad

def _pkcs7_unpad(data):
    if not data:
        return data
    pad = data[-1]
    if 1 <= pad <= 16 and len(data) >= pad and data[-pad:] == bytes([pad]) * pad:
        return data[:-pad]
    return data

def _aes_cbc_encrypt(key, iv, data):
    try:
        from javax.crypto import Cipher
        from javax.crypto.spec import SecretKeySpec, IvParameterSpec
        from jarray import array as _jarray
        cipher = Cipher.getInstance("AES/CBC/PKCS5Padding")
        cipher.init(Cipher.ENCRYPT_MODE, SecretKeySpec(_jarray(key, "b"), "AES"), IvParameterSpec(_jarray(iv, "b")))
        out = cipher.doFinal(_jarray(_pkcs7_pad(data), "b"))
        return bytes(bytearray(out))
    except Exception:
        pass
    try:
        from Crypto.Cipher import AES as _PAES
        c = _PAES.new(key, _PAES.MODE_CBC, iv)
        return c.encrypt(_pkcs7_pad(data))
    except Exception:
        pass
    data = _pkcs7_pad(data)
    out = b""
    prev = iv
    for i in range(0, len(data), 16):
        blk = bytes(a ^ b for a, b in zip(data[i:i+16], prev))
        enc = _aes_encrypt_block(key, blk)
        out += enc
        prev = enc
    return out

def _aes_cbc_decrypt(key, iv, data):
    try:
        from javax.crypto import Cipher
        from javax.crypto.spec import SecretKeySpec, IvParameterSpec
        from jarray import array as _jarray
        cipher = Cipher.getInstance("AES/CBC/PKCS5Padding")
        cipher.init(Cipher.DECRYPT_MODE, SecretKeySpec(_jarray(key, "b"), "AES"), IvParameterSpec(_jarray(iv, "b")))
        out = cipher.doFinal(_jarray(data, "b"))
        return bytes(bytearray(out))
    except Exception:
        pass
    try:
        from Crypto.Cipher import AES as _PAES
        c = _PAES.new(key, _PAES.MODE_CBC, iv)
        return _pkcs7_unpad(c.decrypt(data))
    except Exception:
        pass
    return _tt_cbc_decrypt(key, iv, data)

def _tm_hex(data):
    return "".join("%02x" % b for b in data)

def _em(obj):
    raw = json.dumps(obj, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return base64.b64encode(_aes_cbc_encrypt(_PARAM_KEY, _PARAM_KEY, raw)).decode()

def _dm(data_b64):
    r = (data_b64 + "").replace("\n", "").replace("\r", "").strip()
    o = base64.b64decode(_IFACE_KEY_B64).decode("utf-8")
    _pad = "=" * (-len(r) % 4)
    try:
        s = base64.b64decode(r + _pad)
    except Exception:
        s = base64.b64decode(r + _pad, altchars=b"-_")
    if len(s) <= 12:
        raise ValueError("bad payload")
    a = s[:12]
    l = list(o.encode("utf-8")) + list(a)
    t = bytes.fromhex(_tm_hex(l))
    c = len(l) // 2
    u = base64.b64encode(hashlib.sha256(t).digest()).decode()
    f = base64.b64decode(u)[8:24]
    d = f + bytes(l[:c])
    p = bytes.fromhex(_tm_hex(d))
    h = base64.b64decode(base64.b64encode(hashlib.sha256(p).digest()).decode())
    m = bytes(l[c:]) + f
    y = bytes.fromhex(_tm_hex(m))
    g = base64.b64decode(base64.b64encode(hashlib.sha256(y).digest()).decode())
    v = h[:8] + g[8:24] + h[24:]
    b = bytes.fromhex(_tm_hex(v))
    w = g[:4] + h[12:20] + g[28:]
    iv = bytes.fromhex(_tm_hex(w))
    ct = s[12:]
    pt = _aes_cbc_decrypt(b, iv, ct)
    return json.loads(pt.decode("utf-8"))

class Spider(Spider):
    def getName(self):
        return "暗网天堂"

    def init(self, extend):
        self._devid = "".join(random.choice("0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz") for _ in range(16)) + str(int(time.time() * 1000))
        self._lk = threading.RLock()
        self._cat_pic = {}
        self._token = ""
        self._token_at = 0
        _ext = extend
        if isinstance(_ext, str):
            _s = _ext.strip()
            if _s.startswith("{"):
                try:
                    _ext = json.loads(_s)
                except Exception:
                    _ext = _s
            else:
                _ext = _s
        _site = ""
        _dbg = False
        if isinstance(_ext, dict):
            if _ext.get("token"):
                self._token = str(_ext.get("token"))
                self._token_at = time.time()
            _site = str(_ext.get("site") or _ext.get("host") or _ext.get("url") or "")
            _dbg = bool(_ext.get("debug"))
        elif isinstance(_ext, str):
            if _ext.startswith("eyJ"):
                self._token = _ext
                self._token_at = time.time()
            elif _ext.startswith("http"):
                _site = _ext
        if not self._token and _DEFAULT_TOKEN:
            self._token = _DEFAULT_TOKEN
            self._token_at = time.time()
        self._debug = _dbg
        self._site_pool = []
        if _site:
            for _u in str(_site).replace(",", "\n").split("\n"):
                _u = _u.strip().rstrip("/")
                if _u and _u not in self._site_pool:
                    self._site_pool.append(_u)
        for _u in _SITE_POOL:
            _u = str(_u).strip().rstrip("/")
            if _u and _u not in self._site_pool:
                self._site_pool.append(_u)
        self._site = self._site_pool[0] if self._site_pool else _SITE
        self._site_ok = False
        self._site_checked = 0
        self._cats = None
        self._mods = {}
        self._cat_at = 0
        self._list_cache = {}
        self._detail_cache = {}
        self._play_cache = {}
        self._last_err = ""
        self._sess = None
        if requests is not None:
            try:
                self._sess = requests.Session()
            except Exception:
                self._sess = None
        self._inflight = {}
        try:
            threading.Thread(target=self._ensure_login, daemon=True).start()
        except Exception:
            pass

    def _boot(self):
        try:
            cats = self._load_cats()
            if cats:
                try:
                    self.categoryContent(cats[0]["type_id"], 1, True, {})
                except Exception:
                    pass
        except Exception:
            pass

    def _log(self, *a):
        if getattr(self, "_debug", False):
            try:
                print("[anwang]", *a)
            except Exception:
                pass

    def _probe(self, base):
        # ★必检②(方法级) 网关探活：/modules/list 返 JSON code|data 才算真网关
        _base = str(base).rstrip("/")
        if not _base.startswith("http"):
            return False
        url = _base + "/api/app/modules/list?data=" + urllib.parse.quote(_em({}))
        hdr = {
            "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 13_2_3 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/13.0.3 Mobile/15E148 Safari/604.1",
            "X-User-Agent": self._ua_header(),
            "Referer": _base + "/",
        }
        txt = ""
        try:
            req = urllib.request.Request(url, headers=hdr, method="GET")
            with urllib.request.urlopen(req, timeout=6) as resp:
                txt = resp.read().decode("utf-8", "ignore")
        except Exception:
            txt = ""
        if not txt and self._sess is not None:
            try:
                r = self._sess.get(url, headers=hdr, timeout=6)
                txt = r.text or ""
            except Exception:
                txt = ""
        if txt:
            try:
                j = json.loads(txt)
                if isinstance(j, dict) and ("code" in j or "data" in j):
                    return True
            except Exception:
                pass
        self._log("probe fail", _base)
        return False

    def _pick_site(self):
        self._site_checked = time.time()
        try:
            for _u in self._site_pool[:6]:
                if self._probe(_u):
                    self._site = _u
                    self._site_ok = True
                    self._log("site ok", _u)
                    return True
        except Exception:
            pass
        self._site_ok = True
        self._log("no site reachable")
        return False

    def _ua_header(self):
        return "BuildID=com.abc.Butterfly;SysType=ios;DevID=%s;Ver=%s;DevType=ios;Terminal=1;IsH5=1" % (self._devid, _VER)

    def _headers(self):
        h = {
            "Content-Type": "application/json",
            "X-User-Agent": self._ua_header(),
            "Referer": self._site + "/",
            "Origin": self._site,
            "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 13_2_3 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/13.0.3 Mobile/15E148 Safari/604.1",
        }
        if self._token:
            h["Authorization"] = self._token
        return h

    def _http_java(self, method, url, body, headers):
        try:
            from java.net import URL
            from java.io import BufferedReader, InputStreamReader, ByteArrayOutputStream
            from jarray import array as _jarray
            conn = URL(url).openConnection()
            conn.setRequestMethod(method)
            conn.setConnectTimeout(15000)
            conn.setReadTimeout(15000)
            for k, v in headers.items():
                conn.setRequestProperty(k, v)
            if body is not None:
                conn.setDoOutput(True)
                out = conn.getOutputStream()
                out.write(_jarray(body, "b"))
                out.flush()
                out.close()
            try:
                stream = conn.getInputStream()
            except Exception:
                stream = conn.getErrorStream()
            if stream is None:
                return ""
            buf = ByteArrayOutputStream()
            tmp = _jarray(bytearray(8192), "b")
            n = stream.read(tmp)
            while n != -1:
                buf.write(tmp, 0, n)
                n = stream.read(tmp)
            stream.close()
            return buf.toString("UTF-8")
        except Exception:
            return None

    def _http(self, method, path, params=None, timeout=12):
        if not self._site_ok:
            _sf = getattr(self, "_site_fail", 0) + 1
            self._site_fail = _sf
            if _sf >= 2:
                self._site_fail = 0
                self._pick_site()
            else:
                self._site_ok = True

        url = self._site + path
        body = None
        if method == "GET":
            if params is not None:
                url += ("&" if "?" in url else "?") + "data=" + urllib.parse.quote(_em(params))
        else:
            body = json.dumps({"data": _em(params or {})}).encode("utf-8")
        if self._sess is not None:
            try:
                if method == "GET":
                    r = self._sess.get(url, headers=self._headers(), timeout=timeout)
                else:
                    r = self._sess.post(url, data=body, headers=self._headers(), timeout=timeout)
                self._site_fail = 0
                return r.text
            except Exception:
                pass
        req = urllib.request.Request(url, data=body, headers=self._headers(), method=method)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                self._site_fail = 0
                return resp.read().decode("utf-8", "ignore")
        except Exception:
            pass
        r = self._http_java(method, url, body, self._headers())
        if r is not None and r != "":
            self._site_fail = 0
            return r
        self._site_ok = False
        return ""

    def _api(self, method, path, params=None, _retry=True):
        txt = self._http(method, path, params)
        if not txt:
            return None
        try:
            j = json.loads(txt)
        except Exception:
            return None
        if not isinstance(j, dict):
            return None
        try:
            if isinstance(j.get("code"), str) and j.get("code").strip().isdigit():
                j["code"] = int(j.get("code").strip())
        except Exception:
            pass
        if str(j.get("code")) in ("5009", "401", "5005") and _retry and "/mine/login" not in path:
            _lk = getattr(self, "_lk", None)
            if _lk is None:
                _lk = threading.RLock()
                self._lk = _lk
            with _lk:
                if self._token and time.time() - self._token_at < 8:
                    return self._api(method, path, params, _retry=False)
                self._token = ""
                self._token_at = 0
                _ok = self._login()
            if _ok:
                return self._api(method, path, params, _retry=False)
            return j
        if j.get("hash") and isinstance(j.get("data"), str):
            try:
                return {"code": j.get("code"), "data": _dm(j["data"]), "msg": j.get("msg"), "tip": j.get("tip")}
            except Exception:
                return {"code": j.get("code"), "data": None, "msg": j.get("msg"), "tip": j.get("tip")}
        return j

    def _login(self):
        # ★必检③(方法级) devID 设备登录取 JWT，全程上锁单飞防互踢，1500s 内复用
        _lk = getattr(self, "_lk", None)
        if _lk is None:
            _lk = threading.RLock()
            self._lk = _lk
        with _lk:
            if self._token and time.time() - self._token_at < 1500:
                return True
            r = None
            for _st in ("h5", "android", "ios"):
                r = self._api("POST", "/api/app/mine/login", {"devID": self._devid, "sysType": _st, "cutInfos": ""})
                if r and str(r.get("code")) == "200" and isinstance(r.get("data"), dict):
                    tk = r["data"].get("token") or r["data"].get("webToken") or r["data"].get("accessToken")
                    if tk:
                        self._token = tk
                        self._token_at = time.time()
                        return True
            if r:
                self._last_err = "login:" + str(r.get("code"))
            else:
                self._last_err = "login:no-response"
            return False

    def _ensure_login(self):
        _lk = getattr(self, "_lk", None)
        if _lk is None:
            _lk = threading.RLock()
            self._lk = _lk
        with _lk:
            if self._token and time.time() - self._token_at < 1500:
                return True
            return self._login()

    def _load_cats(self):
        if self._cats and time.time() - self._cat_at < 3600:
            return self._cats
        if not self._cats:
            self._cats = [{"type_id": _mid, "type_name": _nm} for _nm, _mid in LABELS]
            self._cat_at = time.time()
            def _refresh(_self=self):
                try:
                    time.sleep(3.0)
                    _self._refresh_cats()
                except Exception:
                    pass
            try:
                threading.Thread(target=_refresh, daemon=True).start()
            except Exception:
                pass
            return self._cats
        r = self._api("GET", "/api/app/modules/list", {})
        if r and r.get("code") == 200 and isinstance(r.get("data"), list):
            cats, mods = self._build_cats(r["data"])
            if cats:
                self._cats = cats
                self._mods = mods
                self._cat_at = time.time()
                return cats
        cats = [{"type_id": _mid, "type_name": _nm} for _nm, _mid in LABELS]
        self._cats = cats
        self._cat_at = time.time()
        return cats

    def _build_cats(self, mods_raw):
        """整理 /api/app/modules/list：一级 tab 按 _CAT_TREE 排序，二级按 _SUBS 顺序，屏蔽词整条剔除。"""
        by_mid = {}
        for m in mods_raw or []:
            mid = m.get("moduleID")
            name = m.get("moduleName")
            if not mid or not name:
                continue
            name = str(name)
            if name == "热门推荐":
                name = "热门"
            if name == "COS酱" or _cat_blocked(name):
                continue
            by_mid[str(mid)] = (name, m.get("subModules") or [])
        cats, mods, names = [], {}, {}
        mids = list(by_mid.keys())   # 跟小程序一致：直接用接口返回顺序
        for mid in mids:
            name, subs = by_mid[mid]
            cats.append({"type_id": mid, "type_name": name})
            ids = []
            for s in subs:
                sid = s.get("id")
                snm = str(s.get("moduleName") or s.get("subModuleName") or "")
                if not sid or snm == "备用" or _cat_blocked(snm):
                    continue
                ids.append(str(sid))
                if snm:
                    names[str(sid)] = snm
                try:
                    _SUB_TOTAL[str(sid)] = int(s.get("totalCount") or 0)
                except Exception:
                    pass
            mods[mid] = ids
        self._sub_names = names
        if _SUB_AS_TAB:
            for mid in mids:
                for sid in mods.get(mid) or []:
                    cats.append({"type_id": "s:%s:%s" % (mid, sid),
                                 "type_name": names.get(sid) or sid})
        return cats, mods

    def _refresh_cats(self):
        r = self._api("GET", "/api/app/modules/list", {})
        if r and r.get("code") == 200 and isinstance(r.get("data"), list):
            cats, mods = self._build_cats(r["data"])
            if cats:
                if _TABS_FROM_API:
                    self._cats = cats
                self._mods = mods
                self._cat_at = time.time()

    def homeContent(self, filter):
        # ★必加②(方法级) filters：key=一级 tid，『全部』项 v=该 tid，子项 v=s:<mid>:<sid>
        cats = self._load_cats()
        if not cats:
            cats = [{"type_id": "0", "type_name": "最新"}]
        for _c in cats:
            _c["land"] = 1
            _c["ratio"] = 1.78
            _c["type_name"] = _c.get("type_name") or ""
        try:
            if not self._token:
                threading.Thread(target=self._ensure_login, daemon=True).start()
        except Exception:
            pass
        return {"class": cats, "filters": self._filters(cats)}

    def _filters(self, cats):
        out = {}
        mods = getattr(self, "_mods", None) or {}
        names = getattr(self, "_sub_names", None) or {}
        for _c in cats or []:
            tid = str(_c.get("type_id") or "")
            if not tid or tid == "0" or tid.startswith("s:"):
                continue
            if tid in _ALL_ONLY:
                out[tid] = [{"key": "filter", "name": "子分类", "value": [{"n": "全部", "v": tid}]}]
                continue
            api_subs = [str(x) for x in (mods.get(tid) or []) if x]
            curated = _SUBS.get(tid, [])
            if api_subs:
                # 先按内置顺序排，源站新增的子分类补在后面
                subs = [s for s in curated if s in api_subs]
                subs += [s for s in api_subs if s not in subs]
            else:
                subs = list(curated)
            if not subs:
                continue
            opts = [{"n": "全部", "v": tid}]
            for _s in subs[:40]:
                opts.append({"n": names.get(_s) or _SUB_NAME.get(_s) or _s, "v": "s:" + tid + ":" + _s})
            out[tid] = [{"key": "filter", "name": "子分类", "value": opts}]
        return out

    def homeVideoContent(self):
        for _k in list(self._list_cache.keys()):
            try:
                _v = self._list_cache[_k][1].get("list") or []
                if _v:
                    return {"list": _v[:30]}
            except Exception:
                pass
        return {"list": []}

    def _warm_pics(self, pics, n=12):
        _d = getattr(self, "_cat_pic", None)
        if _d is None:
            _d = {}
            self._cat_pic = _d
        _q = []
        for _u in pics or []:
            if len(_q) >= n:
                break
            if not _u or _d.get(_u):
                continue
            _d[_u] = 1
            _q.append(_u)
        if not _q:
            return
        def _bulk(_us, _self=self):
            _b = []
            for _u in _us:
                def _one(_uu=_u):
                    try:
                        _self.localProxy({"url": _uu})
                    except Exception:
                        pass
                _t = threading.Thread(target=_one, daemon=True)
                try:
                    _t.start()
                    _b.append(_t)
                except Exception:
                    pass
                if len(_b) >= 6:
                    for _x in _b:
                        try:
                            _x.join(timeout=10)
                        except Exception:
                            pass
                    _b = []
            for _x in _b:
                try:
                    _x.join(timeout=10)
                except Exception:
                    pass
        try:
            threading.Thread(target=_bulk, args=(_q,), daemon=True).start()
        except Exception:
            pass

    def _hot_fallback(self, pg):
        try:
            _hot = None
            for _c in (self._cats or []):
                if _c.get("type_name") in ("🔥推荐", "热门", "深网"):
                    _hot = _c.get("type_id")
                    break
            if not _hot and self._cats:
                _hot = self._cats[0].get("type_id")
            if not _hot:
                return []
            _acc = (getattr(self, "_top_acc", None) or {}).get(str(_hot)) or {}
            _it = _acc.get("items") or []
            if not _it:
                r = self._api("GET", "/api/app/vid/moduleSection", {"moduleID": str(_hot), "pageNumber": 1, "pageSize": 60, "pSize": 3})
                if r and r.get("code") == 200:
                    _it = self._extract_videos(r.get("data"))
            if not _it:
                return []
            _s = (int(pg) - 1) * 30
            return _it[_s:_s + 30]
        except Exception:
            return []

    def _proxy_pic(self, pic):
        if not pic or pic.startswith("http://127.0.0.1"):
            return pic
        for _o in _PIC_OLD_HOSTS:
            if _o in pic:
                pic = pic.replace(_o, _CDN.split("//")[1])
                break
        base = ""
        try:
            base = self.getProxyUrl() or ""
        except Exception:
            base = ""
        if not base:
            base = "http://127.0.0.1:9978/proxy?do=py"
        sep = "&" if "?" in base else "?"
        return "%s%surl=%s&v=7" % (base, sep, urllib.parse.quote(pic, safe=""))

    def localProxy(self, params):
        # ★必检⑤(方法级) 图片：XOR 首 100 字节本地解码，禁占位/裂图
        try:
            if isinstance(params, (list, tuple)) and params:
                params = params[0] if isinstance(params[0], dict) else {"url": str(params[0])}
            if not isinstance(params, dict):
                return [404, "text/plain", b"Not Found"]
            url = str(params.get("url") or params.get("pic") or "").strip()
            if "url=" in url:
                try:
                    _q0 = urllib.parse.parse_qs(urllib.parse.urlparse(url.replace("&amp;", "&")).query).get("url")
                    if _q0:
                        url = _q0[0].strip()
                except Exception:
                    pass
            if url and not url.startswith("http"):
                try:
                    _u0 = urllib.parse.unquote(url)
                    if _u0.startswith("http"):
                        url = _u0
                except Exception:
                    pass
            if url.endswith("&v=7"):
                url = url[:-4]
            if not url or url.startswith("http://127.0.0.1"):
                return [404, "text/plain", b"Not Found"]
            hit = _PIC_CACHE.get(url)
            if hit:
                return hit
            if not self._ensure_login():
                return [404, "text/plain", b"Not Found"]
            data = None
            urls = [url]
            try:
                import re as _re
                m = _re.match(r"^(https?://[^/]+)(/.*)$", url)
                if m:
                    for _h in ("https://awvegvoy.lwlbukres.top",):
                        if _h not in url:
                            urls.append(_h + m.group(2))
            except Exception:
                pass
            for u in urls:
                data = None
                try:
                    req = urllib.request.Request(u, headers=self._headers(), method="GET")
                    with urllib.request.urlopen(req, timeout=8) as resp:
                        data = resp.read()
                except Exception:
                    data = None
                if data is None and self._sess is not None:
                    try:
                        r = self._sess.get(u, headers=self._headers(), timeout=8)
                        if r.status_code == 200 and r.content:
                            data = r.content
                    except Exception:
                        data = None
                if data:
                    break
            if not data:
                return [404, "text/plain", b"Not Found"]
            img = None
            if len(data) > 16 and data[12:16] in (b"VP8 ", b"VP8L", b"VP8X"):
                img = b"RIFF" + (len(data) - 8).to_bytes(4, "little") + b"WEBP" + data[12:]
            else:
                key = b"2019ysapp7527"
                b = bytearray(data)
                n = 100 if len(b) > 100 else len(b)
                for i in range(n):
                    b[i] ^= key[i % len(key)]
                img = bytes(b)
            if len(img) > 300000:
                _done = False
                try:
                    import io as _io
                    from PIL import Image as _Image
                    _im = _Image.open(_io.BytesIO(img))
                    _im.load()
                    if _im.mode in ("RGBA", "LA", "P"):
                        _im = _im.convert("RGB")
                    _w, _h = _im.size
                    if _w > 480:
                        _im = _im.resize((480, int(_h * 480 / _w)), _Image.LANCZOS)
                    _buf = _io.BytesIO()
                    _im.save(_buf, "JPEG", quality=80)
                    img = _buf.getvalue()
                    _done = True
                except Exception:
                    pass
                if not _done:
                    try:
                        from android.graphics import BitmapFactory, Bitmap
                        from java.io import ByteArrayOutputStream
                        from jarray import array as _jarray
                        _jb = _jarray(bytearray(img), "b")
                        _opts = BitmapFactory.Options()
                        _opts.inJustDecodeBounds = True
                        BitmapFactory.decodeByteArray(_jb, 0, len(img), _opts)
                        _w = _opts.outWidth
                        _h = _opts.outHeight
                        _sample = 1
                        while (_w // _sample > 480 or _h // _sample > 480) and _sample < 16:
                            _sample *= 2
                        _opts.inJustDecodeBounds = False
                        _opts.inSampleSize = _sample
                        _bmp = BitmapFactory.decodeByteArray(_jb, 0, len(img), _opts)
                        if _bmp is not None:
                            _out = ByteArrayOutputStream()
                            _bmp.compress(Bitmap.CompressFormat.JPEG, 80, _out)
                            img = bytes(bytearray(_out.toByteArray()))
                            try:
                                _bmp.recycle()
                            except Exception:
                                pass
                    except Exception:
                        pass
            mime = "image/png"
            if img[:3] == b"\xff\xd8\xff":
                mime = "image/jpeg"
            elif img[:8] == b"\x89PNG\r\n\x1a\n":
                mime = "image/png"
            elif img[:4] == b"RIFF" and img[8:12] == b"WEBP":
                mime = "image/webp"
            res = [200, mime, img]
            if len(_PIC_CACHE) < 800:
                _PIC_CACHE[url] = res
            return res
        except Exception:
            return [404, "text/plain", b"Not Found"]

    def _norm_vod(self, v, lax=False):
        vt = v.get("videoType")
        pt0 = v.get("playTime") or v.get("duration") or 0
        if not lax:
            if vt == 1:
                return None
            try:
                if not int(pt0) and vt != 2:
                    return None
            except Exception:
                pass
        vid = v.get("vid") or v.get("videoID") or v.get("id")
        if vid is None:
            return None
        title = v.get("title") or v.get("name") or ""
        pic = v.get("coverThumb") or v.get("cover") or v.get("coverImg") or v.get("pic") or v.get("poster") or ""
        if pic and not pic.startswith("http"):
            if pic.startswith("/"):
                pic = _CDN + pic
            else:
                pic = _CDN + "/" + pic
        if pic:
            pic = self._proxy_pic(pic)
        dur = v.get("playTime") or v.get("duration") or 0
        try:
            dur = int(dur)
        except Exception:
            dur = 0
        remarks = ""
        if dur > 0:
            mm = dur // 60
            ss = dur % 60
            remarks = "%d:%02d" % (mm, ss)
        try:
            _pc = int(v.get("playCount") or v.get("fakePlayCount") or 0)
        except Exception:
            _pc = 0
        try:
            _cc = int(v.get("commentCount") or v.get("fakeCommentCount") or 0)
        except Exception:
            _cc = 0
        return {"vod_id": str(vid), "vod_name": str(title), "vod_pic": str(pic), "vod_remarks": remarks, "_pc": _pc, "_cc": _cc, "type_name": "暗网天堂", "land": 1, "ratio": 1.78, "style": dict(_CARD)}

    def _extract_videos(self, d):
        out = []
        self._collect_videos(d, out, False)
        if not out:
            self._collect_videos(d, out, True)
        return out

    def _collect_videos(self, d, out, lax):
        if isinstance(d, list):
            for v in d:
                if isinstance(v, dict):
                    if v.get("vid") is not None or v.get("videoID") is not None or v.get("id") is not None:
                        nv = self._norm_vod(v, lax)
                        if nv:
                            out.append(nv)
                    else:
                        for k in ("videos", "list", "rows", "items", "records", "subModules"):
                            sub = v.get(k)
                            if isinstance(sub, list):
                                for x in sub:
                                    if isinstance(x, dict):
                                        nv = self._norm_vod(x, lax)
                                        if nv:
                                            out.append(nv)
                                        else:
                                            self._collect_videos(x, out, lax)
        elif isinstance(d, dict):
            for k in ("list", "videos", "rows", "items", "records", "subModules"):
                sub = d.get(k)
                if isinstance(sub, list):
                    self._collect_videos(sub, out, lax)
            if not out:
                for v in d.values():
                    if isinstance(v, dict):
                        nv = self._norm_vod(v, lax)
                        if nv:
                            out.append(nv)

    def _parse_total(self, d):
        if isinstance(d, dict):
            for k in ("totalCount", "total", "count"):
                try:
                    return int(d.get(k) or 0)
                except Exception:
                    pass
        return 0

    def categoryContent(self, tid, pg, filter, extend):
        # ★必检④(方法级) 分类：一级 tid 与 s:<mid>:<sid> 子分类同入口，extend['filter'] 优先
        pg = int(pg) if str(pg).isdigit() else 1
        _tid = str(tid)
        try:
            if isinstance(extend, str):
                extend = json.loads(extend) if extend.strip() else {}
        except Exception:
            extend = {}
        try:
            _fx = extend.get("filter") if isinstance(extend, dict) else None
            if _fx and str(_fx) not in ("全部", _tid):
                _tid = str(_fx)
        except Exception:
            pass
        if _tid in _TID_ALIAS:
            _tid = _TID_ALIAS[_tid]
        key = (_tid, pg)
        tid = _tid
        if _tid.startswith("s:"):
            _parts = _tid.split(":")
            if len(_parts) == 3:
                _parent, _sub = _parts[1], _parts[2]
                _sname = _SUB_NAME.get(_sub) or ""
                now0 = time.time()
                ent0 = self._list_cache.get(key)
                if ent0 and now0 - ent0[0] < 300:
                    return ent0[1]
                if not self._ensure_login():
                    return {"list": [], "page": pg, "pagecount": 1, "limit": 20, "total": 0}
                if not hasattr(self, "_sub_acc"):
                    self._sub_acc = {}
                _acc = self._sub_acc.get(_sub)
                if not _acc or now0 - _acc.get("at", 0) > 1800:
                    _acc = {"items": [], "seen": set(), "at": now0}
                    self._sub_acc[_sub] = _acc
                _need = pg * 30
                _lock = threading.Lock()
                def _one_change(_self=self, _sub=_sub, _acc=_acc, _lock=_lock):
                    try:
                        r0 = _self._api("GET", "/api/app/vid/moduleSection/change", {"subModuleID": _sub, "pageSize": 20})
                        if r0 and r0.get("code") == 200 and isinstance(r0.get("data"), dict):
                            for _v in (r0["data"].get("videos") or []):
                                if isinstance(_v, dict):
                                    _vid0 = _v.get("id") or _v.get("vid") or _v.get("videoID")
                                    _nv = _self._norm_vod(_v)
                                    if _nv:
                                        with _lock:
                                            if _vid0 and str(_vid0) in _acc["seen"]:
                                                continue
                                            if _vid0:
                                                _acc["seen"].add(str(_vid0))
                                            _acc["items"].append(_nv)
                    except Exception:
                        pass
                _rounds = 0
                while len(_acc["items"]) < _need and _rounds < 4:
                    _rounds += 1
                    _before = len(_acc["items"])
                    _ths = []
                    for _i in range(1 if _rounds == 1 else 3):
                        _t = threading.Thread(target=_one_change, daemon=True)
                        try:
                            _t.start()
                            _ths.append(_t)
                        except Exception:
                            pass
                    for _t in _ths:
                        try:
                            _t.join(timeout=25)
                        except Exception:
                            pass
                    if len(_ths) == 0:
                        break
                    if len(_acc["items"]) == _before:
                        break
                    if len(_acc["items"]) >= _need:
                        break
                if not _acc["items"] and int(_SUB_TOTAL.get(_sub, 0) or 0) > 0:
                    r0 = self._api("GET", "/api/app/vid/moduleSection", {"moduleID": _parent, "pageNumber": 1, "pageSize": 20, "pSize": 3})
                    if r0 and r0.get("code") == 200 and isinstance(r0.get("data"), dict):
                        for _sm in (r0["data"].get("subModules") or []):
                            if _sname and _sm.get("moduleName") == _sname:
                                for _v in (_sm.get("videos") or []):
                                    if isinstance(_v, dict):
                                        _nv = self._norm_vod(_v)
                                        if _nv:
                                            _acc["items"].append(_nv)
                                break
                _total = _SUB_TOTAL.get(_sub, 0)
                _pc = max(1, (_total + 29) // 30) if _total else (len(_acc["items"]) // 30 + 1)
                _start = (pg - 1) * 30
                _page_items = _acc["items"][_start:_start + 30]
                if len(_acc["items"]) < _total:
                    _pc = max(1, (len(_acc["items"]) + 29) // 30)
                    _total = len(_acc["items"])
                if not _page_items:
                    _fb = self._hot_fallback(pg)
                    if _fb:
                        _page_items = _fb
                        _total = _total or len(_fb)
                        _pc = 1
                out0 = {"list": _page_items, "page": pg, "pagecount": _pc, "limit": 30, "total": _total or len(_acc["items"])}
                self._list_cache[key] = (now0, out0)
                try:
                    if pg == 1:
                        _pics0 = []
                        for _v in _page_items[:12]:
                            _p0 = _v.get("vod_pic") or ""
                            if _p0 and "url=" in _p0:
                                _pics0.append(urllib.parse.parse_qs(urllib.parse.urlparse(_p0).query).get("url", [""])[0])
                        if _pics0:
                            self._warm_pics(_pics0, 18)
                except Exception:
                    pass
                return out0
            return {"list": [], "page": pg, "pagecount": 1, "limit": 20, "total": 0}
        now = time.time()
        ent = self._list_cache.get(key)
        if ent and now - ent[0] < 300:
            return ent[1]
        if not self._ensure_login():
            return {"list": [], "page": pg, "pagecount": 1, "limit": 20, "total": 0}
        self._load_cats()
        items = []
        total = 0
        subs = []
        try:
            subs = (self._mods or {}).get(str(tid), []) or []
        except Exception:
            subs = []
        if not subs:
            subs = list(_SUBS.get(str(tid), []))
        if subs and not all(str(_s) in _SUB_TOTAL for _s in subs):
            try:
                _rr = self._api("GET", "/api/app/modules/list", {})
                if _rr and _rr.get("code") == 200 and isinstance(_rr.get("data"), list):
                    for _m in _rr["data"]:
                        for _s in (_m.get("subModules") or []):
                            _sid = _s.get("id")
                            if _sid:
                                try:
                                    _SUB_TOTAL[str(_sid)] = int(_s.get("totalCount") or 0)
                                except Exception:
                                    pass
            except Exception:
                pass
        tried = []
        tried.append(("moduleSection", {"moduleID": str(tid), "pageNumber": pg, "pageSize": 20, "pSize": 3}))
        if subs:
            tried.append(("moduleVideo", {"moduleID": str(tid), "subModuleID": subs[0], "pageNumber": pg, "pageSize": 20, "playTimeType": 0, "sortType": 0, "newsType": 0}))
        tried.append(("moduleVideo", {"moduleID": str(tid), "subModuleID": "", "pageNumber": pg, "pageSize": 20, "playTimeType": 0, "sortType": 0, "newsType": 0}))
        last_code = ""
        for path, params in tried:
            r = self._api("GET", "/api/app/vid/" + path, params)
            if r:
                last_code = str(r.get("code"))
                if r.get("code") == 200:
                    got = self._extract_videos(r.get("data"))
                    if got:
                        items = got
                        total = self._parse_total(r.get("data")) or len(got)
                        break
                    if path == "moduleSection":
                        _dd = r.get("data")
                        if isinstance(_dd, dict) and not (_dd.get("subModules") or []) and not _dd.get("total"):
                            break
                    if path == "moduleVideo" and subs and len(subs) > 1:
                        continue
            else:
                last_code = "no-response"
        if not items and subs:
            for sm in subs[:3]:
                r = self._api("GET", "/api/app/vid/moduleVideo", {"moduleID": str(tid), "subModuleID": sm, "pageNumber": pg, "pageSize": 20, "playTimeType": 0, "sortType": 0, "newsType": 0})
                if r:
                    last_code = str(r.get("code"))
                    if r.get("code") == 200:
                        got = self._extract_videos(r.get("data"))
                        if got:
                            items = got
                            total = self._parse_total(r.get("data")) or len(got)
                            break
                else:
                    last_code = "no-response"
        if not hasattr(self, "_top_acc"):
            self._top_acc = {}
        _tacc = self._top_acc.get(str(tid))
        if not _tacc or now - _tacc.get("at", 0) > 1800:
            _tacc = {"items": [], "seen": set(), "at": now, "subs": list(subs)}
            self._top_acc[str(tid)] = _tacc
            for _v in items:
                _vid = _v.get("vod_id") or _v.get("id")
                if _vid and str(_vid) not in _tacc["seen"]:
                    _tacc["seen"].add(str(_vid))
                    _tacc["items"].append(_v)
        _need = pg * 30
        if pg > 1 and _tacc["subs"] and len(_tacc["items"]) < _need:
            _lock2 = threading.Lock()
            def _one_top(_sid, _self=self, _acc=_tacc, _lock=_lock2):
                try:
                    r0 = _self._api("GET", "/api/app/vid/moduleSection/change", {"subModuleID": _sid, "pageSize": 20})
                    if r0 and r0.get("code") == 200 and isinstance(r0.get("data"), dict):
                        for _v in (r0["data"].get("videos") or []):
                            if isinstance(_v, dict):
                                _vid0 = _v.get("id") or _v.get("vid") or _v.get("videoID")
                                _nv = _self._norm_vod(_v)
                                if _nv:
                                    with _lock:
                                        if _vid0 and str(_vid0) in _acc["seen"]:
                                            continue
                                        if _vid0:
                                            _acc["seen"].add(str(_vid0))
                                        _acc["items"].append(_nv)
                except Exception:
                    pass
            _rounds = 0
            while len(_tacc["items"]) < _need and _rounds < 2:
                _rounds += 1
                _ths2 = []
                for _sid in _tacc["subs"][:8]:
                    _t = threading.Thread(target=_one_top, args=(_sid,), daemon=True)
                    try:
                        _t.start()
                        _ths2.append(_t)
                    except Exception:
                        pass
                for _t in _ths2:
                    try:
                        _t.join(timeout=25)
                    except Exception:
                        pass
        _total2 = 0
        try:
            for _sid in _tacc["subs"]:
                _total2 += int(_SUB_TOTAL.get(str(_sid), 0) or 0)
        except Exception:
            _total2 = 0
        if not _total2:
            try:
                _total2 = int(total)
            except Exception:
                _total2 = len(_tacc["items"])
        if str(tid) == "67d716798d6a5c89f96d008a":
            try:
                _tacc["items"].sort(key=lambda _x: _x.get("_cc", 0), reverse=True)
                _bad = None
                for _i, _v in enumerate(_tacc["items"]):
                    if str(_v.get("vod_id")) == "67cf7108101d7a7dc2b03319":
                        _bad = _tacc["items"].pop(_i)
                        break
                if _bad is not None:
                    _tacc["items"].append(_bad)
            except Exception:
                pass
        _pc2 = max(1, (_total2 + 29) // 30) if _total2 else (len(_tacc["items"]) // 30 + 1)
        _start2 = (pg - 1) * 30
        _page_items2 = _tacc["items"][_start2:_start2 + 30]
        if not _page_items2 and items:
            _page_items2 = items[:30]
            _pc2 = 1
        if not _page_items2:
            _fb2 = self._hot_fallback(pg)
            if _fb2:
                _page_items2 = _fb2
                _total2 = _total2 or len(_fb2)
                _pc2 = 1
        out = {"list": _page_items2, "page": pg, "pagecount": _pc2, "limit": 30, "total": _total2 or len(_tacc["items"])}
        self._list_cache[key] = (now, out)
        try:
            if pg == 1:
                _pics = []
                for _v in _page_items2[:12]:
                    _p = _v.get("vod_pic") or ""
                    if _p and "url=" in _p:
                        _pics.append(urllib.parse.parse_qs(urllib.parse.urlparse(_p).query).get("url", [""])[0])
                if _pics:
                    self._warm_pics(_pics, 18)
        except Exception:
            pass
        return out

    def detailContent(self, ids):
        # ★必检①(方法级) 选集：vod_play_url 用 $$$ 分线路、# 分集
        vid = str(ids[0]) if ids else ""
        now = time.time()
        ent = self._detail_cache.get(vid)
        if ent and now - ent[0] < 600:
            return ent[1]
        if not self._ensure_login():
            return {"list": []}
        r = self._api("GET", "/api/app/vid/info", {"videoID": vid})
        vod = {"vod_id": vid, "vod_name": "", "vod_pic": "", "vod_play_from": "$$$".join(_CDN_NAMES), "vod_play_url": ""}
        if r and r.get("code") == 200 and isinstance(r.get("data"), dict):
            d = r["data"]
            title = d.get("title") or d.get("name") or ""
            pic = d.get("cover") or d.get("coverImg") or d.get("pic") or ""
            if pic and not pic.startswith("http"):
                if pic.startswith("/"):
                    pic = _CDN + pic
                else:
                    pic = _CDN + "/" + pic
            if pic:
                pic = self._proxy_pic(pic)
            vod["vod_name"] = str(title)
            vod["vod_pic"] = str(pic)
            src = d.get("sourceURL") or d.get("sourceUrl") or d.get("playUrl") or ""
            if src:
                vod["vod_play_url"] = "$$$".join("正片$" + vid + "|" + str(src) + "|" + str(i) for i in range(len(_CDNS)))
            else:
                vod["vod_play_url"] = "$$$".join("正片$" + vid + "||" + str(i) for i in range(len(_CDNS)))
        else:
            vod["vod_play_url"] = "$$$".join("正片$" + vid + "||" + str(i) for i in range(len(_CDNS)))
        out = {"list": [vod]}
        self._detail_cache[vid] = (now, out)
        return out

    def searchContent(self, key, quick, pg):
        # ★必加③(方法级) 搜索：关键词进 keyWords 数组，另保留 GET 兜底
        pg = int(pg) if str(pg).isdigit() else 1
        if not self._ensure_login():
            return {"list": [], "page": pg, "pagecount": 0, "limit": 20, "total": 0}
        items = []
        _r0 = self._api("POST", "/api/app/search/list", {"keyWords": [key], "realm": "SP", "sortType": "0", "pageNumber": pg, "pageSize": 20})
        if _r0 and str(_r0.get("code")) == "200":
            _got0 = self._extract_videos(_r0.get("data"))
            if _got0:
                items = _got0
        _tries = [
            ("/api/app/vid/moduleVideo", {"moduleID": "", "subModuleID": "", "pageNumber": pg, "pageSize": 20, "playTimeType": 0, "sortType": 0, "newsType": 0, "keyword": key}),
            ("/api/app/vid/search", {"keyword": key, "pageNumber": pg, "pageSize": 20}),
            ("/api/app/vid/search", {"key": key, "page": pg, "pageSize": 20}),
        ]
        for _p, _pa in ([] if items else _tries):
            r = self._api("GET", _p, _pa)
            if r and str(r.get("code")) == "200":
                got = self._extract_videos(r.get("data"))
                if got:
                    items = got
                    break
        if not items and pg == 1:
            try:
                for _c in (self._cats or [])[:8]:
                    _mm = str(_c.get("type_id") or "")
                    if not _mm or _mm.startswith("s:"):
                        continue
                    _r = self._api("GET", "/api/app/vid/moduleSection", {"moduleID": _mm, "pageNumber": 1, "pageSize": 3, "pSize": 3})
                    if not (_r and str(_r.get("code")) == "200"):
                        continue
                    for _v in self._extract_videos(_r.get("data")):
                        if key and key in str(_v.get("vod_name") or ""):
                            items.append(_v)
                    if len(items) >= 20:
                        break
            except Exception:
                pass
        _st = self._parse_total(_r0.get("data")) if _r0 else 0
        _st = max(_st, len(items))
        _spc = max(1, (_st + 19) // 20) if items else 0
        return {"list": items, "page": pg, "pagecount": _spc, "limit": 20, "total": _st}

    def playerContent(self, flag, id, vipFlags):
        # ★必检③(方法级) 播放：只回 parse/url/header，三 CDN 线路逐线可选
        parts = str(id).split("|", 2)
        vid = parts[0]
        src = parts[1] if len(parts) > 1 else ""
        li = 0
        if len(parts) > 2 and str(parts[2]).isdigit():
            li = int(parts[2])
        cdn = _CDNS[li] if 0 <= li < len(_CDNS) else _CDN
        if not src:
            if not self._ensure_login():
                return {"parse": 1, "url": "", "header": {}}
            r = self._api("GET", "/api/app/vid/info", {"videoID": vid})
            if r and r.get("code") == 200 and isinstance(r.get("data"), dict):
                src = r["data"].get("sourceURL") or r["data"].get("sourceUrl") or ""
        if not src:
            return {"parse": 1, "url": "", "header": {}}
        if src.startswith("http"):
            base = src
        else:
            if not src.startswith("/api/app/vid/m3u8"):
                src = "/api/app/vid/m3u8" + (src if src.startswith("/") else "/" + src)
            base = self._site + src
        sep = "&" if "?" in base else "?"
        if not self._token:
            self._ensure_login()
        url = base + sep + "token=" + urllib.parse.quote(self._token or "") + "&cdn=" + urllib.parse.quote(cdn)
        hdr = {"User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 13_2_3 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/13.0.3 Mobile/15E148 Safari/604.1", "Referer": self._site + "/"}
        if self._token:
            hdr["Authorization"] = self._token
        return {"parse": 0, "url": url, "header": hdr}
