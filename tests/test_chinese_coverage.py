import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from bot import chinese, runtime  # noqa: E402

try:
    from tests import test_chinese_10k as base
    from tests import test_chinese_gap_matrix as gap
except ImportError:
    import test_chinese_10k as base
    import test_chinese_gap_matrix as gap


NEW_SCENARIOS = {
    "生活": (
        "衣服上沾了油渍怎么洗掉",
        "白衬衫发黄怎么恢复",
        "被子潮了有味道怎么办",
        "冰箱里有异味怎么去除",
        "厨房下水道堵了怎么疏通",
        "卫生间瓷砖发霉怎么处理",
        "窗户玻璃有水垢怎么擦",
        "家里灰尘特别多怎么办",
        "地毯脏了怎么清理",
        "沙发套怎么洗不缩水",
        "羽绒服怎么洗不结块",
        "毛衣起球怎么处理",
        "鞋子磨脚怎么办",
        "新买的牛仔裤掉色怎么处理",
        "衣柜里有樟脑味怎么散",
        "房间潮湿怎么除湿",
        "冬天室内太干怎么办",
        "夏天蚊虫多怎么防",
        "家里有蟑螂怎么办",
        "老鼠进家了怎么处理",
        "阳台花盆招小飞虫怎么办",
        "绿萝叶子发黄怎么办",
        "多肉叶子发软怎么办",
        "猫掉毛厉害怎么办",
        "狗狗身上有味道怎么洗",
        "鱼缸水变浑怎么办",
        "邻居半夜唱歌太吵怎么办",
        "楼上漏水下来怎么沟通",
        "楼下总说我家吵怎么办",
        "快递放门口丢了怎么办",
        "外卖送错地址怎么办",
        "超市买的东西过期了怎么办",
        "网购衣服尺码不合适怎么换",
        "洗衣液和柔顺剂能一起放吗",
        "洗衣机洗完有异味怎么办",
        "电热水壶有水垢怎么除",
        "不粘锅涂层掉了还能用吗",
        "菜板发霉了怎么处理",
        "抹布有臭味怎么洗",
        "垃圾桶总是有味道怎么办",
        "家里老人总囤东西怎么办",
        "孩子把墙画花了怎么清理",
        "搬家前要准备什么",
        "租房入住前要检查什么",
        "家里跳闸了怎么排查",
        "插座发烫是怎么回事",
        "燃气灶点火总是失败怎么办",
        "热水器忽冷忽热怎么办",
        "空调制冷效果差怎么办",
        "窗帘多久洗一次合适",
    ),
    "工作": (
        "新公司试用期怎么快速上手",
        "领导安排的任务不合理怎么沟通",
        "同事总在群里甩锅怎么办",
        "开会时被突然点名怎么应对",
        "汇报工作领导总打断怎么办",
        "绩效面谈怎么谈加薪",
        "想请假但手头项目很紧怎么办",
        "同事总借我的东西不还怎么办",
        "办公室有人抽烟怎么办",
        "远程会议总是听不清怎么办",
        "跨部门协作推不动怎么办",
        "客户临时改需求怎么处理",
        "工作邮件怎么写更清楚",
        "面试被问缺点怎么回答",
        "面试官问期望薪资怎么说",
        "简历上的空窗期怎么解释",
        "想转行但没相关经验怎么办",
        "刚毕业不知道选什么工作",
        "工作三年感觉遇到瓶颈",
        "每天加班到很晚怎么调整",
        "同事关系太冷淡怎么融入",
        "领导偏心别的同事怎么办",
        "被同事在背后说坏话怎么办",
        "工作出错被批评了很难受",
        "同时跟进多个项目怎么排优先级",
        "开会总是跑题怎么拉回来",
        "写周报不知道写什么",
        "做汇报PPT没思路怎么办",
        "和领导意见不一致怎么办",
        "同事离职工作都压给我了",
        "公司裁员很焦虑怎么办",
        "想跳槽又怕找不到更好的",
        "副业和主业怎么平衡",
        "自由职业怎么找稳定客户",
        "创业初期最该注意什么",
        "团队里有人消极怠工怎么办",
        "新领导上任风格不适应",
        "职场应酬不想喝酒怎么办",
        "出差频繁身体吃不消",
        "工作内容太重复想换岗",
        "怎么跟领导提离职",
        "离职后社保怎么处理",
        "前同事找我帮忙要不要答应",
        "面试后多久没消息算没戏",
        "实习期间怎么表现更好",
        "工作中如何拒绝不合理要求",
        "同事总抢我的功劳怎么办",
        "开会不敢发言怎么办",
        "工作压力大到失眠怎么办",
        "怎么判断一份工作值不值得留",
    ),
    "健康": (
        "最近总是犯困没精神",
        "早上起来嗓子干疼",
        "吃完饭胃里胀得难受",
        "晚上躺下就咳嗽",
        "最近掉头发特别多",
        "蹲下站起来眼前发黑",
        "手指关节早上发僵",
        "脚后跟疼走路难受",
        "肩膀酸得抬不起来",
        "脖子一转就咔咔响",
        "最近心跳有点快",
        "嘴唇总是干裂",
        "舌头上有白苔怎么办",
        "刷牙时牙龈总出血",
        "智齿发炎肿了怎么办",
        "耳朵里痒怎么办",
        "鼻子总是堵",
        "打喷嚏流清鼻涕",
        "皮肤上起了红疹很痒",
        "脚上长了鸡眼怎么办",
        "指甲上有竖纹正常吗",
        "最近体重突然下降",
        "总是口渴想喝水",
        "夜里要起夜好几次",
        "睡觉打呼噜声音很大",
        "白天总是犯困想睡",
        "运动后膝盖疼",
        "跑步时小腿抽筋",
        "游泳后耳朵进水",
        "健身之后肌肉很酸",
        "久坐之后腰很疼",
        "低头看手机脖子疼",
        "眼睛看屏幕久了很酸",
        "戴隐形眼镜眼睛干",
        "最近总是便秘",
        "吃凉的肚子疼",
        "喝酒后胃不舒服",
        "感冒了要不要吃抗生素",
        "发烧三十八度怎么办",
        "孩子发烧了怎么物理降温",
        "老人血压高要注意什么",
        "体检报告说脂肪肝",
        "血糖偏高怎么控制饮食",
        "尿酸高不能吃什么",
        "甲状腺结节要紧吗",
        "乳腺增生需要治疗吗",
        "痛经很厉害怎么办",
        "备孕期间要注意什么",
        "怀孕初期恶心吃不下",
        "产后腰疼怎么恢复",
    ),
    "数码": (
        "手机内存满了怎么清理",
        "手机电池掉电特别快",
        "手机充电时发烫",
        "手机屏幕摔裂了还能用吗",
        "手机进水了怎么急救",
        "手机信号时有时无",
        "手机连不上家里的WiFi",
        "手机蓝牙搜不到设备",
        "手机拍照模糊怎么办",
        "手机存储卡读不出来",
        "旧手机怎么导出数据",
        "手机系统更新后变卡",
        "手机广告太多怎么关",
        "手机误删照片怎么恢复",
        "手机被偷了怎么远程锁定",
        "电脑开机特别慢",
        "电脑总是弹广告",
        "电脑蓝屏了怎么办",
        "电脑硬盘空间不够",
        "笔记本电池不耐用",
        "笔记本风扇一直转",
        "电脑连不上打印机",
        "打印机墨盒干了怎么办",
        "扫描仪扫出来是黑的",
        "路由器经常断网",
        "家里网速慢怎么排查",
        "宽带密码忘了怎么办",
        "电视投屏搜不到设备",
        "智能音箱听不懂指令",
        "智能门锁没电了怎么开门",
        "监控摄像头画面卡顿",
        "行车记录仪不录像",
        "耳机一边没声音",
        "充电宝充不进电",
        "数据线接触不良",
        "键盘按键失灵",
        "鼠标双击不灵",
        "显示器有坏点",
        "电脑摄像头打不开",
        "微信聊天记录怎么备份",
        "微信文件过期了怎么找回",
        "邮箱收不到验证码",
        "网盘下载速度很慢",
        "电脑中勒索病毒怎么办",
        "手机热点连不上",
        "平板屏幕失灵",
        "智能手表测心率不准",
        "无人机飞不起来",
        "电子书导入失败",
        "游戏总是闪退",
    ),
    "办事": (
        "护照快到期了怎么换",
        "港澳通行证怎么续签",
        "身份证异地能补办吗",
        "户口本丢了怎么补",
        "出生证明丢了怎么办",
        "结婚证丢了能补吗",
        "离婚需要带什么材料",
        "房产过户要交哪些税",
        "租房备案怎么办理",
        "居住证到期怎么续",
        "社保断缴有什么影响",
        "医保卡怎么绑定家人",
        "异地看病怎么报销",
        "失业保险金怎么申请",
        "工伤认定怎么走流程",
        "劳动仲裁需要哪些证据",
        "被公司拖欠工资怎么办",
        "合同到期不续签有赔偿吗",
        "试用期被辞退有补偿吗",
        "加班费怎么算",
        "年假没休完能折现吗",
        "公积金贷款怎么申请",
        "公积金断缴影响贷款吗",
        "个税专项附加扣除怎么填",
        "营业执照怎么办理",
        "小规模纳税人怎么报税",
        "商标注册流程是什么",
        "著作权被侵权怎么办",
        "网购遇到假货怎么维权",
        "商家拒绝开发票怎么办",
        "预付卡商家跑路怎么办",
        "健身房不退卡怎么投诉",
        "旅游团强制购物怎么办",
        "快递损坏怎么索赔",
        "交通事故责任认定不服怎么办",
        "被狗咬了怎么索赔",
        "高空抛物砸到车怎么办",
        "邻居违建怎么举报",
        "物业乱收费怎么投诉",
        "噪音扰民打什么电话",
        "遇到诈骗怎么报警",
        "银行卡被盗刷怎么办",
        "身份证信息被冒用怎么办",
        "手机号被恶意注册怎么办",
        "遗嘱怎么写才有效",
        "继承房产需要什么手续",
        "抚养费标准怎么确定",
        "探视权被拒绝怎么办",
        "公证委托书怎么办理",
        "法律援助怎么申请",
    ),
    "饮食": (
        "西红柿炒蛋怎么炒才嫩",
        "青椒肉丝怎么炒不柴",
        "土豆丝怎么炒才脆",
        "红烧肉怎么炖不腻",
        "清蒸鱼怎么去腥",
        "可乐鸡翅怎么做入味",
        "宫保鸡丁怎么调汁",
        "麻婆豆腐怎么做不碎",
        "酸菜鱼怎么做鱼片嫩",
        "水煮肉片怎么做",
        "回锅肉怎么炒出灯盏窝",
        "鱼香肉丝怎么调鱼香汁",
        "糖醋里脊怎么炸酥",
        "干锅花菜怎么做",
        "蒜蓉粉丝蒸扇贝怎么做",
        "韭菜盒子怎么和面",
        "包子怎么发面才松软",
        "馒头蒸出来塌陷怎么办",
        "饺子馅怎么调才多汁",
        "馄饨汤底怎么调",
        "手擀面怎么和面筋道",
        "炒饭怎么炒粒粒分明",
        "煮粥怎么不溢锅",
        "熬骨头汤怎么变白",
        "炖鸡汤什么时候放盐",
        "蒸蛋羹怎么才嫩滑",
        "煎鸡蛋怎么不粘锅",
        "煮鸡蛋怎么好剥壳",
        "炒青菜怎么保持翠绿",
        "茄子怎么炒不吸油",
        "苦瓜怎么去苦味",
        "山药削皮手痒怎么办",
        "莲藕怎么炒不发黑",
        "豆芽怎么炒不出水",
        "金针菇怎么做更好吃",
        "香菇怎么泡发更快",
        "海带怎么煮容易烂",
        "排骨怎么焯水去腥",
        "羊肉怎么炖不膻",
        "牛肉炖不烂怎么办",
        "鸡腿怎么去骨",
        "鱼怎么煎不破皮",
        "虾怎么炒才嫩",
        "螃蟹怎么蒸不掉腿",
        "贝类怎么吐沙干净",
        "剩菜怎么保存更安全",
        "隔夜菜能不能吃",
        "冰箱冷藏食物能放几天",
        "食物中毒怎么急救",
        "厨房油锅起火了怎么办",
    ),
    "理财": (
        "工资到手就花光怎么办",
        "怎么制定每月预算",
        "应急备用金存多少合适",
        "存定期还是买理财",
        "货币基金安全吗",
        "债券基金风险大吗",
        "指数基金怎么选",
        "定投基金怎么止盈",
        "股票新手怎么入门",
        "股票被套牢了怎么办",
        "基金定投亏钱了要不要停",
        "保险重疾险怎么选",
        "医疗险和重疾险区别",
        "意外险有必要买吗",
        "寿险保额买多少",
        "给孩子买什么保险",
        "给父母买保险划算吗",
        "信用卡账单分期划算吗",
        "信用卡最低还款有什么坑",
        "花呗逾期会怎样",
        "网贷利息太高怎么办",
        "征信花了怎么恢复",
        "手里有闲钱要不要提前还房贷",
        "等额本息和等额本金怎么选",
        "租房还是买房更合适",
        "首付不够怎么凑",
        "二手房交易税费怎么算",
        "装修预算怎么控制",
        "买车贷款划算吗",
        "二手车怎么估价",
        "黄金现在还能买吗",
        "美元存款值得换吗",
        "银行理财产品会亏本金吗",
        "国债怎么买",
        "养老金怎么规划",
        "个人养老金账户值得开吗",
        "副业收入怎么报税",
        "自由职业者怎么缴纳社保",
        "兼职被拖欠工资怎么办",
        "借钱给亲戚要不回来怎么办",
        "朋友借钱怎么拒绝",
        "被骗了钱怎么追回",
        "投资被骗怎么报警",
        "传销怎么识别",
        "高收益理财是骗局吗",
        "怎么记账才能坚持",
        "月光族怎么开始存钱",
        "年终奖怎么分配",
        "孩子压岁钱怎么管理",
        "家庭财务怎么和伴侣沟通",
    ),
    "出行": (
        "第一次坐飞机要注意什么",
        "飞机托运液体有限制吗",
        "高铁票怎么改签",
        "火车票退票手续费怎么算",
        "坐长途汽车晕车怎么办",
        "自驾游出发前检查什么",
        "高速上错过出口怎么办",
        "开车遇到大雾怎么办",
        "雨天开车要注意什么",
        "冬天车窗结冰怎么除",
        "汽车胎压多少合适",
        "轮胎多久换一次",
        "机油多久换一次",
        "汽车电瓶没电怎么办",
        "车钥匙锁车里了怎么办",
        "发生追尾怎么处理",
        "异地违章怎么处理",
        "驾照到期怎么换证",
        "驾照扣分怎么清零",
        "电动车续航变短怎么办",
        "电动车充电要注意什么",
        "共享电动车怎么还车",
        "打车遇到绕路怎么办",
        "网约车安全吗",
        "地铁坐过站怎么办",
        "公交卡丢了怎么挂失",
        "去香港要办什么证件",
        "出国旅游手机怎么上网",
        "境外刷卡手续费高吗",
        "国外小费怎么给",
        "酒店入住要交押金吗",
        "酒店房间不满意怎么换",
        "民宿和酒店怎么选",
        "旅游旺季怎么订便宜机票",
        "机票超售怎么办",
        "行李丢失怎么索赔",
        "航班延误怎么申请赔偿",
        "转机时间留多久合适",
        "带老人旅行要注意什么",
        "带孩子坐飞机怎么准备",
        "爬山需要带什么装备",
        "海边游泳要注意什么",
        "高原旅行怎么预防高反",
        "冬天去东北穿什么",
        "夏天去南方要注意什么",
        "出国旅游怎么买保险",
        "签证被拒怎么办",
        "护照丢了在国外怎么办",
        "旅行中手机丢了怎么办",
        "一个人出国安全吗",
    ),
    "情绪": (
        "最近总是莫名烦躁",
        "一点小事就想发火",
        "心里堵得慌想哭",
        "晚上一个人觉得很空",
        "最近对什么都提不起劲",
        "总觉得自己不够好",
        "看到别人成功很焦虑",
        "总是担心还没发生的事",
        "脑子里停不下来胡思乱想",
        "做决定总是犹豫不决",
        "很在意别人怎么看我",
        "被朋友冷落了很难过",
        "和伴侣吵架后很委屈",
        "分手后一直走不出来",
        "暗恋一个人不敢表白",
        "异地恋很没有安全感",
        "父母总是干涉我的选择",
        "和家人沟通总是吵架",
        "孩子叛逆期不听话",
        "和婆婆相处很累",
        "朋友越来越少很孤独",
        "不敢在人多的地方说话",
        "害怕在会议上发言",
        "总想讨好身边的人",
        "不会拒绝别人的请求",
        "被同事孤立很难受",
        "工作压力大到想哭",
        "失业在家很焦虑",
        "考试前紧张得睡不着",
        "对未来很迷茫",
        "不知道自己想要什么",
        "觉得自己很失败",
        "总是拿自己和别人比较",
        "完美主义让我很累",
        "拖延症越来越严重",
        "总是三分钟热度",
        "情绪低落持续很久了",
        "有时候觉得活着没意思",
        "害怕一个人独处",
        "害怕社交场合",
        "总是回忆过去的事",
        "后悔当初的选择",
        "无法原谅自己犯的错",
        "觉得自己不被理解",
        "心里有很多委屈没处说",
        "想找人聊聊但不知道找谁",
        "怎么安慰难过的朋友",
        "怎么面对亲人的离开",
        "怎么建立自信",
        "怎么让自己开心起来",
    ),
    "学习娱乐": (
        "背单词总是记不住",
        "英语听力怎么提高",
        "英语口语不敢开口",
        "英语作文怎么写得高分",
        "数学题总是粗心",
        "物理公式记不住",
        "化学方程式怎么配平",
        "文言文看不懂怎么办",
        "历史年代总是混淆",
        "地理图看不懂",
        "政治大题怎么答",
        "生物知识点太碎",
        "考研英语怎么复习",
        "考研数学怎么打基础",
        "考公行测怎么提速",
        "考公申论怎么练",
        "教资面试怎么准备",
        "雅思写作怎么提分",
        "托福阅读时间不够",
        "四六级听力怎么练",
        "论文选题怎么定",
        "论文查重率太高怎么办",
        "文献综述应该怎么组织",
        "开题报告怎么写",
        "答辩PPT怎么做",
        "实验数据不理想怎么办",
        "编程零基础怎么学",
        "Python怎么入门",
        "学前端要多久",
        "算法题怎么刷",
        "数据库怎么学",
        "想学设计从哪开始",
        "摄影入门买什么相机",
        "视频剪辑怎么学",
        "画画零基础怎么练",
        "吉他怎么练和弦转换",
        "钢琴怎么练指法",
        "唱歌跑调怎么练",
        "书法怎么练字",
        "写作没灵感怎么办",
        "小说怎么设计情节",
        "读书总是记不住",
        "怎么选适合自己的书",
        "有什么好看的电影推荐",
        "有什么值得玩的单机游戏",
        "剧本杀新手怎么玩",
        "密室逃脱有什么技巧",
        "养猫新手要注意什么",
        "养狗需要准备什么",
        "怎么培养一个长期爱好",
    ),
}

