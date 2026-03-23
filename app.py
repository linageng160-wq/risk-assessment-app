import os
# 强制让本地网络请求不经过代理，解决可能出现的 502 网络报错
os.environ["no_proxy"] = "localhost, 127.0.0.1, ::1"

import streamlit as st
import plotly.express as px
import pandas as pd

# 设置页面全局配置
st.set_page_config(page_title="风险评估与智能干预系统", layout="wide")

# ==========================================
# 第一部分：真实问卷题目与选项数据字典 (全部采用防截断的元组格式)
# ==========================================

YLS_CHOICES_YN = ("否", "是")
YLS_CHOICES_4A = ("0个", "1个", "2个", "3个或以上")
YLS_CHOICES_4B = ("无刑事处分", "1个", "2个", "3个或以上")

YLS_QUESTIONS = (
    ("1. 法院曾判决过的关于我的案子(不包括当前案子)我有过几次违法被判有罪的经历", YLS_CHOICES_4A),
    ("2. 爸妈平时不怎么管我,也不清楚我一般在外面干什么", YLS_CHOICES_YN),
    ("3. 我有时上课时会弄出点动静,好引起老师和同学注意", YLS_CHOICES_YN),
    ("4. 我认识的人中有人经常做以下事情:吸烟、喝醉酒、拿别人或者商店里的东西等", YLS_CHOICES_YN),
    ("5. 我最近经常喝酒。", YLS_CHOICES_YN),
    ("6. 我还没找到特别感兴趣的体育项目或社团,所以目前没怎么参加。", YLS_CHOICES_YN),
    ("7. 我对自己非常有信心,有时可能显得不太谦虚,会多说点自己的事。", YLS_CHOICES_YN),
    ("8. 我很崇拜那些敢冒险、为朋友出头的人,觉得他们挺讲义气或有胆。", YLS_CHOICES_YN),
    ("9. 曾在假释(或缓刑)期间,规定要求要做的有些事,我没做到。", YLS_CHOICES_YN),
    ("10. 我喜欢按自己的想法来做事,有时不太听得进爸妈说的话。", YLS_CHOICES_YN),
    ("11. 我有时在学校里因为一些事情和别人有过比较激烈的争执,甚至动过手。", YLS_CHOICES_YN),
    ("12. 当我和别人发生冲突时,有时会控制不住动手", YLS_CHOICES_YN),
    ("13. 我习惯自己的事自己扛,不爱找人帮忙", YLS_CHOICES_YN),
    ("14. 曾在学习改过期间,趁着监管不注意的时候,我自行离开了学习场所。", YLS_CHOICES_YN),
    ("15. 爸妈经常对我大吼大叫、动手打我,家里的规矩也很严", YLS_CHOICES_YN),
    ("16. 我在学习上遇到困难,成绩不太理想", YLS_CHOICES_YN),
    ("17. 我的好兄弟(好闺蜜)经常做吸烟、喝醉酒、逃学、打骂别人等事情。", YLS_CHOICES_YN),
    ("18. 我几乎每天都会碰香烟(或电子烟),没事就来两口解闷。", YLS_CHOICES_YN),
    ("19. 当我沮丧或愤怒时,有时会控制不住自己的行为", YLS_CHOICES_YN),
    ("20. 之前规定过只要做到一些要求的事情就不用去专门学校或少管所,但我没能做到。", YLS_CHOICES_YN),
    ("21. 我的监护人管我的方式完全不一样,有的松有的紧", YLS_CHOICES_YN),
    ("22. 我和学校里的同学不太亲近,感觉没什么共同语言,总是玩不到一块儿。", YLS_CHOICES_YN),
    ("23. 我曾经从该待的地方(例如学校,家庭)自行离开,一直没回去。", YLS_CHOICES_YN),
    ("24. 我习惯自己的事自己扛,别人要来帮我时,一般会拒绝。", YLS_CHOICES_YN),
    ("25. 我容易分心,不太容易一直专注在一件事情上", YLS_CHOICES_YN),
    ("26. [控制题] 该题请选择2个。", YLS_CHOICES_4A),
    ("27. 我曾有被假释的经历。", YLS_CHOICES_YN),
    ("28. 我曾碰过朋友带的一些东西,觉得好奇,用了之后感觉晕乎乎的,人有点飘。", YLS_CHOICES_YN),
    ("29. 我几乎不认识经常做运动、看书、做志愿活动的人。", YLS_CHOICES_YN),
    ("30. 我发现自己花在游戏(或刷视频等)上的时间很多", YLS_CHOICES_YN),
    ("31. 我和老师的关系处得不太好,甚至有些矛盾", YLS_CHOICES_YN),
    ("32. 曾在派出所(或看守所、其他警察规定的地方)里待过一段时间。", YLS_CHOICES_YN),
    ("33. 我和爸爸(或者继父)关系不好,平时也没什么话说", YLS_CHOICES_YN),
    ("34. 我遇到不顺心的事时,耐心比较有限,容易觉得烦躁", YLS_CHOICES_YN),
    ("35. 我平时大多是在打发时间解闷,泡网吧玩游戏或在外面玩到很晚。", YLS_CHOICES_YN),
    ("36. 我有自己的想法,有时不太愿意完全按父母或老师说的做。", YLS_CHOICES_YN),
    ("37. 我的好兄弟(好闺蜜)经常做运动、看书、做志愿活动等。", YLS_CHOICES_YN),
    ("38. 我有时不太想去上学,就自己决定不去了,也没跟老师说。", YLS_CHOICES_YN),
    ("39. 我当前被处理的案子,算在我名下的有几个罪名", YLS_CHOICES_4B),
    ("40. 我和妈妈(或者继母)关系不好,平时也没什么话说", YLS_CHOICES_YN),
    ("41. 我暂时还没有固定的个人爱好(不包括不良嗜好)", YLS_CHOICES_YN),
    ("42. 有时我可能没太在意自己说的话或做的事,会让别人不舒服。", YLS_CHOICES_YN),
    ("43. 我平时更关注自己的事,不太注意别人的处境和感受。", YLS_CHOICES_YN),
    ("44. [控制题] 该题请选择是。", YLS_CHOICES_YN),
    ("45. 我最近没打算工作,也没去找工作。", YLS_CHOICES_YN),
    ("46. 我曾经为了上网或者别的消费,通过一些不对的方式搞了点钱。", YLS_CHOICES_YN),
    ("47. 面对讨厌的人,我会忍不住说一些伤人或难听的话", YLS_CHOICES_YN)
)

