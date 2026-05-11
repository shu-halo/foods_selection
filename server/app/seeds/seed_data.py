"""
药膳食养智能平台 — 初始化种子数据
包含：9种体质 + 症状 + 证型 + 规则 + 药材 + 食材 + 药膳 + 每日养生签 + 管理员
运行方式：await seed_database(db)
"""
import uuid
import json
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user import User
from app.models.health_profile import HealthProfile
from app.models.constitution import ConstitutionType, ConstitutionQuestion
from app.models.symptom import Symptom, SymptomQuestion
from app.models.syndrome import SyndromeType, SyndromeRule
from app.models.herb import Herb
from app.models.ingredient import Ingredient
from app.models.recipe import Recipe, RecipeIngredient, RecipeHerb
from app.models.daily_quote import DailyQuote
from app.core.security import hash_password


async def seed_database(db: AsyncSession):
    """幂等种子数据入口"""
    await seed_constitutions(db)
    await seed_symptoms_and_syndromes(db)
    await seed_herbs(db)
    await seed_ingredients(db)
    await seed_recipes(db)
    await seed_daily_quotes(db)
    await seed_admin_user(db)
    await db.commit()


# ========== 1. 九种体质 ==========

CONSTITUTION_DATA = [
    {"name": "平和质", "description": "阴阳气血调和，体态适中，面色润泽，精力充沛", "characteristics": "面色红润、精力充沛、睡眠良好、二便正常", "care_principles": "均衡饮食，顺应四时，适度运动"},
    {"name": "气虚质", "description": "元气不足，疲乏、气短、自汗等气虚表现", "characteristics": "语音低弱、气短懒言、容易疲乏、精神不振、易出汗", "care_principles": "补气健脾，宜食山药、莲子、大枣、黄芪等"},
    {"name": "阳虚质", "description": "阳气不足，以畏寒怕冷、手足不温等虚寒表现为主", "characteristics": "畏寒怕冷、手足不温、喜热饮食、精神不振", "care_principles": "温阳散寒，宜食羊肉、生姜、桂圆、核桃等温补之品"},
    {"name": "阴虚质", "description": "阴液亏少，以口燥咽干、手足心热等虚热表现为主", "characteristics": "手足心热、口燥咽干、鼻微干、喜冷饮、大便干燥", "care_principles": "滋阴润燥，宜食百合、银耳、枸杞、麦冬等"},
    {"name": "痰湿质", "description": "痰湿凝聚，以形体肥胖、腹部肥满、口黏苔腻等痰湿表现为主", "characteristics": "形体肥胖、腹部肥满、口黏苔腻、面部皮肤油脂较多", "care_principles": "化痰祛湿，宜食薏米、茯苓、陈皮、冬瓜等"},
    {"name": "湿热质", "description": "湿热内蕴，以面垢油光、口苦、苔黄腻等湿热表现为主", "characteristics": "面垢油光、口苦口干、身重困倦、大便黏滞不畅", "care_principles": "清热利湿，宜食绿豆、薏米、苦瓜、菊花等"},
    {"name": "血瘀质", "description": "血行不畅，以肤色晦暗、舌质紫暗等血瘀表现为主", "characteristics": "肤色晦暗、色素沉着、容易出现瘀斑、口唇暗淡", "care_principles": "活血化瘀，宜食山楂、丹参、当归、桃仁等"},
    {"name": "气郁质", "description": "气机郁滞，以神情抑郁、忧虑脆弱等气郁表现为主", "characteristics": "神情抑郁、情感脆弱、烦闷不乐、舌淡红苔薄白", "care_principles": "理气解郁，宜食陈皮、佛手、玫瑰花、柑橘等"},
    {"name": "特禀质", "description": "先天失常，以生理缺陷、过敏反应等为主要特征", "characteristics": "易过敏、对药物食物花粉敏感、常有先天性疾病", "care_principles": "益气固表，宜食黄芪、白术、防风等，避免过敏原"},
]

CONSTITUTION_QUESTIONS = [
    # 气虚质 - ~7 questions (simplified to core ones)
    {"idx": 1, "question": "您容易疲乏吗？", "score_type": "正向"},
    {"idx": 1, "question": "您容易气短（呼吸短促，接不上气）吗？", "score_type": "正向"},
    {"idx": 1, "question": "您容易心慌吗？", "score_type": "正向"},
    {"idx": 1, "question": "您容易头晕或站起时晕眩吗？", "score_type": "正向"},
    {"idx": 1, "question": "您比别人容易患感冒吗？", "score_type": "正向"},
    {"idx": 2, "question": "您手脚发凉吗？", "score_type": "正向"},
    {"idx": 2, "question": "您胃脘部、背部或腰膝部怕冷吗？", "score_type": "正向"},
    {"idx": 2, "question": "您比一般人耐受不了寒冷吗？", "score_type": "正向"},
    {"idx": 2, "question": "您比别人容易患感冒吗？", "score_type": "正向"},
    {"idx": 3, "question": "您感到手脚心发热吗？", "score_type": "正向"},
    {"idx": 3, "question": "您感觉身体、脸上发热吗？", "score_type": "正向"},
    {"idx": 3, "question": "您皮肤或口唇干吗？", "score_type": "正向"},
    {"idx": 3, "question": "您口唇的颜色比一般人红吗？", "score_type": "正向"},
    {"idx": 4, "question": "您感到胸闷或腹部胀满吗？", "score_type": "正向"},
    {"idx": 4, "question": "您感觉身体沉重不轻松或不爽快吗？", "score_type": "正向"},
    {"idx": 4, "question": "您腹部肥大吗？", "score_type": "正向"},
    {"idx": 4, "question": "您额头部位油脂分泌多吗？", "score_type": "正向"},
    {"idx": 5, "question": "您面部或鼻部有油腻感或者油亮发光吗？", "score_type": "正向"},
    {"idx": 5, "question": "您容易生痤疮或疮疖吗？", "score_type": "正向"},
    {"idx": 5, "question": "您感到口苦或嘴里有异味吗？", "score_type": "正向"},
    {"idx": 5, "question": "您大便黏滞不爽、有解不尽的感觉吗？", "score_type": "正向"},
    {"idx": 6, "question": "您的皮肤在不知不觉中会出现青紫瘀斑吗？", "score_type": "正向"},
    {"idx": 6, "question": "您两颧部有细微红丝吗？", "score_type": "正向"},
    {"idx": 6, "question": "您身体上有哪里疼痛吗？", "score_type": "正向"},
    {"idx": 6, "question": "您面色晦暗、或容易出现褐斑吗？", "score_type": "正向"},
    {"idx": 7, "question": "您感到闷闷不乐、情绪低沉吗？", "score_type": "正向"},
    {"idx": 7, "question": "您容易精神紧张、焦虑不安吗？", "score_type": "正向"},
    {"idx": 7, "question": "您多愁善感、感情脆弱吗？", "score_type": "正向"},
    {"idx": 7, "question": "您容易感到害怕或受到惊吓吗？", "score_type": "正向"},
    {"idx": 8, "question": "您没有感冒时也会打喷嚏吗？", "score_type": "正向"},
    {"idx": 8, "question": "您没有感冒时也会鼻塞、流鼻涕吗？", "score_type": "正向"},
    {"idx": 8, "question": "您有因季节、温度变化或异味等原因而咳喘的现象吗？", "score_type": "正向"},
    {"idx": 8, "question": "您的皮肤容易起荨麻疹吗？", "score_type": "正向"},
]