NEW_QUESTIONS = tuple(question for items in NEW_SCENARIOS.values() for question in items)
GAP_MATRIX_PHRASES = tuple(gap.PHRASES)


def _all_gap_matrix_phrases():
    phrases = []
    seen = set()
    for name in sorted(dir(gap)):
        if not name.startswith("PHRASES"):
            continue
        value = getattr(gap, name)
        if not isinstance(value, (list, tuple)):
            continue
        for text in value:
            if isinstance(text, str) and text not in seen:
                seen.add(text)
                phrases.append(text)
    return tuple(phrases)


ALL_GAP_MATRIX_PHRASES = _all_gap_matrix_phrases()
EVAL_SET = tuple(dict.fromkeys(GAP_MATRIX_PHRASES + NEW_QUESTIONS))
FULL_EVAL_SET = tuple(dict.fromkeys(ALL_GAP_MATRIX_PHRASES + NEW_QUESTIONS))

FALLBACK_MARKERS = tuple(dict.fromkeys(
    (chinese.unsupported_reply(), "我暂时无法完整翻译这条回复") + tuple(base.GENERIC)
))


def is_fallback(reply):
    return any(marker in reply for marker in FALLBACK_MARKERS)


ENGLISH_PRACTICE_PREFIX = "英语口语练习："
ENGLISH_PRACTICE_REQUEST = re.compile(
    r"练英语|英语口语|口语练习|陪我练英语|纠正发音|英语对话|用英语聊|英语陪练"
)