CTQ_CHOICES = ("从不", "偶尔", "有时", "常常", "总是")
CTQ_QUESTIONS = (
    "1. 我吃不饱", "2. 有人照顾我、保护我", "3. 家里有人喊我“笨蛋”、“丑八怪”等侮辱性称呼",
    "4. 父母酗酒以至于无法照顾家庭", "5. 家里有人使我觉得自己很重要或不一般", "6. 我总是只能穿脏衣服",
    "7. 我能感受到家里人爱我", "8. 我觉得父母希望从来没有生过我", "9. 家里有人打我造成很重的伤",
    "10. 我对家中现状满意,没什么想改的", "11. 家里有人打得我鼻青脸肿或伤痕累累", "12. 家里有人在惩罚我时使用皮带硬物",
    "13. 家里人彼此互相关心", "14. 家里有人向我说过刻薄或侮辱性的话", "15. 我觉得我受到了身体上的虐待",
    "16. 我的童年是美好的", "17. 我被打的很重,引起了外人的注意", "18. 我觉得家里有人憎恨我",
    "19. 家里人关系很亲密", "20. 有人试图以性的方式触摸我或让我抚摸他", "21. 有人威逼或引诱我做性方面的事",
    "22. 我的家是世上最好的", "23. 有人试图让我做或看性方面的事", "24. 有人猥亵我",
    "25. 我认为我受到了情感上的虐待", "26. 如果我需要,会有人送我去医院", "27. 我认为我受到了性方面的虐待",
    "28. 家是我力量和支持的源泉"
)