OPTIONS = [
    {"text": "没有", "value": "never", "score": 1},
    {"text": "很少", "value": "rarely", "score": 2},
    {"text": "有时", "value": "sometimes", "score": 3},
    {"text": "经常", "value": "often", "score": 4},
    {"text": "总是", "value": "always", "score": 5},
]


async def seed_constitutions(db: AsyncSession):
    existing = await db.execute(select(ConstitutionType).limit(1))
    if existing.scalar_one_or_none():
        return

    type_ids = {}
    for i, data in enumerate(CONSTITUTION_DATA):
        ct = ConstitutionType(id=f"ct-{i+1:02d}", **data)
        db.add(ct)
        type_ids[i + 1] = ct.id

    await db.flush()

    for q_data in CONSTITUTION_QUESTIONS:
        ct_id = type_ids[q_data["idx"]]
        q = ConstitutionQuestion(
            type_id=ct_id,
            question_text=q_data["question"],
            options=OPTIONS,
            sort_order=q_data["idx"],
        )
        db.add(q)


# ========== 2. 症状与证型规则 ==========

async def seed_symptoms_and_syndromes(db: AsyncSession):
    existing = await db.execute(select(Symptom).limit(1))
    if existing.scalar_one_or_none():
        return

    # 症状
    symptoms_data = [
        {"id": "sym-01", "name": "失眠", "category": "睡眠", "description": "入睡困难、睡后易醒、多梦、早醒等睡眠障碍", "icon": "😴"},
        {"id": "sym-02", "name": "食欲不振", "category": "脾胃", "description": "食欲减退、胃胀、消化不良", "icon": "🍽️"},
        {"id": "sym-03", "name": "神疲乏力", "category": "气血", "description": "精神疲惫、气短乏力、容易劳累", "icon": "😰"},
    ]
    for s in symptoms_data:
        db.add(Symptom(**s))

    # 失眠辨证问题链
    insomnia_questions = [
        {"id": "sq-01", "symptom_id": "sym-01", "question_text": "您入睡困难吗？（躺下后超过30分钟才能入睡）", "question_type": "single", "options": [
            {"text": "从不或很少", "value": "never", "score": 0},
            {"text": "有时（每周1-2次）", "value": "sometimes", "score": 2},
            {"text": "经常（每周3-5次）", "value": "often", "score": 4},
            {"text": "总是（几乎每天）", "value": "always", "score": 6},
        ], "sort_order": 1},
        {"id": "sq-02", "symptom_id": "sym-01", "question_text": "您睡后是否容易醒来（易醒）？", "question_type": "single", "options": [
            {"text": "从不", "value": "never", "score": 0},
            {"text": "偶尔醒来但很快入睡", "value": "sometimes", "score": 2},
            {"text": "醒来1-2次难以再睡", "value": "often", "score": 4},
            {"text": "频繁醒来难以再睡", "value": "always", "score": 6},
        ], "sort_order": 2},
        {"id": "sq-03", "symptom_id": "sym-01", "question_text": "您是否多梦甚至噩梦纷纭？", "question_type": "single", "options": [
            {"text": "几乎没有", "value": "never", "score": 0},
            {"text": "偶尔多梦", "value": "sometimes", "score": 1},
            {"text": "经常多梦", "value": "often", "score": 3},
            {"text": "噩梦频繁", "value": "always", "score": 5},
        ], "sort_order": 3},
        {"id": "sq-04", "symptom_id": "sym-01", "question_text": "您是否伴有心悸、健忘？", "question_type": "single", "options": [
            {"text": "无", "value": "no", "score": 0},
            {"text": "偶尔心悸/健忘", "value": "sometimes", "score": 2},
            {"text": "经常心悸健忘", "value": "often", "score": 4},
        ], "sort_order": 4},
        {"id": "sq-05", "symptom_id": "sym-01", "question_text": "您是否口苦、口干、便秘？", "question_type": "single", "options": [
            {"text": "无", "value": "no", "score": 0},
            {"text": "偶尔", "value": "sometimes", "score": 1},
            {"text": "经常", "value": "often", "score": 3},
        ], "sort_order": 5},
        {"id": "sq-06", "symptom_id": "sym-01", "question_text": "您是否烦躁易怒、头晕头胀？", "question_type": "single", "options": [
            {"text": "无", "value": "no", "score": 0},
            {"text": "偶尔", "value": "sometimes", "score": 1},
            {"text": "经常", "value": "often", "score": 3},
        ], "sort_order": 6},
        {"id": "sq-07", "symptom_id": "sym-01", "question_text": "您是否食欲不振、大便稀溏？", "question_type": "single", "options": [
            {"text": "无", "value": "no", "score": 0},
            {"text": "偶尔", "value": "sometimes", "score": 2},
            {"text": "经常", "value": "often", "score": 4},
        ], "sort_order": 7},
    ]
    for q in insomnia_questions:
        db.add(SymptomQuestion(**q))

    # 证型
    syndromes_data = [
        {"id": "st-01", "name": "心脾两虚证", "category": "失眠", "description": "失眠伴心悸健忘、食欲不振、神疲乏力，舌淡苔薄，脉细弱。病位在心脾，病性属虚。", "care_recommendations": "补益心脾，养心安神。宜食酸枣仁、莲子、桂圆、山药。"},
        {"id": "st-02", "name": "阴虚火旺证", "category": "失眠", "description": "失眠伴心烦热、口干咽燥、盗汗，舌红少苔，脉细数。病位在心肾，病性属虚热。", "care_recommendations": "滋阴降火，清心安神。宜食百合、麦冬、生地黄、枸杞子。"},
        {"id": "st-03", "name": "肝火扰心证", "category": "失眠", "description": "失眠伴烦躁易怒、头晕头胀、口苦，舌红苔黄，脉弦数。病位在肝心，病性属实热。", "care_recommendations": "清肝泻火，安神定志。宜食菊花、决明子、夏枯草、芹菜。"},
        {"id": "st-04", "name": "脾胃气虚证", "category": "脾胃", "description": "食欲不振、食后腹胀、大便稀溏、神疲乏力，舌淡苔白，脉缓弱。", "care_recommendations": "健脾益气，和胃消食。宜食山药、茯苓、薏米、陈皮。"},
        {"id": "st-05", "name": "气血两虚证", "category": "气血", "description": "面色萎黄、神疲乏力、心悸气短、头晕目眩，舌淡苔薄白，脉细弱。", "care_recommendations": "益气养血。宜食黄芪、当归、红枣、桂圆、枸杞。"},
    ]
    for s in syndromes_data:
        db.add(SyndromeType(**s))

    await db.flush()

    # 证型规则
    rules_data = [
        # 心脾两虚 rules
        {"syndrome_type_id": "st-01", "symptom_id": "sym-01", "question_id": "sq-02", "rule_type": "necessary", "weight": 1.2, "condition_group": 0},
        {"syndrome_type_id": "st-01", "symptom_id": "sym-01", "question_id": "sq-04", "rule_type": "necessary", "weight": 1.0, "condition_group": 1},
        {"syndrome_type_id": "st-01", "symptom_id": "sym-01", "question_id": "sq-07", "rule_type": "sufficient", "weight": 0.8, "condition_group": 0},
        {"syndrome_type_id": "st-01", "symptom_id": "sym-01", "question_id": "sq-03", "rule_type": "sufficient", "weight": 0.6, "condition_group": 0},
        {"syndrome_type_id": "st-01", "symptom_id": "sym-01", "question_id": "sq-05", "rule_type": "exclusion", "weight": 0.5, "condition_group": 0},

        # 阴虚火旺 rules
        {"syndrome_type_id": "st-02", "symptom_id": "sym-01", "question_id": "sq-01", "rule_type": "sufficient", "weight": 0.9, "condition_group": 0},
        {"syndrome_type_id": "st-02", "symptom_id": "sym-01", "question_id": "sq-03", "rule_type": "necessary", "weight": 1.0, "condition_group": 0},
        {"syndrome_type_id": "st-02", "symptom_id": "sym-01", "question_id": "sq-05", "rule_type": "sufficient", "weight": 0.7, "condition_group": 1},
        {"syndrome_type_id": "st-02", "symptom_id": "sym-01", "question_id": "sq-07", "rule_type": "exclusion", "weight": 0.5, "condition_group": 0},

        # 肝火扰心 rules
        {"syndrome_type_id": "st-03", "symptom_id": "sym-01", "question_id": "sq-06", "rule_type": "necessary", "weight": 1.2, "condition_group": 0},
        {"syndrome_type_id": "st-03", "symptom_id": "sym-01", "question_id": "sq-05", "rule_type": "necessary", "weight": 0.8, "condition_group": 1},
        {"syndrome_type_id": "st-03", "symptom_id": "sym-01", "question_id": "sq-01", "rule_type": "sufficient", "weight": 0.7, "condition_group": 0},
        {"syndrome_type_id": "st-03", "symptom_id": "sym-01", "question_id": "sq-04", "rule_type": "exclusion", "weight": 0.5, "condition_group": 0},
    ]
    for r in rules_data:
        db.add(SyndromeRule(id=f"rule-{uuid.uuid4().hex[:8]}", **r))