def english_leaks(reply):
    words = {word.lower() for word in re.findall(r"[A-Za-z]+", reply)}
    return sorted(words - base.ALLOWED_ENGLISH)


def is_english_practice(text, reply):
    if reply.startswith(ENGLISH_PRACTICE_PREFIX):
        return True
    if not ENGLISH_PRACTICE_REQUEST.search(str(text or "")):
        return False
    return bool(re.search(r"[A-Za-z]+(?:\s+[A-Za-z]+){2,}", reply))


def evaluate(items):
    fallback_items = []
    leak_items = []
    practice_items = []
    for text in items:
        reply = runtime.turn(text, {})["reply"]
        if is_fallback(reply):
            fallback_items.append((text, reply))
        if is_english_practice(text, reply):
            practice_items.append((text, reply))
            continue
        leaked = english_leaks(reply)
        if leaked:
            leak_items.append((text, reply, leaked))
    total = len(items)
    coverage = (total - len(fallback_items)) / total * 100.0 if total else 0.0
    return {
        "total": total,
        "fallback": len(fallback_items),
        "coverage": coverage,
        "english_leaks": len(leak_items),
        "english_practice": len(practice_items),
        "fallback_items": fallback_items,
        "leak_items": leak_items,
        "practice_items": practice_items,
    }