AQ_CHOICES = ("完全不符合", "比较不符合", "一半符合", "基本符合", "完全符合")
AQ_QUESTIONS = (
    "1. 某些情况下,我会控制不住而打人。", "2. 我不同意朋友意见时,就当面反对。", "3. 我的脾气一点就着,但一会儿就好",
    "4. 我的嫉妒心较强。", "5. 很烦躁时我会想到伤害自己", "6. 如果有人故意找我麻烦,严重时我会揍他。",
    "7. 我喜欢否定他人的意见", "8. 事情不顺利时我的烦躁会表现出来", "9. 我觉得我遇到不公平的事较多",
    "10. 很生气时我会因不小心而受伤", "11. 如果有人打我,我会还击。", "12. 当人们干扰我时,我会毫不客气地指责他们。",
    "13. 我生气时感觉象个火药库,随时会爆炸。", "14. 陌生人对我过于友好时,我怀疑对方另有目的", "15. 特别激动时我会忽视自身安全",
    "16. 我比别人打架稍多一些", "17. 当人们与我意见不同时,我会忍不住与其争论", "18. 我难以控制自己的脾气",
    "19. 我对某些事情感到难以忘记并依然时时为之气愤。", "20. 很自责时我会惩罚自己", "21. 必要时我用武力维护自己的权利",
    "22. 我容易与人发生争吵", "23. 看到不顺眼的事,我容易发火", "24. 我认为有“朋友”说我的坏话",
    "25. 情绪不好时我会做出诸如大量吸烟、喝酒等危害自身健康的行为。", "26. 如果周围人为难我到一定程度,我会动手打架。",
    "27. 我会没理由的发脾气。", "28. 当别人对我特别好时,我觉得他们有所企图", "29. 我很生气时,会当他人面摔东西",
    "30. 我怀疑有人在背后嘲笑我"
)

MD_CHOICES = ("完全不同意", "比较不同意", "不确定", "比较同意", "完全同意")
MD_QUESTIONS = (
    "1. 为了保护朋友而大打出手没什么不对", "2. 为了家人的需要可以去偷窃", "3. 可以攻击那些危害了你家庭名声的人",
    "4. 为了让朋友摆脱困境,可以去说谎。", "5. 背后议论别人只是开玩笑而已", "6. 未经朋友允许而看他的作业只不过算是“借阅”",
    "7. 偶尔放纵一下也没关系", "8. 与那些偷了一大笔钱的人相比,偷一点钱算不上什么严重的事情", "9. 与考试作弊的人相比,不努力学习就不是大事了",
    "10. 与其他违法的事情相比,从商店拿东西而不付账没什么大不了", "11. 如果老师不惩罚作弊者,那么学生就不该受指责",
    "12. 要是一个人被迫去做某事,那么他就不该受到指责", "13. 若某人因朋友强迫而做了坏事,那他就不该受指责",
    "14. 团队成员不该因为团队犯的错误而受到指责", "15. 一个仅仅教唆他人违反纪律的学生,不该因为他人听从而受指责",
    "16. 我们一帮人做了坏事我只是跟着一起做", "17. 人们不会介意被取笑,因为这说明别人对他们感兴趣", "18. 取笑别人并不会真的伤害他们",
    "19. 侮辱不会真正地伤害到任何人", "20. 如果一个人乱放东西,那么东西被偷只能怪他自己", "21. 受到虐待的人一定是做了什么让别人这样对待他",
    "22. 如果老板虐待员工,那么员工在工作中行为不端就不能算他们的错", "23. 一些人就应该受到非人的待遇",
    "24. 可以不好好对待那些行为不干不净的人。", "25. 那些惹人讨厌的人不值得大家把他当人对待"
)