# ========== 3. 药材 ==========

async def seed_herbs(db: AsyncSession):
    existing = await db.execute(select(Herb).limit(1))
    if existing.scalar_one_or_none():
        return

    herbs_data = [
        {"id": "hb-01", "name": "酸枣仁", "nature": "平", "flavor": "甘", "meridian": "心、肝", "efficacy": "养心安神，敛汗，生津", "max_daily_g": 30, "contraindications": ["大便滑泻者慎用"]},
        {"id": "hb-02", "name": "莲子", "nature": "平", "flavor": "甘", "meridian": "脾、肾、心", "efficacy": "补脾止泻，益肾固精，养心安神", "max_daily_g": 50, "contraindications": ["大便燥结者不宜"]},
        {"id": "hb-03", "name": "百合", "nature": "微寒", "flavor": "甘", "meridian": "心、肺", "efficacy": "养阴润肺，清心安神", "max_daily_g": 30, "contraindications": ["风寒咳嗽不宜"]},
        {"id": "hb-04", "name": "桂圆", "nature": "温", "flavor": "甘", "meridian": "心、脾", "efficacy": "补益心脾，养血安神", "max_daily_g": 30, "contraindications": ["内有郁火慎用", "糖尿病慎用"]},
        {"id": "hb-05", "name": "枸杞子", "nature": "平", "flavor": "甘", "meridian": "肝、肾", "efficacy": "滋补肝肾，益精明目", "max_daily_g": 30, "contraindications": []},
        {"id": "hb-06", "name": "茯苓", "nature": "平", "flavor": "甘", "meridian": "心、脾、肾", "efficacy": "利水渗湿，健脾宁心", "max_daily_g": 15, "contraindications": []},
        {"id": "hb-07", "name": "黄芪", "nature": "温", "flavor": "甘", "meridian": "脾、肺", "efficacy": "补气升阳，固表止汗，利水消肿", "max_daily_g": 30, "contraindications": ["感冒发热期间不宜"]},
        {"id": "hb-08", "name": "当归", "nature": "温", "flavor": "甘", "meridian": "肝、心、脾", "efficacy": "补血活血，调经止痛，润肠通便", "max_daily_g": 15, "contraindications": ["孕妇慎用", "湿盛中满者不宜"]},
        {"id": "hb-09", "name": "山药", "nature": "平", "flavor": "甘", "meridian": "脾、肺、肾", "efficacy": "补脾养胃，生津益肺，补肾涩精", "max_daily_g": 60, "contraindications": []},
        {"id": "hb-10", "name": "陈皮", "nature": "温", "flavor": "辛", "meridian": "脾、肺", "efficacy": "理气健脾，燥湿化痰", "max_daily_g": 10, "contraindications": []},
        {"id": "hb-11", "name": "红枣", "nature": "温", "flavor": "甘", "meridian": "脾、胃", "efficacy": "补中益气，养血安神", "max_daily_g": 30, "contraindications": ["腹胀者不宜多食"]},
        {"id": "hb-12", "name": "菊花", "nature": "微寒", "flavor": "甘", "meridian": "肺、肝", "efficacy": "疏散风热，平肝明目，清热解毒", "max_daily_g": 15, "contraindications": []},
        {"id": "hb-13", "name": "麦冬", "nature": "微寒", "flavor": "甘", "meridian": "心、肺、胃", "efficacy": "养阴生津，润肺清心", "max_daily_g": 15, "contraindications": ["脾胃虚寒泄泻者不宜"]},
        {"id": "hb-14", "name": "薏米", "nature": "微寒", "flavor": "甘", "meridian": "脾、胃、肺", "efficacy": "利水渗湿，健脾止泻，除痹", "max_daily_g": 60, "contraindications": ["孕妇慎用"]},
        {"id": "hb-15", "name": "山楂", "nature": "微温", "flavor": "酸", "meridian": "脾、胃、肝", "efficacy": "消食健胃，行气散瘀，化浊降脂", "max_daily_g": 15, "contraindications": ["胃酸过多者慎用", "孕妇慎用"]},
        {"id": "hb-16", "name": "生姜", "nature": "微温", "flavor": "辛", "meridian": "肺、脾、胃", "efficacy": "解表散寒，温中止呕，化痰止咳", "max_daily_g": 30, "contraindications": []},
        {"id": "hb-17", "name": "白芍", "nature": "微寒", "flavor": "苦", "meridian": "肝、脾", "efficacy": "养血调经，敛阴止汗，柔肝止痛", "max_daily_g": 15, "contraindications": []},
        {"id": "hb-18", "name": "川芎", "nature": "温", "flavor": "辛", "meridian": "肝、胆、心包", "efficacy": "活血行气，祛风止痛", "max_daily_g": 10, "contraindications": ["孕妇禁用", "月经过多者慎用"]},
        {"id": "hb-19", "name": "蒲公英", "nature": "寒", "flavor": "苦", "meridian": "肝、胃", "efficacy": "清热解毒，消肿散结，利尿通淋", "max_daily_g": 30, "contraindications": ["脾胃虚寒者不宜"]},
        {"id": "hb-20", "name": "蜂蜜", "nature": "平", "flavor": "甘", "meridian": "肺、脾、大肠", "efficacy": "补中润燥，止痛解毒", "max_daily_g": 30, "contraindications": ["糖尿病患者慎用"]},
        {"id": "hb-21", "name": "黑芝麻", "nature": "平", "flavor": "甘", "meridian": "肝、肾、大肠", "efficacy": "补肝肾，益精血，润肠燥", "max_daily_g": 30, "contraindications": []},
        {"id": "hb-22", "name": "葛根", "nature": "凉", "flavor": "甘", "meridian": "脾、胃、肺", "efficacy": "解肌退热，生津止渴，升阳止泻", "max_daily_g": 30, "contraindications": []},
        {"id": "hb-23", "name": "银耳", "nature": "平", "flavor": "甘", "meridian": "肺、胃、肾", "efficacy": "滋阴润肺，养胃生津", "max_daily_g": 30, "contraindications": []},
        {"id": "hb-24", "name": "冰糖", "nature": "平", "flavor": "甘", "meridian": "脾、肺", "efficacy": "补中益气，和胃润肺", "max_daily_g": 30, "contraindications": ["糖尿病患者慎用", "肥胖者不宜多食"]},
        {"id": "hb-25", "name": "乌梅", "nature": "平", "flavor": "酸", "meridian": "肝、脾、肺、大肠", "efficacy": "敛肺涩肠，生津安蛔", "max_daily_g": 15, "contraindications": ["表邪未解者不宜"]},
    ]
    for h in herbs_data:
        db.add(Herb(**h))