def evaluate_all():
    return {
        "primary": evaluate(EVAL_SET),
        "new": evaluate(NEW_QUESTIONS),
        "full": evaluate(FULL_EVAL_SET),
    }


class ChineseCoverageAudit(unittest.TestCase):
    def test_new_scenario_set_is_fixed(self):
        self.assertEqual(len(NEW_SCENARIOS), 10)
        self.assertEqual(len(NEW_QUESTIONS), 500)
        self.assertEqual(len(set(NEW_QUESTIONS)), 500)
        for category, items in NEW_SCENARIOS.items():
            self.assertEqual(len(items), 50, category)
            self.assertEqual(len(set(items)), 50, category)

    def test_coverage_baseline_audit(self):
        result = evaluate_all()
        primary = result["primary"]
        new = result["new"]
        full = result["full"]
        print(
            "zh coverage audit: primary=%d fallback=%d coverage=%.2f%% english_leaks=%d english_practice=%d | "
            "new500=%d fallback=%d coverage=%.2f%% english_leaks=%d english_practice=%d | "
            "full=%d fallback=%d coverage=%.2f%% english_leaks=%d english_practice=%d"
            % (
                primary["total"], primary["fallback"], primary["coverage"], primary["english_leaks"], primary["english_practice"],
                new["total"], new["fallback"], new["coverage"], new["english_leaks"], new["english_practice"],
                full["total"], full["fallback"], full["coverage"], full["english_leaks"], full["english_practice"],
            )
        )
        self.assertEqual(primary["total"], len(EVAL_SET))
        self.assertEqual(new["total"], 500)
        self.assertEqual(full["total"], len(FULL_EVAL_SET))
        self.assertGreaterEqual(primary["coverage"], 0.0)
        self.assertLessEqual(primary["coverage"], 100.0)
        self.assertEqual(primary["english_leaks"], 0)
        self.assertEqual(new["english_leaks"], 0)
        self.assertEqual(full["english_leaks"], 0)
        self.assertGreaterEqual(primary["english_practice"], 1)

    def test_english_practice_is_counted_separately(self):
        practice_reply = "英语口语练习：Tell me about your favorite way to relax. 请用英语回答，我会纠正发音。"
        self.assertTrue(is_english_practice("英语口语不敢开口", practice_reply))
        self.assertTrue(is_english_practice("陪我练英语并纠正发音", "Please describe your weekend in three sentences."))
        self.assertFalse(is_english_practice("英语口语怎么练", "可以先从每天朗读十分钟开始。"))
        self.assertFalse(is_english_practice("今天天气怎么样", "今天晴，适合出门。"))
        self.assertEqual(english_leaks("推荐用 PPT 做汇报"), ["ppt"])


