"""The ChatGPT / Codex plugin's tools, as listed in the privacy policy's table (privacy.html).

Keep this list in step with that table: same tools, same place rules. Names are given in
Simplified Chinese, English and Japanese; Traditional Chinese is converted from the Simplified.
"""

# place rule codes -> wording per language (from the privacy policy table)
PLACE = {
    "req": {"hans": "必填：出生地或事件地点，城市级", "en": "Required: birthplace or event place, city level",
            "ja": "必須：出生地または出来事の場所（都市単位）"},
    "req2": {"hans": "必填：两个人的出生地，城市级", "en": "Required: both birthplaces, city level",
             "ja": "必須：二人それぞれの出生地（都市単位）"},
    "ask": {"hans": "可选：提问地点；未给时用 ChatGPT 的粗略位置（如你共享）",
            "en": "Optional: place of the question; otherwise ChatGPT’s coarse location, if you share it",
            "ja": "任意：質問した場所。なければ ChatGPT の大まかな位置（共有している場合）"},
    "tst": {"hans": "可选：出生地，只影响真太阳时", "en": "Optional: birthplace, only for true solar time",
            "ja": "任意：出生地（真太陽時にのみ使用）"},
    "hint": {"hans": "不收地点；用 ChatGPT 的粗略位置（如你共享）",
             "en": "No place input; ChatGPT’s coarse location, if you share it",
             "ja": "場所の入力なし。ChatGPT の大まかな位置（共有している場合）"},
    "none": {"hans": "不用地点", "en": "No place", "ja": "場所を使わない"},
    "name": {"hans": "你给出的地名，在离线城市库里查", "en": "The place name you give, searched in an offline city library",
             "ja": "入力した地名をオフラインの都市データで検索"},
}

# (group key, [(tool id, {lang: name}, place code)])
GROUPS = [
    ("west", [
        ("horosa_astro_chart", {"hans": "西洋本命盘", "en": "Western natal chart", "ja": "西洋占星術の出生図"}, "req"),
        ("horosa_astro_relative", {"hans": "合盘", "en": "Relationship charts", "ja": "相性図（二人の図）"}, "req2"),
        ("horosa_astro_india_chart", {"hans": "印度占星", "en": "Indian astrology chart", "ja": "インド占星術"}, "req"),
        ("horosa_astro_guolao_chart", {"hans": "七政四余", "en": "Seven luminaries chart", "ja": "七政四余"}, "req"),
        ("horosa_chart_horary", {"hans": "卜卦占星", "en": "Horary chart", "ja": "ホラリー"}, "ask"),
        ("horosa_chart_election", {"hans": "择时单盘", "en": "Electional chart", "ja": "エレクション（択日）図"}, "req"),
        ("horosa_predict_solarreturn", {"hans": "太阳返照", "en": "Solar return", "ja": "ソーラーリターン"}, "req"),
        ("horosa_predict_lunarreturn", {"hans": "月亮返照", "en": "Lunar return", "ja": "ルナーリターン"}, "req"),
        ("horosa_predict_profection", {"hans": "小限推运", "en": "Annual profections", "ja": "年次プロフェクション"}, "req"),
        ("horosa_predict_firdaria", {"hans": "法达星限", "en": "Firdaria periods", "ja": "フィルダリア"}, "req"),
        ("horosa_predict_progressions", {"hans": "次限推运", "en": "Secondary progressions", "ja": "セカンダリー・プログレッション"}, "req"),
        ("horosa_predict_solararc", {"hans": "太阳弧", "en": "Solar arc directions", "ja": "ソーラーアーク"}, "req"),
        ("horosa_predict_ephemeris", {"hans": "星历", "en": "Planetary ephemeris", "ja": "天体暦"}, "req"),
    ]),
    ("cn", [
        ("horosa_cn_bazi_birth", {"hans": "八字", "en": "Bazi birth chart", "ja": "四柱推命（八字）"}, "tst"),
        ("horosa_cn_ziwei_birth", {"hans": "紫微斗数", "en": "Ziwei Doushu chart", "ja": "紫微斗数"}, "tst"),
        ("horosa_cn_qimen", {"hans": "奇门遁甲", "en": "Qimen Dunjia chart", "ja": "奇門遁甲"}, "hint"),
        ("horosa_cn_liureng_gods", {"hans": "大六壬", "en": "Da Liu Ren chart", "ja": "大六壬"}, "ask"),
        ("horosa_cn_sixyao", {"hans": "六爻", "en": "Six-line divination", "ja": "六爻"}, "hint"),
        ("horosa_cn_xiaoliuren", {"hans": "小六壬", "en": "Xiao Liu Ren", "ja": "小六壬"}, "hint"),
        ("horosa_cn_jinkou", {"hans": "金口诀", "en": "Jinkou Jue chart", "ja": "金口訣"}, "tst"),
        ("horosa_cn_taiyi", {"hans": "太乙神数", "en": "Taiyi Shenshu chart", "ja": "太乙神数"}, "tst"),
        ("horosa_cn_heluo", {"hans": "河洛理数", "en": "Heluo Lishu", "ja": "河洛理数"}, "tst"),
        ("horosa_cn_lingqi", {"hans": "灵棋经", "en": "Lingqi Jing oracle", "ja": "霊棋経"}, "none"),
        ("horosa_cn_tarot", {"hans": "塔罗", "en": "Tarot reading", "ja": "タロット"}, "none"),
        ("horosa_cn_nongli_time", {"hans": "农历换算", "en": "Chinese lunar calendar", "ja": "旧暦（農暦）換算"}, "hint"),
        ("horosa_cn_huangli", {"hans": "黄历", "en": "Chinese almanac", "ja": "暦注（黄暦）"}, "none"),
        ("horosa_cn_jieqi_year", {"hans": "二十四节气", "en": "Yearly solar terms", "ja": "二十四節気（年間）"}, "req"),
    ]),
    ("help", [
        ("horosa_place_search", {"hans": "地名查询", "en": "Place lookup", "ja": "地名検索"}, "name"),
        ("horosa_agent_guidance", {"hans": "参数确认", "en": "Confirm calculation settings", "ja": "計算設定の確認"}, "none"),
    ]),
]

COUNT = sum(len(t) for _, t in GROUPS)
assert COUNT == 29, COUNT