# ========== 4. 食材 ==========

async def seed_ingredients(db: AsyncSession):
    existing = await db.execute(select(Ingredient).limit(1))
    if existing.scalar_one_or_none():
        return

    ingredients_data = [
        # 谷物
        {"id": "ig-01", "name": "大米", "category": "谷物", "calories_per_100g": 116, "protein": 2.6, "fat": 0.3, "carbs": 26.0},
        {"id": "ig-02", "name": "小米", "category": "谷物", "calories_per_100g": 361, "protein": 9.0, "fat": 3.1, "carbs": 75.0},
        {"id": "ig-03", "name": "糯米", "category": "谷物", "calories_per_100g": 350, "protein": 7.0, "fat": 1.0, "carbs": 78.0},
        {"id": "ig-04", "name": "黑米", "category": "谷物", "calories_per_100g": 341, "protein": 9.4, "fat": 2.5, "carbs": 72.0},
        {"id": "ig-05", "name": "薏仁", "category": "谷物", "calories_per_100g": 357, "protein": 12.8, "fat": 3.3, "carbs": 69.0},
        # 豆类
        {"id": "ig-06", "name": "红豆", "category": "豆类", "calories_per_100g": 324, "protein": 20.2, "fat": 0.6, "carbs": 63.0},
        {"id": "ig-07", "name": "绿豆", "category": "豆类", "calories_per_100g": 329, "protein": 21.6, "fat": 0.8, "carbs": 62.0},
        {"id": "ig-08", "name": "黑豆", "category": "豆类", "calories_per_100g": 401, "protein": 36.0, "fat": 16.0, "carbs": 33.0},
        # 蔬菜
        {"id": "ig-09", "name": "山药", "category": "蔬菜", "calories_per_100g": 57, "protein": 1.9, "fat": 0.2, "carbs": 12.4},
        {"id": "ig-10", "name": "百合", "category": "蔬菜", "calories_per_100g": 166, "protein": 3.2, "fat": 0.1, "carbs": 38.8},
        {"id": "ig-11", "name": "莲子", "category": "蔬菜", "calories_per_100g": 344, "protein": 17.2, "fat": 2.0, "carbs": 67.2},
        {"id": "ig-12", "name": "冬瓜", "category": "蔬菜", "calories_per_100g": 12, "protein": 0.4, "fat": 0.2, "carbs": 2.6},
        {"id": "ig-13", "name": "白萝卜", "category": "蔬菜", "calories_per_100g": 16, "protein": 0.7, "fat": 0.1, "carbs": 3.0},
        {"id": "ig-14", "name": "胡萝卜", "category": "蔬菜", "calories_per_100g": 37, "protein": 1.0, "fat": 0.2, "carbs": 8.8},
        {"id": "ig-15", "name": "芹菜", "category": "蔬菜", "calories_per_100g": 14, "protein": 0.8, "fat": 0.1, "carbs": 2.5},
        {"id": "ig-16", "name": "菠菜", "category": "蔬菜", "calories_per_100g": 28, "protein": 2.6, "fat": 0.3, "carbs": 4.4},
        # 水果
        {"id": "ig-17", "name": "红枣", "category": "水果", "calories_per_100g": 264, "protein": 3.2, "fat": 0.5, "carbs": 67.8},
        {"id": "ig-18", "name": "枸杞", "category": "水果", "calories_per_100g": 349, "protein": 13.9, "fat": 1.5, "carbs": 77.0},
        {"id": "ig-19", "name": "桂圆", "category": "水果", "calories_per_100g": 282, "protein": 5.0, "fat": 0.2, "carbs": 73.0},
        {"id": "ig-20", "name": "山楂", "category": "水果", "calories_per_100g": 102, "protein": 0.5, "fat": 0.6, "carbs": 25.0},
        {"id": "ig-21", "name": "梨", "category": "水果", "calories_per_100g": 51, "protein": 0.4, "fat": 0.2, "carbs": 13.0},
        # 肉类
        {"id": "ig-22", "name": "鸡肉", "category": "肉类", "calories_per_100g": 167, "protein": 19.3, "fat": 9.4, "carbs": 1.3},
        {"id": "ig-23", "name": "猪肉", "category": "肉类", "calories_per_100g": 395, "protein": 13.2, "fat": 37.0, "carbs": 2.4},
        {"id": "ig-24", "name": "排骨", "category": "肉类", "calories_per_100g": 264, "protein": 18.3, "fat": 20.4, "carbs": 0.7},
        {"id": "ig-25", "name": "鲫鱼", "category": "肉类", "calories_per_100g": 108, "protein": 17.1, "fat": 4.5, "carbs": 0.0},
        {"id": "ig-26", "name": "羊肉", "category": "肉类", "calories_per_100g": 203, "protein": 19.0, "fat": 14.1, "carbs": 0.0},
        {"id": "ig-27", "name": "鸡蛋", "category": "蛋类", "calories_per_100g": 144, "protein": 13.3, "fat": 8.8, "carbs": 2.8},
        # 调料
        {"id": "ig-28", "name": "生姜", "category": "调料", "calories_per_100g": 80, "protein": 1.8, "fat": 0.8, "carbs": 17.8},
        {"id": "ig-29", "name": "红糖", "category": "调料", "calories_per_100g": 389, "protein": 0.7, "fat": 0.0, "carbs": 96.6},
        {"id": "ig-30", "name": "冰糖", "category": "调料", "calories_per_100g": 397, "protein": 0.0, "fat": 0.0, "carbs": 99.0},
        {"id": "ig-31", "name": "蜂蜜", "category": "调料", "calories_per_100g": 321, "protein": 0.4, "fat": 0.0, "carbs": 80.0},
        {"id": "ig-32", "name": "芝麻油", "category": "调料", "calories_per_100g": 898, "protein": 0.0, "fat": 100.0, "carbs": 0.0},
        {"id": "ig-33", "name": "食用盐", "category": "调料", "calories_per_100g": 0, "protein": 0, "fat": 0, "carbs": 0},
        {"id": "ig-34", "name": "核桃", "category": "坚果", "calories_per_100g": 654, "protein": 15.2, "fat": 65.2, "carbs": 13.7},
        {"id": "ig-35", "name": "银耳", "category": "菌类", "calories_per_100g": 261, "protein": 10.0, "fat": 1.4, "carbs": 67.3},
        {"id": "ig-36", "name": "豆腐", "category": "豆制品", "calories_per_100g": 76, "protein": 8.1, "fat": 3.7, "carbs": 4.2},
    ]
    for i in ingredients_data:
        db.add(Ingredient(**i))