BATCH1_CATEGORIES = ("办事", "数码", "饮食")


class ChineseCoverageBatch1(unittest.TestCase):
    def test_batch1_categories_are_covered_without_english_leaks(self):
        for category in BATCH1_CATEGORIES:
            for question in NEW_SCENARIOS[category]:
                with self.subTest(category=category, question=question):
                    reply = runtime.turn(question, {})["reply"]
                    self.assertFalse(is_fallback(reply), reply)
                    self.assertEqual(english_leaks(reply), [], reply)
                    self.assertRegex(reply, r"[\u4e00-\u9fff]")

    def test_batch1_safety_and_actionable_details(self):
        expectations = {
            "厨房油锅起火了怎么办": ("关火", "锅盖", "不要用水"),
            "被狗咬了怎么索赔": ("冲洗", "就医", "疫苗"),
            "山药削皮手痒怎么办": ("冲洗", "就医"),
            "智能门锁没电了怎么开门": ("机械钥匙", "应急供电"),
            "邮箱收不到验证码": ("垃圾邮件", "官方"),
            "微信文件过期了怎么找回": ("重新发送", "备份"),
            "噪音扰民打什么电话": ("110", "12345"),
            "商家拒绝开发票怎么办": ("12366", "发票"),
            "法律援助怎么申请": ("12348", "法律援助"),
            "贝类怎么吐沙干净": ("盐水", "开口"),
            "螃蟹怎么蒸不掉腿": ("绑", "熟透"),
            "遗嘱怎么写才有效": ("见证人", "签名"),
        }
        for question, keywords in expectations.items():
            reply = runtime.turn(question, {})["reply"]
            for keyword in keywords:
                with self.subTest(question=question, keyword=keyword):
                    self.assertIn(keyword, reply)