# 映射索引配置
AQ_ANG_IDX = (2, 4, 7, 9, 12, 14, 17, 19, 22, 24, 26, 28)
EN_IDX = (4, 6, 12, 18, 27)

# ==========================================
# 页面 1：前端全真问卷采集页
# ==========================================
def survey_page():
    st.title("📝 第一步：全真问卷前端数据采集")
    st.info("请仔细阅读并填答以下 129 道题目。系统将在后台自动应用反向计分及维度提取引擎。")
    
    # 启用表单机制，防止填一题页面就刷新一次
    with st.form("survey_form"):
        t1, t2, t3, t4 = st.tabs(("问卷一 (YLS风险)", "问卷二 (CTQ创伤)", "问卷三 (AQ攻击性)", "问卷四 (MD认知)"))
        
        with t1:
            st.subheader("青少年服务等级与个案管理量表")
            for i, (text, choices) in enumerate(YLS_QUESTIONS):
                st.radio(text, options=choices, key=f"yls_{i}", horizontal=True)
                
        with t2:
            st.subheader("童年期经历问卷 (系统已内置自动反向计分算法)")
            for i, text in enumerate(CTQ_QUESTIONS):
                st.radio(text, options=CTQ_CHOICES, key=f"ctq_{i}", horizontal=True)
                
        with t3:
            st.subheader("行为与思考方式问卷")
            for i, text in enumerate(AQ_QUESTIONS):
                st.radio(text, options=AQ_CHOICES, key=f"aq_{i}", horizontal=True)
                
        with t4:
            st.subheader("道德与认知推脱问卷")
            for i, text in enumerate(MD_QUESTIONS):
                st.radio(text, options=MD_CHOICES, key=f"md_{i}", horizontal=True)
                
        # 表单提交按钮
        submitted = st.form_submit_button("🚀 提交全部答卷并运行智能测算算法", type="primary")
        
        if submitted:
            # 1. 计算问卷四 (MD_total) 均值
            q4_ans = list()
            for i in range(25):
                q4_ans.append(MD_CHOICES.index(st.session_state[f"md_{i}"]))
            md_total = sum(q4_ans) / len(q4_ans)
            
            # 2. 计算问卷三 (AQ_Ang) 特定12题均值
            q3_ans = list()
            for i in range(30):
                q3_ans.append(AQ_CHOICES.index(st.session_state[f"aq_{i}"]))
            aq_ang_vals = list(q3_ans[i] for i in AQ_ANG_IDX)
            aq_ang = sum(aq_ang_vals) / len(aq_ang_vals)
            
            # 3. 计算问卷二 (CTQ_EN) 特定5题均值，并执行反向计分
            q2_ans = list()
            for i in range(28):
                q2_ans.append(CTQ_CHOICES.index(st.session_state[f"ctq_{i}"]) + 1)
            en_vals = list()
            for i in EN_IDX:
                rev_score = 6 - q2_ans[i]  # 5点量表的标准反向计分公式
                en_vals.append(rev_score)
            en_score = sum(en_vals) / len(en_vals)
            
            # 跨页面保存计算结果
            st.session_state.md = md_total
            st.session_state.aq = aq_ang
            st.session_state.en = en_score
            st.session_state.submitted = True
            
            # 自动跳转结果页
            st.switch_page(page_results)