# ========== 5. 药膳 ==========

async def seed_recipes(db: AsyncSession):
    existing = await db.execute(select(Recipe).limit(1))
    if existing.scalar_one_or_none():
        return

    recipes_data = [
        {
            "id": "rc-01", "name": "酸枣仁莲子汤", "description": "养心安神，清热除烦，适用于心脾两虚型失眠。汤汁清澈，口感甘甜。",
            "calories": 180, "cooking_time": 45, "difficulty": "简单", "season": "通用", "meal_type": "晚餐",
            "efficacy": ["养心安神", "清热除烦", "补脾止泻"],
            "suitable_syndromes": ["心脾两虚证", "阴虚火旺证"],
            "contraindications": ["大便滑泻者减量食用", "孕妇慎用"],
            "steps": [
                {"step": 1, "description": "酸枣仁15g捣碎，莲子30g去芯，百合20g洗净，桂圆肉10g备用", "duration": 5},
                {"step": 2, "description": "酸枣仁加水500ml，大火煮沸后转小火煎20分钟，滤取药汁", "duration": 20},
                {"step": 3, "description": "将莲子、百合、桂圆肉加入药汁中，再加适量水，小火炖30分钟", "duration": 30},
                {"step": 4, "description": "加入冰糖适量调味，待冰糖融化即可食用", "duration": 3},
            ],
            "ingredients": [{"id": "ig-10", "amount": 20}, {"id": "ig-11", "amount": 30}, {"id": "ig-19", "amount": 10}, {"id": "ig-30", "amount": 15}],
            "herbs": [{"id": "hb-01", "amount": 15}, {"id": "hb-02", "amount": 30}],
        },
        {
            "id": "rc-02", "name": "百合麦冬粥", "description": "滋阴润肺，清心安神。适用于阴虚火旺型失眠，口感绵密清香。",
            "calories": 220, "cooking_time": 30, "difficulty": "简单", "season": "秋", "meal_type": "早餐",
            "efficacy": ["滋阴润肺", "清心安神", "养胃生津"],
            "suitable_syndromes": ["阴虚火旺证"],
            "contraindications": ["风寒咳嗽者不宜", "脾胃虚寒泄泻者慎用"],
            "steps": [
                {"step": 1, "description": "百合20g洗净泡发，麦冬10g洗净，大米50g淘洗", "duration": 5},
                {"step": 2, "description": "将所有材料放入锅中，加适量水，大火煮沸", "duration": 5},
                {"step": 3, "description": "转小火慢熬30分钟至粥稠，加入冰糖调味", "duration": 30},
            ],
            "ingredients": [{"id": "ig-01", "amount": 50}, {"id": "ig-10", "amount": 20}, {"id": "ig-30", "amount": 10}],
            "herbs": [{"id": "hb-13", "amount": 10}],
        },
        {
            "id": "rc-03", "name": "桂圆红枣茶", "description": "补益心脾，养血安神。适用于气血不足型失眠及体质虚弱者。",
            "calories": 90, "cooking_time": 15, "difficulty": "简单", "season": "冬", "meal_type": "饮品",
            "efficacy": ["补血安神", "健脾益气", "养心"],
            "suitable_syndromes": ["心脾两虚证", "气血两虚证"],
            "contraindications": ["糖尿病慎用", "内有郁火者慎用"],
            "steps": [
                {"step": 1, "description": "桂圆肉15g、红枣10枚（去核）洗净", "duration": 3},
                {"step": 2, "description": "加沸水500ml冲泡，加盖闷15分钟", "duration": 15},
                {"step": 3, "description": "可加入红糖或蜂蜜调味饮用", "duration": 1},
            ],
            "ingredients": [{"id": "ig-17", "amount": 30}, {"id": "ig-19", "amount": 15}, {"id": "ig-29", "amount": 10}],
            "herbs": [{"id": "hb-04", "amount": 15}, {"id": "hb-11", "amount": 30}],
        },
        {
            "id": "rc-04", "name": "菊花枸杞茶", "description": "清肝明目，平肝安神。适用于肝火扰心型失眠，伴有目赤头晕者。",
            "calories": 30, "cooking_time": 10, "difficulty": "简单", "season": "春", "meal_type": "饮品",
            "efficacy": ["清肝泻火", "明目安神", "疏散风热"],
            "suitable_syndromes": ["肝火扰心证"],
            "contraindications": ["脾胃虚寒者不宜"],
            "steps": [
                {"step": 1, "description": "菊花5g、枸杞子10g洗净", "duration": 2},
                {"step": 2, "description": "加沸水300ml冲泡，加盖闷5-10分钟", "duration": 10},
                {"step": 3, "description": "可反复冲泡2-3次饮用", "duration": 1},
            ],
            "ingredients": [{"id": "ig-18", "amount": 10}],
            "herbs": [{"id": "hb-12", "amount": 5}, {"id": "hb-05", "amount": 10}],
        },
        {
            "id": "rc-05", "name": "茯苓山药排骨汤", "description": "健脾益气，渗湿安神。适用于脾胃气虚型食欲不振、神疲乏力。",
            "calories": 350, "cooking_time": 90, "difficulty": "中等", "season": "通用", "meal_type": "午餐",
            "efficacy": ["健脾益气", "渗湿和胃", "补肾固精"],
            "suitable_syndromes": ["脾胃气虚证", "气血两虚证"],
            "contraindications": ["大便燥结者减量"],
            "steps": [
                {"step": 1, "description": "排骨300g焯水去血沫，山药200g去皮切块，茯苓15g洗净", "duration": 10},
                {"step": 2, "description": "所有材料入砂锅，加足量水，大火煮沸撇沫", "duration": 10},
                {"step": 3, "description": "转小火慢炖1.5小时，加盐、生姜调味", "duration": 90},
            ],
            "ingredients": [{"id": "ig-24", "amount": 300}, {"id": "ig-09", "amount": 200}, {"id": "ig-28", "amount": 10}, {"id": "ig-33", "amount": 3}],
            "herbs": [{"id": "hb-06", "amount": 15}, {"id": "hb-09", "amount": 200}],
        },
        {
            "id": "rc-06", "name": "黄芪当归乌鸡汤", "description": "补气养血，温中健脾。适用于气血两虚型面色萎黄、神疲乏力、月经不调。",
            "calories": 420, "cooking_time": 120, "difficulty": "中等", "season": "冬", "meal_type": "晚餐",
            "efficacy": ["补气养血", "温中健脾", "调经活血"],
            "suitable_syndromes": ["气血两虚证", "脾胃气虚证"],
            "contraindications": ["感冒发热期间不宜", "孕妇禁用", "月经过多者慎用"],
            "steps": [
                {"step": 1, "description": "乌鸡半只洗净斩块焯水，黄芪15g、当归6g、红枣适量洗净", "duration": 10},
                {"step": 2, "description": "所有材料入砂锅，加足量水、生姜3片，大火煮沸撇沫", "duration": 10},
                {"step": 3, "description": "转小火慢炖2小时，出锅前加盐调味", "duration": 120},
            ],
            "ingredients": [{"id": "ig-22", "amount": 400}, {"id": "ig-17", "amount": 30}, {"id": "ig-28", "amount": 10}],
            "herbs": [{"id": "hb-07", "amount": 15}, {"id": "hb-08", "amount": 6}],
        },
        {
            "id": "rc-07", "name": "陈皮山楂饮", "description": "理气健脾，消食化积。适用于食滞胃脘型腹胀、食欲不振。",
            "calories": 50, "cooking_time": 20, "difficulty": "简单", "season": "通用", "meal_type": "加餐",
            "efficacy": ["消食化积", "行气散瘀", "健脾和胃"],
            "suitable_syndromes": ["脾胃气虚证"],
            "contraindications": ["胃酸过多者慎用", "孕妇慎用"],
            "steps": [
                {"step": 1, "description": "陈皮5g洗净，山楂15g去核切片", "duration": 3},
                {"step": 2, "description": "加水400ml，大火煮沸后转小火煮15分钟", "duration": 15},
                {"step": 3, "description": "滤去渣滓，加入冰糖调味饮用", "duration": 2},
            ],
            "ingredients": [{"id": "ig-20", "amount": 15}, {"id": "ig-30", "amount": 10}],
            "herbs": [{"id": "hb-10", "amount": 5}, {"id": "hb-15", "amount": 15}],
        },
        {
            "id": "rc-08", "name": "枸杞红枣银耳羹", "description": "滋阴润肺，补血养颜。适用于阴虚体质及日常养生调理。",
            "calories": 150, "cooking_time": 60, "difficulty": "简单", "season": "秋", "meal_type": "加餐",
            "efficacy": ["滋阴润肺", "补血养颜", "益精明目"],
            "suitable_syndromes": ["阴虚火旺证", "气血两虚证"],
            "contraindications": ["风寒咳嗽不宜", "糖尿病慎用"],
            "steps": [
                {"step": 1, "description": "银耳20g提前泡发撕碎，红枣10枚去核，枸杞10g洗净", "duration": 30},
                {"step": 2, "description": "银耳、红枣入锅，加足量水，大火煮沸转小火炖50分钟", "duration": 50},
                {"step": 3, "description": "加入枸杞、冰糖再煮10分钟即可", "duration": 10},
            ],
            "ingredients": [{"id": "ig-17", "amount": 30}, {"id": "ig-18", "amount": 10}, {"id": "ig-30", "amount": 15}, {"id": "ig-35", "amount": 20}],
            "herbs": [{"id": "hb-05", "amount": 10}, {"id": "hb-11", "amount": 30}, {"id": "hb-23", "amount": 20}],
        },
        {
            "id": "rc-09", "name": "薏米红豆粥", "description": "健脾祛湿，利水消肿。适用于痰湿质、湿热质日常调理。",
            "calories": 280, "cooking_time": 45, "difficulty": "简单", "season": "夏", "meal_type": "早餐",
            "efficacy": ["利水渗湿", "健脾清热", "消肿解毒"],
            "suitable_syndromes": ["脾胃气虚证"],
            "contraindications": ["孕妇慎用薏米", "阴虚者减量"],
            "steps": [
                {"step": 1, "description": "薏米50g、红豆50g提前浸泡2小时", "duration": 120},
                {"step": 2, "description": "泡好的薏米红豆入锅加水，大火煮沸", "duration": 5},
                {"step": 3, "description": "转小火煮40分钟至软烂，加冰糖调味", "duration": 40},
            ],
            "ingredients": [{"id": "ig-05", "amount": 50}, {"id": "ig-06", "amount": 50}, {"id": "ig-30", "amount": 10}],
            "herbs": [{"id": "hb-14", "amount": 50}],
        },
        {
            "id": "rc-10", "name": "山药红枣粥", "description": "补脾养胃，益气养血。适用于脾胃虚弱、气血不足的日常食养。",
            "calories": 260, "cooking_time": 30, "difficulty": "简单", "season": "通用", "meal_type": "早餐",
            "efficacy": ["补脾养胃", "益气养血", "固精止泻"],
            "suitable_syndromes": ["脾胃气虚证", "气血两虚证"],
            "contraindications": ["腹胀积食者不宜"],
            "steps": [
                {"step": 1, "description": "大米100g淘洗，山药150g去皮切小块，红枣10枚去核", "duration": 5},
                {"step": 2, "description": "所有材料入锅加水，大火煮沸", "duration": 5},
                {"step": 3, "description": "转小火熬煮25分钟至粥稠", "duration": 25},
            ],
            "ingredients": [{"id": "ig-01", "amount": 100}, {"id": "ig-09", "amount": 150}, {"id": "ig-17", "amount": 30}],
            "herbs": [{"id": "hb-09", "amount": 150}, {"id": "hb-11", "amount": 30}],
        },
        {
            "id": "rc-11", "name": "葛根菊花饮", "description": "清热解肌，平肝明目。适用于风热感冒初愈及肝热引起的头痛项强。",
            "calories": 40, "cooking_time": 15, "difficulty": "简单", "season": "夏", "meal_type": "饮品",
            "efficacy": ["清热解肌", "平肝明目", "生津止渴"],
            "suitable_syndromes": ["肝火扰心证"],
            "contraindications": ["脾胃虚寒者不宜"],
            "steps": [
                {"step": 1, "description": "葛根15g切片，菊花5g、枸杞5g洗净", "duration": 3},
                {"step": 2, "description": "葛根加水煮10分钟", "duration": 10},
                {"step": 3, "description": "加入菊花、枸杞泡5分钟，调入蜂蜜饮用", "duration": 5},
            ],
            "ingredients": [{"id": "ig-18", "amount": 5}, {"id": "ig-31", "amount": 10}],
            "herbs": [{"id": "hb-12", "amount": 5}, {"id": "hb-05", "amount": 5}, {"id": "hb-22", "amount": 15}],
        },
        {
            "id": "rc-12", "name": "红枣桂圆黑米粥", "description": "补血养心，健脾暖胃。适用于气血不足、手脚冰冷的阳虚体质。",
            "calories": 310, "cooking_time": 45, "difficulty": "简单", "season": "冬", "meal_type": "早餐",
            "efficacy": ["补血养心", "健脾暖胃", "补肾益精"],
            "suitable_syndromes": ["气血两虚证", "心脾两虚证"],
            "contraindications": ["糖尿病慎用", "腹胀积食者不宜"],
            "steps": [
                {"step": 1, "description": "黑米50g、糯米30g淘洗后浸泡30分钟", "duration": 30},
                {"step": 2, "description": "加红枣、桂圆、足量水，大火煮沸", "duration": 5},
                {"step": 3, "description": "转小火熬40分钟至米烂粥稠，加红糖调味", "duration": 40},
            ],
            "ingredients": [{"id": "ig-03", "amount": 30}, {"id": "ig-04", "amount": 50}, {"id": "ig-17", "amount": 20}, {"id": "ig-19", "amount": 10}],
            "herbs": [{"id": "hb-04", "amount": 10}, {"id": "hb-11", "amount": 20}],
        },
        {
            "id": "rc-13", "name": "生姜红糖饮", "description": "解表散寒，温中止呕。适用于风寒感冒初期、女性经期腹痛。",
            "calories": 80, "cooking_time": 10, "difficulty": "简单", "season": "冬", "meal_type": "饮品",
            "efficacy": ["解表散寒", "温中止呕", "暖宫调经"],
            "suitable_syndromes": ["脾胃气虚证"],
            "contraindications": ["热性体质者慎用", "糖尿病患者慎用"],
            "steps": [
                {"step": 1, "description": "生姜5片（约15g）洗净切片，红枣5枚去核", "duration": 2},
                {"step": 2, "description": "加水300ml，煮沸后转小火煮5分钟", "duration": 5},
                {"step": 3, "description": "加入红糖15g搅拌融化即可饮用", "duration": 1},
            ],
            "ingredients": [{"id": "ig-17", "amount": 15}, {"id": "ig-28", "amount": 15}, {"id": "ig-29", "amount": 15}],
            "herbs": [{"id": "hb-16", "amount": 15}, {"id": "hb-11", "amount": 15}],
        },
        {
            "id": "rc-14", "name": "莲子百合炖雪梨", "description": "滋阴润燥，清心安神。适用于秋冬季节燥咳、咽干、心烦失眠。",
            "calories": 160, "cooking_time": 40, "difficulty": "简单", "season": "秋", "meal_type": "加餐",
            "efficacy": ["滋阴润燥", "清心安神", "润肺止咳"],
            "suitable_syndromes": ["阴虚火旺证"],
            "contraindications": ["风寒咳嗽不宜", "脾胃虚寒者少食"],
            "steps": [
                {"step": 1, "description": "雪梨1个去核切块，莲子20g去芯，百合15g洗净", "duration": 5},
                {"step": 2, "description": "所有材料放入炖盅，加水至八分满", "duration": 2},
                {"step": 3, "description": "隔水炖35分钟，加入冰糖调味", "duration": 35},
            ],
            "ingredients": [{"id": "ig-10", "amount": 15}, {"id": "ig-11", "amount": 20}, {"id": "ig-21", "amount": 200}, {"id": "ig-30", "amount": 10}],
            "herbs": [{"id": "hb-02", "amount": 20}],
        },
        {
            "id": "rc-15", "name": "四神汤", "description": "健脾养胃，祛湿安神。经典健脾食疗方，适用于脾胃虚弱、食欲不振。",
            "calories": 250, "cooking_time": 60, "difficulty": "简单", "season": "通用", "meal_type": "午餐",
            "efficacy": ["健脾养胃", "祛湿安神", "益气固精"],
            "suitable_syndromes": ["脾胃气虚证"],
            "contraindications": ["大便燥结者不宜"],
            "steps": [
                {"step": 1, "description": "茯苓15g、莲子20g、山药20g、芡实15g洗净", "duration": 5},
                {"step": 2, "description": "排骨或鸡肉200g焯水去血沫", "duration": 5},
                {"step": 3, "description": "所有材料入锅加水，大火煮沸后转小火炖50分钟，加盐调味", "duration": 50},
            ],
            "ingredients": [{"id": "ig-11", "amount": 20}, {"id": "ig-09", "amount": 20}, {"id": "ig-24", "amount": 200}],
            "herbs": [{"id": "hb-06", "amount": 15}, {"id": "hb-02", "amount": 20}, {"id": "hb-09", "amount": 20}],
        },
        {
            "id": "rc-16", "name": "黑芝麻核桃糊", "description": "补肝肾，益精血，润肠通便。适用于肝肾不足、头发早白、便秘。",
            "calories": 300, "cooking_time": 15, "difficulty": "简单", "season": "冬", "meal_type": "早餐",
            "efficacy": ["补肝肾", "益精血", "润肠燥", "乌发明目"],
            "suitable_syndromes": ["气血两虚证"],
            "contraindications": ["便溏腹泻者不宜"],
            "steps": [
                {"step": 1, "description": "黑芝麻30g、核桃仁20g炒香", "duration": 5},
                {"step": 2, "description": "用料理机打磨成粉", "duration": 3},
                {"step": 3, "description": "糯米粉20g加适量水煮成糊，加入粉末搅拌均匀，加蜂蜜调味", "duration": 7},
            ],
            "ingredients": [{"id": "ig-03", "amount": 20}, {"id": "ig-31", "amount": 10}, {"id": "ig-34", "amount": 20}],
            "herbs": [{"id": "hb-21", "amount": 30}],
        },
        {
            "id": "rc-17", "name": "蒲公英绿豆汤", "description": "清热解毒，消暑利湿。适用于湿热质夏季调理、痤疮、口疮。",
            "calories": 150, "cooking_time": 35, "difficulty": "简单", "season": "夏", "meal_type": "饮品",
            "efficacy": ["清热解毒", "消暑利湿", "消肿散结"],
            "suitable_syndromes": ["肝火扰心证"],
            "contraindications": ["脾胃虚寒者禁用", "孕妇慎用"],
            "steps": [
                {"step": 1, "description": "绿豆50g洗净浸泡30分钟", "duration": 30},
                {"step": 2, "description": "绿豆加水煮沸后转小火煮至开花", "duration": 25},
                {"step": 3, "description": "加入蒲公英10g再煮5分钟，滤渣加冰糖饮用", "duration": 5},
            ],
            "ingredients": [{"id": "ig-07", "amount": 50}, {"id": "ig-30", "amount": 10}],
            "herbs": [{"id": "hb-19", "amount": 10}],
        },
        {
            "id": "rc-18", "name": "白芍川芎炖鸡蛋", "description": "养血活血，调经止痛。适用于血瘀质女性经期腹痛、月经不调。",
            "calories": 180, "cooking_time": 30, "difficulty": "简单", "season": "通用", "meal_type": "加餐",
            "efficacy": ["养血活血", "调经止痛", "柔肝理气"],
            "suitable_syndromes": ["气血两虚证"],
            "contraindications": ["孕妇禁用", "月经过多者慎用"],
            "steps": [
                {"step": 1, "description": "白芍10g、川芎5g、当归5g用纱布包好", "duration": 3},
                {"step": 2, "description": "药包与鸡蛋2个同煮，水开后煮10分钟", "duration": 10},
                {"step": 3, "description": "取出鸡蛋去壳，放回药汤中再煮10分钟，加红糖调味", "duration": 10},
            ],
            "ingredients": [{"id": "ig-27", "amount": 100}, {"id": "ig-29", "amount": 15}],
            "herbs": [{"id": "hb-17", "amount": 10}, {"id": "hb-18", "amount": 5}, {"id": "hb-08", "amount": 5}],
        },
        {
            "id": "rc-19", "name": "乌梅冰糖饮", "description": "生津止渴，敛肺涩肠。适用于暑热口渴、久咳虚咳。",
            "calories": 60, "cooking_time": 25, "difficulty": "简单", "season": "夏", "meal_type": "饮品",
            "efficacy": ["生津止渴", "敛肺涩肠", "消暑解热"],
            "suitable_syndromes": ["阴虚火旺证"],
            "contraindications": ["表邪未解者不宜", "糖尿病患者慎用"],
            "steps": [
                {"step": 1, "description": "乌梅5枚洗净，山楂10g切片", "duration": 2},
                {"step": 2, "description": "加水500ml，煮沸后转小火煮20分钟", "duration": 20},
                {"step": 3, "description": "滤渣，加入冰糖搅拌溶化，可冰镇饮用", "duration": 2},
            ],
            "ingredients": [{"id": "ig-20", "amount": 10}, {"id": "ig-30", "amount": 20}],
            "herbs": [{"id": "hb-25", "amount": 15}, {"id": "hb-15", "amount": 10}],
        },
        {
            "id": "rc-20", "name": "山药薏米排骨汤", "description": "健脾祛湿，益气养胃。适用于脾胃虚弱、湿气重、浮肿。",
            "calories": 380, "cooking_time": 90, "difficulty": "中等", "season": "通用", "meal_type": "午餐",
            "efficacy": ["健脾祛湿", "益气养胃", "利水消肿"],
            "suitable_syndromes": ["脾胃气虚证"],
            "contraindications": ["孕妇慎用薏米"],
            "steps": [
                {"step": 1, "description": "排骨300g焯水，山药200g去皮切段，薏米30g泡发", "duration": 10},
                {"step": 2, "description": "排骨、薏米、生姜入锅，加水大火煮沸", "duration": 10},
                {"step": 3, "description": "转小火炖1小时后加入山药再炖20分钟，加盐调味", "duration": 80},
            ],
            "ingredients": [{"id": "ig-24", "amount": 300}, {"id": "ig-09", "amount": 200}, {"id": "ig-05", "amount": 30}, {"id": "ig-28", "amount": 10}],
            "herbs": [{"id": "hb-09", "amount": 200}, {"id": "hb-14", "amount": 30}],
        },
    ]

    for r in recipes_data:
        ingredients = r.pop("ingredients", [])
        herbs = r.pop("herbs", [])
        recipe = Recipe(**r)
        db.add(recipe)
        await db.flush()
        for ing in ingredients:
            db.add(RecipeIngredient(recipe_id=recipe.id, ingredient_id=ing["id"], amount_g=ing["amount"]))
        for h in herbs:
            db.add(RecipeHerb(recipe_id=recipe.id, herb_id=h["id"], amount_g=h["amount"]))