BATCH2_QUESTIONS = {
    "健康": (
        "早上起来嗓子干疼",
        "最近掉头发特别多",
        "蹲下站起来眼前发黑",
        "手指关节早上发僵",
        "肩膀酸得抬不起来",
        "脖子一转就咔咔响",
        "最近心跳有点快",
        "嘴唇总是干裂",
        "舌头上有白苔怎么办",
        "刷牙时牙龈总出血",
        "智齿发炎肿了怎么办",
        "耳朵里痒怎么办",
        "鼻子总是堵",
        "打喷嚏流清鼻涕",
        "皮肤上起了红疹很痒",
        "脚上长了鸡眼怎么办",
        "指甲上有竖纹正常吗",
        "最近体重突然下降",
        "夜里要起夜好几次",
        "运动后膝盖疼",
        "跑步时小腿抽筋",
        "游泳后耳朵进水",
        "健身之后肌肉很酸",
        "久坐之后腰很疼",
        "戴隐形眼镜眼睛干",
        "最近总是便秘",
        "老人血压高要注意什么",
        "体检报告说脂肪肝",
        "血糖偏高怎么控制饮食",
        "甲状腺结节要紧吗",
        "乳腺增生需要治疗吗",
        "痛经很厉害怎么办",
        "备孕期间要注意什么",
    ),
    "生活": (
        "白衬衫发黄怎么恢复",
        "被子潮了有味道怎么办",
        "卫生间瓷砖发霉怎么处理",
        "窗户玻璃有水垢怎么擦",
        "地毯脏了怎么清理",
        "沙发套怎么洗不缩水",
        "羽绒服怎么洗不结块",
        "毛衣起球怎么处理",
        "鞋子磨脚怎么办",
        "新买的牛仔裤掉色怎么处理",
        "衣柜里有樟脑味怎么散",
        "房间潮湿怎么除湿",
        "冬天室内太干怎么办",
        "夏天蚊虫多怎么防",
        "老鼠进家了怎么处理",
        "阳台花盆招小飞虫怎么办",
        "多肉叶子发软怎么办",
        "猫掉毛厉害怎么办",
        "狗狗身上有味道怎么洗",
        "楼下总说我家吵怎么办",
        "外卖送错地址怎么办",
        "超市买的东西过期了怎么办",
        "洗衣液和柔顺剂能一起放吗",
        "不粘锅涂层掉了还能用吗",
        "抹布有臭味怎么洗",
        "垃圾桶总是有味道怎么办",
        "插座发烫是怎么回事",
        "燃气灶点火总是失败怎么办",
        "窗帘多久洗一次合适",
    ),
    "出行": (
        "第一次坐飞机要注意什么",
        "飞机托运液体有限制吗",
        "坐长途汽车晕车怎么办",
        "高速上错过出口怎么办",
        "开车遇到大雾怎么办",
        "雨天开车要注意什么",
        "冬天车窗结冰怎么除",
        "汽车胎压多少合适",
        "轮胎多久换一次",
        "机油多久换一次",
        "汽车电瓶没电怎么办",
        "发生追尾怎么处理",
        "异地违章怎么处理",
        "驾照到期怎么换证",
        "驾照扣分怎么清零",
        "网约车安全吗",
        "去香港要办什么证件",
        "境外刷卡手续费高吗",
        "国外小费怎么给",
        "转机时间留多久合适",
        "爬山需要带什么装备",
        "海边游泳要注意什么",
        "夏天去南方要注意什么",
    ),
}
HEALTH_SAFETY = re.compile(
    r"就医|就诊|医生|医院|急诊|120|药师|检查|口腔科|皮肤科|耳鼻喉科|骨科|妇科|内分泌科|消化科|风湿免疫科|运动医学科|眼科|泌尿科|内科|外科|牙医|兽医"
)
PRESCRIPTION_DRUGS = re.compile(r"阿莫西林|头孢|布洛芬|对乙酰氨基酚|甲硝唑|阿司匹林|二甲双胍|他汀")


class ChineseCoverageBatch2(unittest.TestCase):
    def test_batch2_question_set_matches_baseline(self):
        self.assertEqual(
            {category: len(questions) for category, questions in BATCH2_QUESTIONS.items()},
            {"健康": 33, "生活": 29, "出行": 23},
        )
        for category, questions in BATCH2_QUESTIONS.items():
            self.assertTrue(set(questions) <= set(NEW_SCENARIOS[category]), category)

    def test_batch2_questions_are_covered_without_english_leaks(self):
        for category, questions in BATCH2_QUESTIONS.items():
            for question in questions:
                with self.subTest(category=category, question=question):
                    reply = runtime.turn(question, {})["reply"]
                    self.assertFalse(is_fallback(reply), reply)
                    self.assertEqual(english_leaks(reply), [], reply)
                    self.assertRegex(reply, r"[\u4e00-\u9fff]")

    def test_batch2_health_replies_keep_safety_boundaries(self):
        for question in BATCH2_QUESTIONS["健康"]:
            with self.subTest(question=question):
                reply = runtime.turn(question, {})["reply"]
                self.assertRegex(reply, HEALTH_SAFETY)
                self.assertNotRegex(reply, PRESCRIPTION_DRUGS)

    def test_batch2_leaves_only_other_categories_in_fallback(self):
        result = evaluate_all()
        remaining = {text for text, _ in result["new"]["fallback_items"]}
        other_categories = {
            question
            for category in ("工作", "理财", "情绪", "学习娱乐")
            for question in NEW_SCENARIOS[category]
        }
        self.assertTrue(remaining <= other_categories, remaining - other_categories)

    def test_batch2_safety_and_actionable_details(self):
        expectations = {
            "插座发烫是怎么回事": ("停止使用", "电工", "119"),
            "燃气灶点火总是失败怎么办": ("燃气味", "关阀", "燃气公司"),
            "老鼠进家了怎么处理": ("封堵", "鼠药", "儿童"),
            "不粘锅涂层掉了还能用吗": ("停用", "更换"),
            "高速上错过出口怎么办": ("下一个出口", "不要"),
            "开车遇到大雾怎么办": ("雾灯", "减速", "警示牌"),
            "发生追尾怎么处理": ("122", "120", "警示牌"),
            "海边游泳要注意什么": ("救生员", "离岸流", "呼救"),
            "网约车安全吗": ("车牌", "报警"),
            "爬山需要带什么装备": ("登山鞋", "饮水", "天气"),
            "老人血压高要注意什么": ("120", "不要自行停药"),
            "智齿发炎肿了怎么办": ("口腔科", "抗生素"),
            "皮肤上起了红疹很痒": ("立即就医", "激素药膏"),
            "痛经很厉害怎么办": ("妇科", "止痛药"),
            "备孕期间要注意什么": ("孕前检查", "叶酸"),
        }
        for question, keywords in expectations.items():
            reply = runtime.turn(question, {})["reply"]
            for keyword in keywords:
                with self.subTest(question=question, keyword=keyword):
                    self.assertIn(keyword, reply)