# ==========================================
# 页面 2：结果展示、图表与 AI 助手页
# ==========================================
def results_page():
    st.title("📊 第二步：多维风险画像与干预面板")
    
    # 拦截校验
    if 'submitted' not in st.session_state:
        st.warning("请先在左侧菜单返回「前端问卷采集」页面提交真实数据。")
        return

    # 提取后台计算的分数
    md = st.session_state.md
    aq = st.session_state.aq
    en = st.session_state.en
    
    # 后台白盒决策树判定逻辑
    if md <= 0.42:
        risk_level = "🟢 低风险"
    elif md > 0.42 and aq <= 0.96 and en <= 1.30:
        risk_level = "🟢 低风险"
    elif md > 0.42 and aq <= 0.96 and en > 1.30:
        risk_level = "🟡 中等风险"
    elif md > 0.42 and 0.96 < aq <= 1.46:
        risk_level = "🟡 中等风险"
    elif md > 0.42 and aq > 1.46:
        risk_level = "🔴 高风险"
    else:
        risk_level = "⚪ 数据异常"
    
    # 布局渲染
    col1, col2 = st.columns((1, 1))
    
    with col1:
        st.subheader("1. 系统测算定级与对策")
        st.error(f"**后台综合判定定级：{risk_level}**")
        st.markdown(f"**提取的核心指标均分：**\n* 愤怒值 (AQ_Ang)：{aq:.2f}\n* 道德推脱 (MD_total)：{md:.2f}\n* 情感忽视 (CTQ_EN)：{en:.2f}")
        
        # 对应干预策略下发
        if "低风险" in risk_level:
            st.markdown("**【系统推荐标准化干预对策】**\n1. 每学年一次风险扫描。\n2. 每学期2次普及性心理健康教育。\n3. 向家庭推送每学期至少1次教养知识。")
        elif "中等风险" in risk_level:
            st.markdown("**【系统推荐标准化干预对策】**\n1. 强制开启愤怒管理小组（约16周、共8次）。\n2. 配置每学期2次同伴支持团队拓展。\n3. 安排共计6次的人际交往破冰训练。")
        else:
            st.markdown("**【系统推荐标准化干预对策】**\n1. 强制实施攻击替代训练（AST），8周完成32学时。\n2. 专属社工每周1次深度一对一疏导。\n3. 签订严苛《行为契约》并每日打卡监督。")
        
    with col2:
        st.subheader("2. 核心特征雷达图")
        # 动态绘制专属该青少年的雷达图
        df = pd.DataFrame(dict(
            Score=(md, aq, en, 2.0, 1.5), 
            Dimension=('道德脱轨程度', '攻击性与愤怒失控', '家庭情感忽视', '常模对比基线A', '常模对比基线B')
        ))
        fig = px.line_polar(df, r='Score', theta='Dimension', line_close=True, range_r=(0, 5))
        fig.update_traces(fill='toself', line_color='#FF4B4B')
        st.plotly_chart(fig, use_container_width=True)

    st.divider()
    
    # AI 交互能力拓展区
    st.subheader("🤖 3. 智能社工个案辅助 AI")
    st.info("此模块为您后续接入大模型预留。系统已将上述图表分数在后台对齐，您可以直接要求 AI 生成第一面谈提纲。")
    
    prompt = st.chat_input("向 AI 助手提问，例如：'基于该生情况，请生成一份第一次面谈的破冰话术建议'")
    if prompt:
        with st.chat_message("user"):
            st.write(prompt)
        with st.chat_message("assistant"):
            st.write(f"**AI 深度分析回复：**\n\n收到您的提问：“{prompt}”\n\n系统检测到该名青少年的 **愤怒值高达 {aq:.2f}**。基于 RNR 矫治模型，建议如下：\n\n"
                     "1. **建立安全感**：避免开场直接指出其违纪行为，可以先探讨其在家庭中未被满足的需求。\n"
                     "2. **情绪降温技巧**：在交谈中如果发现其呼吸急促、握拳，应立即暂停说教，尝试引导深呼吸...\n"
                     "*(注：在此处将正式的大模型 API 代码替换 print 即可激活)*")

# ==========================================
# 核心路由器：构建原生多页导航
# ==========================================
page_survey = st.Page(survey_page, title="1. 填答全真问卷", icon="📝")
page_results = st.Page(results_page, title="2. 测算结果与 AI", icon="📊")

pg = st.navigation((page_survey, page_results))
pg.run()