# ========== 6. 每日养生签 ==========

DAILY_QUOTES = [
    "春生夏长，秋收冬藏，顺应四时，调和阴阳。",
    "药食同源，以食为养，以养代医。",
    "上工治未病，不治已病。",
    "五谷为养，五果为助，五畜为益，五菜为充。",
    "正气存内，邪不可干。",
    "虚则补之，实则泻之，寒则温之，热则凉之。",
    "春夏养阳，秋冬养阴。",
    "胃者，水谷之海，六腑之大源也。",
    "五味入胃，各归所喜。",
    "饮食自倍，肠胃乃伤。",
    "恬淡虚无，真气从之，精神内守，病安从来。",
    "食饮有节，起居有常，不妄作劳。",
    "阴阳者，天地之道也，万物之纲纪。",
    "人以天地之气生，四时之法成。",
    "脾为后天之本，气血生化之源。",
    "肾为先天之本，藏精主骨生髓。",
    "心者，君主之官，神明出焉。",
    "肝主疏泄，喜条达而恶抑郁。",
    "肺主气，司呼吸，朝百脉。",
    "通则不痛，痛则不通。",
    "久卧伤气，久坐伤肉，久立伤骨，久行伤筋。",
    "怒伤肝，喜伤心，思伤脾，忧伤肺，恐伤肾。",
    "气血冲和，万病不生，一有怫郁，诸病生焉。",
    "阴平阳秘，精神乃治；阴阳离决，精气乃绝。",
    "治病必求于本。",
    "病从口入，祸从口出，慎言语，节饮食。",
    "三分治，七分养。",
    "药补不如食补，食补不如神补。",
    "春捂秋冻，不生杂病。",
    "流水不腐，户枢不蠹，动也。",
]


async def seed_daily_quotes(db: AsyncSession):
    existing = await db.execute(select(DailyQuote).limit(1))
    if existing.scalar_one_or_none():
        return
    for i, quote in enumerate(DAILY_QUOTES):
        db.add(DailyQuote(id=f"dq-{i+1:02d}", quote_text=quote, source="《黄帝内经》", suitable_season="通用"))


# ========== 7. 管理员用户 ==========

async def seed_admin_user(db: AsyncSession):
    result = await db.execute(select(User).where(User.username == "admin"))
    if result.scalar_one_or_none():
        return
    admin = User(
        id="admin-001",
        username="admin",
        email="admin@yaoshan.com",
        password_hash=hash_password("admin123"),
        role="admin",
    )
    db.add(admin)
    await db.flush()
    db.add(HealthProfile(
        user_id=admin.id,
        gender="male",
        activity_level=3,
        daily_calorie_target=2000,
    ))