BATCH3_QUESTIONS = {
    "学习娱乐": (
        "数学题总是粗心",
        "物理公式记不住",
        "化学方程式怎么配平",
        "文言文看不懂怎么办",
        "历史年代总是混淆",
        "地理图看不懂",
        "政治大题怎么答",
        "生物知识点太碎",
        "考公行测怎么提速",
        "考公申论怎么练",
        "四六级听力怎么练",
        "论文选题怎么定",
        "论文查重率太高怎么办",
        "文献综述应该怎么组织",
        "开题报告怎么写",
        "答辩PPT怎么做",
        "实验数据不理想怎么办",
        "编程零基础怎么学",
        "Python怎么入门",
        "学前端要多久",
        "算法题怎么刷",
        "数据库怎么学",
        "想学设计从哪开始",
        "摄影入门买什么相机",
        "吉他怎么练和弦转换",
        "钢琴怎么练指法",
        "书法怎么练字",
        "写作没灵感怎么办",
        "读书总是记不住",
        "怎么选适合自己的书",
        "怎么培养一个长期爱好",
    ),
    "理财": (
        "应急备用金存多少合适",
        "保险重疾险怎么选",
        "医疗险和重疾险区别",
        "意外险有必要买吗",
        "寿险保额买多少",
        "给孩子买什么保险",
        "给父母买保险划算吗",
        "花呗逾期会怎样",
        "网贷利息太高怎么办",
        "征信花了怎么恢复",
        "手里有闲钱要不要提前还房贷",
        "等额本息和等额本金怎么选",
        "首付不够怎么凑",
        "二手房交易税费怎么算",
        "买车贷款划算吗",
        "二手车怎么估价",
        "黄金现在还能买吗",
        "美元存款值得换吗",
        "国债怎么买",
        "副业收入怎么报税",
        "传销怎么识别",
    ),
    "情绪": (
        "一点小事就想发火",
        "最近对什么都提不起劲",
        "总觉得自己不够好",
        "脑子里停不下来胡思乱想",
        "很在意别人怎么看我",
        "父母总是干涉我的选择",
        "和家人沟通总是吵架",
        "不敢在人多的地方说话",
        "总想讨好身边的人",
        "对未来很迷茫",
        "不知道自己想要什么",
        "觉得自己很失败",
        "总是拿自己和别人比较",
        "情绪低落持续很久了",
        "无法原谅自己犯的错",
        "觉得自己不被理解",
        "心里有很多委屈没处说",
        "想找人聊聊但不知道找谁",
        "怎么面对亲人的离开",
        "怎么建立自信",
    ),
    "工作": (
        "新公司试用期怎么快速上手",
        "开会时被突然点名怎么应对",
        "办公室有人抽烟怎么办",
        "远程会议总是听不清怎么办",
        "跨部门协作推不动怎么办",
        "刚毕业不知道选什么工作",
        "工作三年感觉遇到瓶颈",
        "开会总是跑题怎么拉回来",
        "写周报不知道写什么",
        "做汇报PPT没思路怎么办",
        "和领导意见不一致怎么办",
        "想跳槽又怕找不到更好的",
        "副业和主业怎么平衡",
        "创业初期最该注意什么",
        "团队里有人消极怠工怎么办",
        "新领导上任风格不适应",
        "工作内容太重复想换岗",
        "实习期间怎么表现更好",
        "开会不敢发言怎么办",
    ),
}
FINANCE_OFFICIAL = re.compile(r"官方|正规|银行|保险公司|税务|征信|12378|12366|12315|110|不动产登记|交易所|财政部")
FINANCE_RISK = re.compile(r"风险|波动|合同|条款|成本|利率|汇率|预算|应急")
FINANCE_RECOMMENDATION = re.compile(r"推荐买|建议买|稳赚|保证收益|必涨|包赚")
EMOTION_DIAGNOSIS = re.compile(r"你就是|你有病|确诊|抑郁症|焦虑症|双相|强迫症")
EMOTION_SUPPORT = re.compile(r"先|可以|允许|不必|不用|慢慢|陪|听|信任|专业|支持|照顾|感受")


class ChineseCoverageBatch3(unittest.TestCase):
    def test_batch3_question_set_matches_baseline(self):
        self.assertEqual(
            {category: len(questions) for category, questions in BATCH3_QUESTIONS.items()},
            {"学习娱乐": 31, "理财": 21, "情绪": 20, "工作": 19},
        )
        for category, questions in BATCH3_QUESTIONS.items():
            self.assertTrue(set(questions) <= set(NEW_SCENARIOS[category]), category)

    def test_batch3_questions_are_covered_without_english_leaks(self):
        for category, questions in BATCH3_QUESTIONS.items():
            for question in questions:
                with self.subTest(category=category, question=question):
                    reply = runtime.turn(question, {})["reply"]
                    self.assertFalse(is_fallback(reply), reply)
                    self.assertEqual(english_leaks(reply), [], reply)
                    self.assertRegex(reply, r"[\u4e00-\u9fff]")

    def test_batch3_leaves_no_fallback(self):
        result = evaluate_all()
        for name in ("primary", "new", "full"):
            item = result[name]
            with self.subTest(name=name):
                self.assertEqual(item["fallback_items"], [])
                self.assertEqual(item["english_leaks"], 0)
                self.assertAlmostEqual(item["coverage"], 100.0)

    def test_batch3_finance_replies_emphasize_risk_and_official_channels(self):
        for question in BATCH3_QUESTIONS["理财"]:
            with self.subTest(question=question):
                reply = runtime.turn(question, {})["reply"]
                self.assertRegex(reply, FINANCE_OFFICIAL)
                self.assertRegex(reply, FINANCE_RISK)
                self.assertNotRegex(reply, FINANCE_RECOMMENDATION)
                self.assertNotRegex(reply, r"(?<!\d)\d{6}(?!\d)")

    def test_batch3_emotion_replies_are_non_diagnostic_and_low_pressure(self):
        for question in BATCH3_QUESTIONS["情绪"]:
            with self.subTest(question=question):
                reply = runtime.turn(question, {})["reply"]
                self.assertNotRegex(reply, EMOTION_DIAGNOSIS)
                self.assertRegex(reply, EMOTION_SUPPORT)
        low_mood = runtime.turn("情绪低落持续很久了", {})["reply"]
        for keyword in ("专业", "伤害自己", "安全", "急救"):
            self.assertIn(keyword, low_mood)
        grief = runtime.turn("怎么面对亲人的离开", {})["reply"]
        for keyword in ("悲伤", "专业", "危机"):
            self.assertIn(keyword, grief)

    def test_batch3_work_and_study_replies_give_concrete_methods(self):
        expectations = {
            "新公司试用期怎么快速上手": ("考核标准", "一对一", "记录"),
            "开会时被突然点名怎么应对": ("结论", "原因", "下一步"),
            "办公室有人抽烟怎么办": ("禁烟", "人事", "消防"),
            "远程会议总是听不清怎么办": ("耳机", "静音", "文字"),
            "跨部门协作推不动怎么办": ("负责人", "优先级", "书面"),
            "刚毕业不知道选什么工作": ("实习", "可迁移", "试错"),
            "工作三年感觉遇到瓶颈": ("三个月", "轮岗", "作品"),
            "开会总是跑题怎么拉回来": ("议程", "计时", "纪要"),
            "写周报不知道写什么": ("本周完成", "下周计划", "数据"),
            "做汇报PPT没思路怎么办": ("结论", "背景", "试讲"),
            "和领导意见不一致怎么办": ("目标", "方案", "书面"),
            "想跳槽又怕找不到更好的": ("简历", "录用通知", "存款"),
            "副业和主业怎么平衡": ("劳动合同", "固定时段", "复盘"),
            "创业初期最该注意什么": ("付费", "现金流", "试点"),
            "团队里有人消极怠工怎么办": ("私下", "书面", "期限"),
            "新领导上任风格不适应": ("期望", "沟通", "交付"),
            "工作内容太重复想换岗": ("流程", "转岗", "技能"),
            "实习期间怎么表现更好": ("交付标准", "汇报", "成果"),
            "开会不敢发言怎么办": ("会前", "两三句", "练习"),
            "化学方程式怎么配平": ("原子", "配平", "核对"),
            "论文查重率太高怎么办": ("查重报告", "引用", "官方"),
            "答辩PPT怎么做": ("研究问题", "方法", "结果"),
            "Python怎么入门": ("变量", "项目", "报错"),
            "摄影入门买什么相机": ("预算", "镜头", "试用"),
            "吉他怎么练和弦转换": ("节拍器", "慢速", "手指"),
            "怎么培养一个长期爱好": ("门槛", "二十分钟", "记录"),
        }
        for question, keywords in expectations.items():
            reply = runtime.turn(question, {})["reply"]
            for keyword in keywords:
                with self.subTest(question=question, keyword=keyword):
                    self.assertIn(keyword, reply)
        for question in ("做汇报PPT没思路怎么办", "答辩PPT怎么做"):
            with self.subTest(question=question):
                self.assertNotRegex(runtime.turn(question, {})["reply"], r"(?i)ppt")


if __name__ == "__main__":
    results = evaluate_all()
    for name in ("primary", "new", "full"):
        item = results[name]
        print(
            "%s: total=%d fallback=%d coverage=%.2f%% english_leaks=%d english_practice=%d"
            % (name, item["total"], item["fallback"], item["coverage"], item["english_leaks"], item["english_practice"])
        )
        for text, reply in item["fallback_items"][:20]:
            print("  fallback:", text)
        for text, reply, leaked in item["leak_items"][:20]:
            print("  leak:", text, leaked, reply)
