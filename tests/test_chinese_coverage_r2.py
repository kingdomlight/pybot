import ast
import glob
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from bot import runtime  # noqa: E402

try:
    from tests import test_chinese_coverage as coverage
except ImportError:
    import test_chinese_coverage as coverage


R2_SCENARIOS = {
    "法律权益": (
        "租房合同没到期房东要收房怎么办",
        "房东不退押金怎么起诉",
        "中介隐瞒房屋漏水能退中介费吗",
        "合租室友不交房租怎么办",
        "二手房买到凶宅能退房吗",
        "开发商延期交房怎么索赔",
        "买房定金交了能退吗",
        "婚前买房婚后共同还贷怎么分",
        "离婚时彩礼要返还吗",
        "离婚后对方不给抚养费怎么办",
        "离婚协议签了还能反悔吗",
        "家暴怎么申请人身安全保护令",
        "老公转移财产怎么办",
        "遗产继承有遗嘱还要公证吗",
        "父母去世兄弟姐妹争房产怎么办",
        "继子女有继承权吗",
        "借钱没有借条能要回来吗",
        "微信转账记录能当借款证据吗",
        "朋友借钱不还怎么起诉",
        "担保人需要承担什么责任",
        "欠钱不还怎么申请支付令",
        "被公司无故辞退怎么赔偿",
        "公司不签劳动合同怎么办",
        "公司不给交社保怎么维权",
        "竞业协议签了能不去吗",
        "离职后公司扣工资怎么办",
        "工伤期间工资怎么算",
        "上班路上出车祸算工伤吗",
        "被同事打伤公司要负责吗",
        "网购商品与描述不符怎么退一赔三",
        "直播间买到假货怎么维权",
        "美容院办卡后效果不好能退吗",
        "装修公司跑路怎么办",
        "婚庆公司违约怎么索赔",
        "跟团游被导游辱骂怎么投诉",
        "医美失败怎么维权",
        "整形医院虚假宣传怎么办",
        "邻居的猫抓伤孩子怎么赔偿",
        "高空坠物砸伤行人责任怎么划分",
        "楼上漏水泡坏家具怎么索赔",
        "物业断水断电催费合法吗",
        "小区电梯广告收益归谁",
        "业主能换掉物业公司吗",
        "买到过期食品怎么索赔",
        "外卖吃出异物怎么维权",
        "餐厅吃饭滑倒受伤谁负责",
        "被人造谣诽谤怎么维权",
        "网上被人肉搜索怎么办",
        "照片被商家盗用怎么维权",
        "写小说被抄袭怎么维权",
    ),
    "教育升学": (
        "幼儿园怎么选公立还是私立",
        "孩子幼升小要准备什么材料",
        "小升初摇号没摇上怎么办",
        "中考分流是什么意思",
        "中考体育怎么拿满分",
        "高考志愿冲稳保怎么填",
        "高考选专业还是选学校",
        "大学转专业难吗",
        "辅修和双学位有什么区别",
        "保研夏令营怎么申请",
        "考研调剂怎么联系导师",
        "考研复试英语怎么准备",
        "出国留学需要准备哪些材料",
        "留学中介怎么选不踩坑",
        "雅思和托福选哪个",
        "国际学校学费一般多少",
        "成人高考和自考区别",
        "专升本怎么报名",
        "在职研究生值得读吗",
        "非全日制研究生认可度高吗",
        "博士延毕怎么办",
        "研究生和导师关系不好怎么办",
        "论文被拒稿怎么修改",
        "学术会议怎么投稿",
        "大学生怎么找实习",
        "校招和社招有什么区别",
        "大学生要不要考公",
        "师范生就业前景怎么样",
        "教师资格证笔试怎么复习",
        "普通话考试怎么练",
        "计算机二级考哪个科目",
        "英语四六级没过影响毕业吗",
        "孩子上课注意力不集中怎么办",
        "孩子写作业坐不住怎么办",
        "孩子偏科严重怎么办",
        "孩子厌学不想去学校怎么办",
        "孩子早恋家长怎么引导",
        "孩子沉迷手机游戏怎么办",
        "孩子考试焦虑怎么缓解",
        "孩子被同学欺负怎么办",
        "孩子转学手续怎么办理",
        "学区房政策怎么看",
        "课外补习班要不要报",
        "兴趣班怎么选不半途而废",
        "孩子练字多久见效",
        "孩子学编程从几岁开始",
        "孩子阅读习惯怎么培养",
        "高中生睡眠不足怎么办",
        "大学生生活费一个月多少合适",
        "留学回国学历认证怎么办理",
    ),
    "科技互联网": (
        "手机应用总是闪退怎么办",
        "微信语音没有声音怎么办",
        "微信聊天记录迁移到新手机",
        "手机相册里的照片自动消失了",
        "手机自动更新系统好不好",
        "手机号码被标记骚扰电话怎么取消",
        "手机套餐流量总是不够用",
        "携号转网怎么办理",
        "宽带续费怎么选套餐",
        "家里WiFi信号穿墙差怎么办",
        "路由器怎么设置访客网络",
        "电脑桌面文件太多怎么整理",
        "电脑开机密码忘了怎么重置",
        "电脑用一会儿就发烫怎么办",
        "电脑突然断网怎么排查",
        "笔记本电脑充不进电怎么办",
        "键盘进水了怎么急救",
        "显示器屏幕闪烁怎么办",
        "打印机打印出来有条纹",
        "扫描件怎么转成可编辑文字",
        "表格软件公式总是报错",
        "文档排版页码怎么从第二页开始",
        "演示文稿怎么设置自动播放",
        "邮箱附件太大发不出去",
        "网盘文件怎么分享给朋友",
        "浏览器主页被篡改怎么恢复",
        "浏览器总是弹出赌博广告怎么办",
        "手机收到陌生链接能点吗",
        "怎么识别钓鱼网站",
        "社交账号被盗怎么找回",
        "游戏账号被封怎么申诉",
        "游戏充值误操作能退款吗",
        "视频会员自动续费怎么取消",
        "音乐软件下载的歌找不到了",
        "手机投屏到电视总是断开",
        "蓝牙耳机连上没声音",
        "智能手表怎么同步运动数据",
        "扫地机器人总是卡住怎么办",
        "智能音箱怎么连接家里的灯",
        "家用摄像头怎么防止被黑",
        "手机定位不准怎么校准",
        "手机刷公交卡怎么设置",
        "电子身份证怎么申领",
        "电子发票怎么查验真伪",
        "网上挂号怎么绑定医保卡",
        "政务软件怎么实名认证",
        "手机银行转账限额怎么调整",
        "数字人民币怎么开通",
        "旧电脑怎么彻底清除数据",
        "手机以旧换新怎么估价",
    ),
    "文化娱乐": (
        "最近有什么好看的国产剧",
        "悬疑剧推荐几部口碑好的",
        "纪录片适合孩子看的有哪些",
        "动漫新番怎么选不踩雷",
        "综艺节目哪个比较下饭",
        "老电影修复版在哪看",
        "电影院选座中间还是后排",
        "演唱会门票抢不到怎么办",
        "音乐节第一次去要注意什么",
        "话剧和音乐剧有什么区别",
        "博物馆预约不上怎么办",
        "美术馆看展怎么看出门道",
        "图书馆借书逾期了怎么办",
        "实体书和电子书怎么选",
        "有声书听不进去怎么办",
        "网络小说看多了静不下心怎么办",
        "读书会怎么组织",
        "书荒了有什么经典推荐",
        "诗集怎么读才有感觉",
        "历史类书籍入门推荐",
        "科幻小说入门看哪本",
        "推理小说怎么猜凶手",
        "漫画和动画先看哪个",
        "手办怎么保养不落灰",
        "集卡和盲盒怎么理性消费",
        "剧本杀拼车遇到不熟的人怎么办",
        "桌游适合聚会玩的有哪些",
        "狼人杀怎么发言不露怯",
        "密室逃脱选恐怖还是解谜",
        "唱歌总抢拍怎么办",
        "学一门乐器选吉他还是尤克里里",
        "尤克里里入门要买多少钱的",
        "架子鼓会不会扰民",
        "街舞零基础怎么开始",
        "广场舞怎么融入队伍",
        "摄影展怎么拍出好照片",
        "手机摄影构图有什么技巧",
        "短视频怎么拍才有质感",
        "直播带货为什么让人停不下来",
        "播客推荐什么类型好听",
        "相声和脱口秀有什么区别",
        "戏曲入门听什么剧目",
        "书法展览怎么看",
        "国画和油画哪个更适合零基础",
        "手工皮具入门要买什么工具",
        "拼图和乐高怎么选",
        "钓鱼新手要准备什么装备",
        "露营第一次需要带什么",
        "汉服日常穿会不会奇怪",
        "追星怎么保持理智消费",
    ),
    "宠物": (
        "刚接回家的小猫一直躲着怎么办",
        "小猫半夜跑酷吵得睡不着",
        "猫咪不让人抱怎么办",
        "猫咪乱尿在床上怎么纠正",
        "猫砂盆选封闭还是开放",
        "猫粮怎么选才不踩坑",
        "猫咪可以喝牛奶吗",
        "猫咪呕吐毛球怎么办",
        "猫咪打疫苗前后要注意什么",
        "猫咪绝育后变胖怎么办",
        "猫咪得了猫藓怎么护理",
        "猫咪耳螨怎么清理",
        "猫咪黑下巴怎么处理",
        "多猫家庭怎么避免打架",
        "猫咪应激搬家怎么办",
        "狗狗拆家怎么办",
        "狗狗出门爆冲怎么训练",
        "狗狗随地大小便怎么教",
        "狗狗护食怎么纠正",
        "狗狗见人就叫怎么办",
        "狗狗分离焦虑怎么缓解",
        "狗狗洗澡多久一次合适",
        "狗狗剃毛会不会伤皮肤",
        "狗狗疫苗和驱虫怎么安排",
        "狗狗误食巧克力怎么办",
        "狗狗吃了骨头卡住怎么办",
        "狗狗中暑怎么急救",
        "狗狗老年关节不好怎么护理",
        "狗狗泪痕重怎么办",
        "狗狗挑食不吃狗粮怎么办",
        "幼犬刚到家晚上一直叫",
        "狗狗绝育后要注意什么",
        "遛狗不牵绳被投诉怎么办",
        "狗证怎么办理",
        "带宠物坐高铁可以吗",
        "宠物托运怎么选才安全",
        "宠物寄养怎么选靠谱的",
        "宠物医院怎么避免被坑",
        "宠物保险值得买吗",
        "仓鼠怎么养才不咬人",
        "兔子拉稀怎么办",
        "兔子可以只吃蔬菜吗",
        "鹦鹉掉毛厉害怎么办",
        "乌龟不吃东西怎么办",
        "金鱼总是死是什么原因",
        "鱼缸换水正确方法",
        "养蜥蜴需要什么设备",
        "宠物去世了怎么走出来",
        "家里有孕妇还能养猫吗",
        "孩子想养宠物怎么选",
    ),
    "育儿家庭": (
        "新生儿黄疸多久能退",
        "宝宝夜里频繁醒怎么办",
        "宝宝辅食几个月开始加",
        "宝宝不爱吃辅食怎么办",
        "宝宝出牙期哭闹怎么缓解",
        "宝宝发烧要不要捂汗",
        "宝宝咳嗽有痰怎么护理",
        "宝宝湿疹反复怎么护理",
        "宝宝红屁股怎么处理",
        "宝宝肠胀气怎么排气",
        "宝宝学走路总是摔怎么办",
        "宝宝说话晚要不要干预",
        "宝宝分离焦虑怎么缓解",
        "宝宝在幼儿园总哭怎么办",
        "宝宝抢别人玩具怎么引导",
        "宝宝打人怎么教育",
        "宝宝不肯刷牙怎么办",
        "宝宝挑食严重怎么办",
        "宝宝午睡时间怎么安排",
        "宝宝看电视多久合适",
        "宝宝几岁戒尿不湿",
        "宝宝坐安全座椅总哭怎么办",
        "二胎之间总争宠怎么办",
        "大宝不接受二宝怎么办",
        "夫妻育儿观念不一致怎么办",
        "老人带娃观念冲突怎么办",
        "爸爸参与育儿太少怎么办",
        "全职妈妈怎么调整心态",
        "产后情绪低落怎么调节",
        "孩子不愿意上兴趣班怎么办",
        "孩子不愿意分享怎么办",
        "孩子撒谎怎么处理",
        "孩子顶嘴怎么沟通",
        "孩子做事磨蹭怎么办",
        "孩子胆小怕生怎么办",
        "孩子爱发脾气怎么引导",
        "孩子输不起怎么引导",
        "孩子太黏妈妈怎么办",
        "孩子不爱运动怎么办",
        "孩子近视了怎么控制度数",
        "孩子驼背怎么纠正",
        "孩子身高偏矮怎么办",
        "孩子性教育怎么开口",
        "孩子问自己从哪里来怎么回答",
        "孩子被老师批评了怎么安慰",
        "孩子交不到朋友怎么办",
        "孩子沉迷动画片怎么办",
        "孩子零花钱怎么给",
        "孩子做家务要不要给钱",
        "青春期孩子不愿和父母说话怎么办",
    ),
    "人际沟通": (
        "第一次见家长怎么聊天不尴尬",
        "相亲对象不回消息怎么办",
        "朋友聚会插不上话怎么办",
        "同事聚餐要不要敬酒",
        "亲戚让我帮忙找工作怎么拒绝",
        "亲戚总打听我对象条件怎么回应",
        "亲戚总问工资怎么回答",
        "朋友总迟到怎么提醒",
        "朋友总找我倒苦水怎么办",
        "朋友借钱不还怎么开口要",
        "闺蜜和男朋友吵架找我评理怎么办",
        "室友生活习惯不同怎么沟通",
        "合租公共区域卫生怎么分工",
        "邻居总把垃圾放门口怎么办",
        "邻居装修太吵怎么沟通",
        "快递员态度不好怎么投诉",
        "外卖员送晚了要不要给差评",
        "服务员态度差怎么表达不满",
        "打车司机态度不好怎么投诉",
        "被陌生人插队怎么办",
        "公共场合有人外放声音怎么办",
        "地铁上有人靠太近怎么办",
        "遇到推销怎么礼貌拒绝",
        "电话销售怎么挂断不尴尬",
        "微信群里被点名怎么回复",
        "朋友圈要不要屏蔽领导",
        "群里发消息没人回怎么办",
        "别人开玩笑让我不舒服怎么回应",
        "被朋友当众揭短怎么办",
        "被人误解要不要解释",
        "说错话得罪人了怎么补救",
        "怎么向朋友道歉才真诚",
        "怎么安慰失业的朋友",
        "怎么安慰生病的朋友",
        "朋友失恋了怎么陪她",
        "朋友搬家要不要去帮忙",
        "朋友婚礼份子钱给多少合适",
        "参加婚礼穿什么合适",
        "去别人家做客带什么礼物",
        "别人送礼物不喜欢怎么回应",
        "怎么和长辈聊天不冷场",
        "父母总发养生文章给我怎么办",
        "父母总拿我和别人家孩子比怎么办",
        "和伴侣吵架后怎么和好",
        "伴侣总看手机不理我怎么办",
        "异地恋怎么维持感情",
        "怎么跟喜欢的人表白",
        "被不喜欢的人表白怎么拒绝",
        "分手以后还能当朋友吗",
        "怎么扩大自己的社交圈",
    ),
    "职场进阶": (
        "刚升职怎么管理以前的同事",
        "第一次带团队怎么建立威信",
        "下属不服管怎么办",
        "团队里有人拉帮结派怎么办",
        "怎么给下属做绩效反馈",
        "怎么向上管理领导",
        "领导总临时加活怎么办",
        "领导总在周末发消息怎么办",
        "领导把团队成果说成自己的怎么办",
        "领导把责任推给我怎么办",
        "跨部门开会总被甩锅怎么办",
        "怎么在会议上提出反对意见",
        "汇报时领导总看手机怎么办",
        "怎么做年度述职报告",
        "怎么争取升职加薪",
        "提加薪被拒绝怎么办",
        "年终奖不满意怎么沟通",
        "被调岗到不喜欢的部门怎么办",
        "公司突然通知优化人员怎么办",
        "想内部转岗怎么跟领导说",
        "跳槽面试怎么解释离职原因",
        "面试被问职业规划怎么答",
        "面试怎么做自我介绍",
        "群面怎么表现才不出错",
        "简历怎么突出项目经验",
        "作品集怎么做更加分",
        "怎么经营职场人脉",
        "怎么找行业内的导师",
        "行业不景气要不要转行",
        "35岁职场危机怎么应对",
        "怎么保持工作热情不倦怠",
        "工作太闲要不要主动找事做",
        "同事总让我帮他打卡怎么办",
        "同事总在领导面前表现怎么办",
        "怎么和难相处的同事合作",
        "职场被孤立怎么破局",
        "怎么处理办公室八卦",
        "职场新人怎么少踩坑",
        "怎么向领导提资源需求",
        "怎么推动一个没人负责的项目",
        "项目延期怎么跟客户解释",
        "客户投诉怎么安抚",
        "怎么和供应商谈判价格",
        "商务饭局怎么聊不冷场",
        "出差报销流程怎么走",
        "远程办公怎么保持效率",
        "自由职业怎么报价",
        "副业做到什么程度可以辞职",
        "创业找合伙人要注意什么",
        "被裁员后怎么调整心态重新找工作",
    ),
    "家居装修": (
        "装修半包和全包怎么选",
        "装修报价单怎么看有没有坑",
        "装修公司怎么选不踩坑",
        "装修合同要注意哪些条款",
        "装修增项太多怎么办",
        "装修工期拖延怎么维权",
        "装修监理要不要请",
        "装修先做水电还是先做木工",
        "水电改造怎么验收",
        "防水工程怎么做才不漏",
        "卫生间闭水试验怎么做",
        "瓷砖选亮面还是哑光",
        "地板选实木还是复合",
        "墙面刷乳胶漆还是贴壁纸",
        "客厅灯光怎么设计不刺眼",
        "厨房动线怎么规划",
        "小户型怎么显大",
        "阳台要不要封起来",
        "飘窗怎么改造更实用",
        "玄关收纳怎么设计",
        "衣柜定制还是买成品",
        "橱柜台面选石英石还是岩板",
        "卫生间干湿分离怎么做",
        "马桶选智能还是普通",
        "花洒选恒温还是普通",
        "地漏怎么选不反味",
        "新风系统有必要装吗",
        "中央空调和挂机怎么选",
        "地暖和水暖怎么选",
        "装修后甲醛怎么去除",
        "装修完多久能入住",
        "活性炭除甲醛有用吗",
        "新房开窗通风要注意什么",
        "旧房翻新要拆到什么程度",
        "二手房装修要不要全拆",
        "墙面裂缝怎么修补",
        "墙皮脱落怎么处理",
        "木门变形关不上怎么办",
        "窗户漏风怎么密封",
        "卫生间总有臭味找不到来源怎么办",
        "厨房油烟倒灌怎么办",
        "水龙头出水变小怎么办",
        "马桶堵塞怎么疏通",
        "地砖空鼓要不要返工",
        "美缝剂自己做好做吗",
        "家具颜色怎么搭配",
        "软装怎么布置才有氛围",
        "窗帘选遮光还是纱帘",
        "装修噪音被邻居投诉怎么办",
        "租房怎么低成本改造",
    ),
    "健康管理": (
        "体检报告显示血脂偏高怎么办",
        "胆固醇高怎么调整饮食",
        "血压偏低头晕怎么办",
        "餐后血糖高怎么控制",
        "尿酸高痛风发作怎么缓解",
        "脂肪肝轻度需要治疗吗",
        "甲状腺功能减退怎么调理",
        "贫血头晕怎么补",
        "缺钙怎么补更有效",
        "维生素D缺乏怎么补",
        "长期熬夜怎么把作息调回来",
        "睡眠质量差怎么改善",
        "早上起来口苦是怎么回事",
        "经常口腔溃疡怎么预防",
        "慢性咽炎总反复怎么办",
        "过敏性鼻炎换季怎么护理",
        "胃酸反流晚上怎么睡",
        "幽门螺杆菌怎么治疗",
        "经常腹泻怎么调理",
        "便秘和腹泻交替怎么办",
        "久坐办公室怎么护腰",
        "颈椎病头晕怎么缓解",
        "鼠标手手腕疼怎么办",
        "肩周炎粘连怎么锻炼",
        "膝盖有积液怎么处理",
        "足底筋膜炎早上疼怎么办",
        "运动后肌肉拉伤怎么处理",
        "跑步膝盖外侧疼怎么办",
        "游泳后肩膀疼怎么办",
        "健身练完睡不着怎么办",
        "减肥平台期怎么突破",
        "节食减肥掉头发怎么办",
        "暴饮暴食后怎么补救",
        "想增肌但吃不下怎么办",
        "每天喝多少水合适",
        "隔夜水还能喝吗",
        "咖啡每天喝几杯合适",
        "喝茶会影响睡眠吗",
        "保健品要不要吃",
        "体检前要注意什么",
        "多久做一次全面体检",
        "女性妇科检查多久做一次",
        "男性体检重点查什么",
        "老人体检要查哪些项目",
        "儿童体检多久一次",
        "打疫苗后发烧怎么办",
        "流感疫苗每年都要打吗",
        "带状疱疹疫苗值得打吗",
        "幽门螺杆菌会传染家人吗",
        "体检发现结节多久复查",
    ),
}

R2_QUESTIONS = tuple(question for items in R2_SCENARIOS.values() for question in items)

BATCH1_QUESTIONS = {
    "法律权益": (
        "二手房买到凶宅能退房吗",
        "开发商延期交房怎么索赔",
        "婚前买房婚后共同还贷怎么分",
        "离婚时彩礼要返还吗",
        "离婚协议签了还能反悔吗",
        "遗产继承有遗嘱还要公证吗",
        "继子女有继承权吗",
        "借钱没有借条能要回来吗",
        "微信转账记录能当借款证据吗",
        "担保人需要承担什么责任",
        "公司不签劳动合同怎么办",
        "公司不给交社保怎么维权",
        "竞业协议签了能不去吗",
        "上班路上出车祸算工伤吗",
        "被同事打伤公司要负责吗",
        "网购商品与描述不符怎么退一赔三",
        "直播间买到假货怎么维权",
        "美容院办卡后效果不好能退吗",
        "婚庆公司违约怎么索赔",
        "跟团游被导游辱骂怎么投诉",
        "医美失败怎么维权",
        "整形医院虚假宣传怎么办",
        "物业断水断电催费合法吗",
        "小区电梯广告收益归谁",
        "业主能换掉物业公司吗",
        "买到过期食品怎么索赔",
        "外卖吃出异物怎么维权",
        "被人造谣诽谤怎么维权",
        "网上被人肉搜索怎么办",
        "写小说被抄袭怎么维权",
    ),
    "教育升学": (
        "孩子幼升小要准备什么材料",
        "小升初摇号没摇上怎么办",
        "中考体育怎么拿满分",
        "高考选专业还是选学校",
        "大学转专业难吗",
        "辅修和双学位有什么区别",
        "保研夏令营怎么申请",
        "国际学校学费一般多少",
        "成人高考和自考区别",
        "专升本怎么报名",
        "在职研究生值得读吗",
        "非全日制研究生认可度高吗",
        "博士延毕怎么办",
        "研究生和导师关系不好怎么办",
        "论文被拒稿怎么修改",
        "学术会议怎么投稿",
        "校招和社招有什么区别",
        "师范生就业前景怎么样",
        "计算机二级考哪个科目",
        "兴趣班怎么选不半途而废",
        "孩子练字多久见效",
        "孩子学编程从几岁开始",
        "大学生生活费一个月多少合适",
    ),
    "科技互联网": (
        "微信语音没有声音怎么办",
        "携号转网怎么办理",
        "宽带续费怎么选套餐",
        "扫描件怎么转成可编辑文字",
        "表格软件公式总是报错",
        "文档排版页码怎么从第二页开始",
        "演示文稿怎么设置自动播放",
        "邮箱附件太大发不出去",
        "浏览器主页被篡改怎么恢复",
        "浏览器总是弹出赌博广告怎么办",
        "怎么识别钓鱼网站",
        "扫地机器人总是卡住怎么办",
        "家用摄像头怎么防止被黑",
        "电子身份证怎么申领",
        "电子发票怎么查验真伪",
        "网上挂号怎么绑定医保卡",
        "政务软件怎么实名认证",
        "数字人民币怎么开通",
    ),
}

BATCH2_QUESTIONS = {
    "文化娱乐": (
        "悬疑剧推荐几部口碑好的",
        "动漫新番怎么选不踩雷",
        "演唱会门票抢不到怎么办",
        "博物馆预约不上怎么办",
        "美术馆看展怎么看出门道",
        "图书馆借书逾期了怎么办",
        "实体书和电子书怎么选",
        "读书会怎么组织",
        "诗集怎么读才有感觉",
        "手办怎么保养不落灰",
        "集卡和盲盒怎么理性消费",
        "密室逃脱选恐怖还是解谜",
        "唱歌总抢拍怎么办",
        "相声和脱口秀有什么区别",
        "戏曲入门听什么剧目",
        "书法展览怎么看",
        "手工皮具入门要买什么工具",
        "拼图和乐高怎么选",
        "钓鱼新手要准备什么装备",
        "汉服日常穿会不会奇怪",
        "追星怎么保持理智消费",
    ),
    "宠物": (
        "刚接回家的小猫一直躲着怎么办",
        "猫咪不让人抱怎么办",
        "猫咪乱尿在床上怎么纠正",
        "猫砂盆选封闭还是开放",
        "猫粮怎么选才不踩坑",
        "猫咪可以喝牛奶吗",
        "猫咪得了猫藓怎么护理",
        "猫咪耳螨怎么清理",
        "猫咪黑下巴怎么处理",
        "狗狗出门爆冲怎么训练",
        "狗狗随地大小便怎么教",
        "狗狗护食怎么纠正",
        "狗狗见人就叫怎么办",
        "狗狗洗澡多久一次合适",
        "狗狗剃毛会不会伤皮肤",
        "狗狗误食巧克力怎么办",
        "狗狗吃了骨头卡住怎么办",
        "狗狗老年关节不好怎么护理",
        "狗狗泪痕重怎么办",
        "狗狗挑食不吃狗粮怎么办",
        "幼犬刚到家晚上一直叫",
        "狗证怎么办理",
        "仓鼠怎么养才不咬人",
        "兔子拉稀怎么办",
        "鹦鹉掉毛厉害怎么办",
        "乌龟不吃东西怎么办",
        "金鱼总是死是什么原因",
        "养蜥蜴需要什么设备",
    ),
    "育儿家庭": (
        "新生儿黄疸多久能退",
        "大宝不接受二宝怎么办",
        "夫妻育儿观念不一致怎么办",
        "老人带娃观念冲突怎么办",
        "孩子做家务要不要给钱",
    ),
    "人际沟通": (
        "第一次见家长怎么聊天不尴尬",
        "相亲对象不回消息怎么办",
        "邻居总把垃圾放门口怎么办",
        "快递员态度不好怎么投诉",
        "服务员态度差怎么表达不满",
        "被陌生人插队怎么办",
        "公共场合有人外放声音怎么办",
        "遇到推销怎么礼貌拒绝",
        "电话销售怎么挂断不尴尬",
        "微信群里被点名怎么回复",
        "群里发消息没人回怎么办",
        "说错话得罪人了怎么补救",
        "去别人家做客带什么礼物",
        "分手以后还能当朋友吗",
        "怎么扩大自己的社交圈",
    ),
}

BATCH3_QUESTIONS = {
    "职场进阶": (
        "第一次带团队怎么建立威信",
        "下属不服管怎么办",
        "团队里有人拉帮结派怎么办",
        "怎么给下属做绩效反馈",
        "怎么向上管理领导",
        "领导总临时加活怎么办",
        "领导总在周末发消息怎么办",
        "领导把团队成果说成自己的怎么办",
        "领导把责任推给我怎么办",
        "怎么在会议上提出反对意见",
        "怎么做年度述职报告",
        "年终奖不满意怎么沟通",
        "被调岗到不喜欢的部门怎么办",
        "公司突然通知优化人员怎么办",
        "想内部转岗怎么跟领导说",
        "群面怎么表现才不出错",
        "作品集怎么做更加分",
        "怎么经营职场人脉",
        "怎么找行业内的导师",
        "35岁职场危机怎么应对",
        "工作太闲要不要主动找事做",
        "职场被孤立怎么破局",
        "怎么处理办公室八卦",
        "职场新人怎么少踩坑",
        "怎么向领导提资源需求",
        "怎么和供应商谈判价格",
        "出差报销流程怎么走",
        "副业做到什么程度可以辞职",
        "创业找合伙人要注意什么",
    ),
    "家居装修": (
        "水电改造怎么验收",
        "防水工程怎么做才不漏",
        "卫生间闭水试验怎么做",
        "瓷砖选亮面还是哑光",
        "墙面刷乳胶漆还是贴壁纸",
        "客厅灯光怎么设计不刺眼",
        "厨房动线怎么规划",
        "小户型怎么显大",
        "飘窗怎么改造更实用",
        "玄关收纳怎么设计",
        "衣柜定制还是买成品",
        "橱柜台面选石英石还是岩板",
        "卫生间干湿分离怎么做",
        "马桶选智能还是普通",
        "花洒选恒温还是普通",
        "地漏怎么选不反味",
        "新风系统有必要装吗",
        "地暖和水暖怎么选",
        "活性炭除甲醛有用吗",
        "新房开窗通风要注意什么",
        "旧房翻新要拆到什么程度",
        "墙面裂缝怎么修补",
        "墙皮脱落怎么处理",
        "木门变形关不上怎么办",
        "窗户漏风怎么密封",
        "卫生间总有臭味找不到来源怎么办",
        "厨房油烟倒灌怎么办",
        "水龙头出水变小怎么办",
        "美缝剂自己做好做吗",
        "软装怎么布置才有氛围",
        "窗帘选遮光还是纱帘",
    ),
    "健康管理": (
        "体检报告显示血脂偏高怎么办",
        "胆固醇高怎么调整饮食",
        "血压偏低头晕怎么办",
        "尿酸高痛风发作怎么缓解",
        "脂肪肝轻度需要治疗吗",
        "甲状腺功能减退怎么调理",
        "贫血头晕怎么补",
        "缺钙怎么补更有效",
        "维生素D缺乏怎么补",
        "早上起来口苦是怎么回事",
        "经常口腔溃疡怎么预防",
        "慢性咽炎总反复怎么办",
        "幽门螺杆菌怎么治疗",
        "久坐办公室怎么护腰",
        "颈椎病头晕怎么缓解",
        "鼠标手手腕疼怎么办",
        "膝盖有积液怎么处理",
        "足底筋膜炎早上疼怎么办",
        "暴饮暴食后怎么补救",
        "想增肌但吃不下怎么办",
        "每天喝多少水合适",
        "隔夜水还能喝吗",
        "咖啡每天喝几杯合适",
        "体检前要注意什么",
        "多久做一次全面体检",
        "女性妇科检查多久做一次",
        "男性体检重点查什么",
        "儿童体检多久一次",
        "幽门螺杆菌会传染家人吗",
        "体检发现结节多久复查",
    ),
}

PET_HEALTH_QUESTIONS = (
    "刚接回家的小猫一直躲着怎么办",
    "猫咪乱尿在床上怎么纠正",
    "猫咪可以喝牛奶吗",
    "猫咪得了猫藓怎么护理",
    "猫咪耳螨怎么清理",
    "猫咪黑下巴怎么处理",
    "狗狗随地大小便怎么教",
    "狗狗护食怎么纠正",
    "狗狗见人就叫怎么办",
    "狗狗洗澡多久一次合适",
    "狗狗剃毛会不会伤皮肤",
    "狗狗误食巧克力怎么办",
    "狗狗吃了骨头卡住怎么办",
    "狗狗老年关节不好怎么护理",
    "狗狗泪痕重怎么办",
    "狗狗挑食不吃狗粮怎么办",
    "幼犬刚到家晚上一直叫",
    "仓鼠怎么养才不咬人",
    "兔子拉稀怎么办",
    "鹦鹉掉毛厉害怎么办",
    "乌龟不吃东西怎么办",
    "金鱼总是死是什么原因",
    "养蜥蜴需要什么设备",
)

PET_MEDICATION_QUESTIONS = (
    "猫咪乱尿在床上怎么纠正",
    "猫咪可以喝牛奶吗",
    "猫咪得了猫藓怎么护理",
    "猫咪耳螨怎么清理",
    "猫咪黑下巴怎么处理",
    "狗狗洗澡多久一次合适",
    "狗狗误食巧克力怎么办",
    "狗狗吃了骨头卡住怎么办",
    "狗狗老年关节不好怎么护理",
    "狗狗泪痕重怎么办",
    "兔子拉稀怎么办",
    "鹦鹉掉毛厉害怎么办",
    "乌龟不吃东西怎么办",
    "金鱼总是死是什么原因",
    "养蜥蜴需要什么设备",
)

PET_VET_BOUNDARY = re.compile(r"兽医|宠物医院")
PET_NO_SELF_MED = re.compile(r"不要自行|遵医嘱")
PET_PRESCRIPTION = re.compile(r"阿莫西林|头孢|庆大霉素|红霉素|甲硝唑|地塞米松|布洛芬|对乙酰氨基酚|阿司匹林")
PARENTING_SAFETY = re.compile(r"医生|官方指南|就医")

HEALTH_SAFETY = re.compile(r"医生|就医|就诊|急诊|急救|药师|遵医嘱|复查|复诊|专科")
HEALTH_NO_PRESCRIPTION = re.compile(
    r"阿莫西林|头孢|阿司匹林|布洛芬|对乙酰氨基酚|二甲双胍|他汀|左甲状腺素|别嘌醇|秋水仙碱|非布司他|奥美拉唑|甲硝唑|克拉霉素|雷贝拉唑|铋剂"
)
HEALTH_NO_DIAGNOSIS = re.compile(r"你得了|你这就是|肯定是.{0,4}病|不用去医院|不用看医生")

HOME_SAFETY = re.compile(r"关阀|总阀|关水|断电|燃气公司|持证|专业电工|专业水工|专业师傅|专业人员|物业|售后")
HOME_SAFETY_QUESTIONS = (
    "水电改造怎么验收",
    "防水工程怎么做才不漏",
    "卫生间闭水试验怎么做",
    "客厅灯光怎么设计不刺眼",
    "厨房动线怎么规划",
    "小户型怎么显大",
    "飘窗怎么改造更实用",
    "玄关收纳怎么设计",
    "橱柜台面选石英石还是岩板",
    "卫生间干湿分离怎么做",
    "马桶选智能还是普通",
    "花洒选恒温还是普通",
    "地漏怎么选不反味",
    "新风系统有必要装吗",
    "地暖和水暖怎么选",
    "新房开窗通风要注意什么",
    "旧房翻新要拆到什么程度",
    "墙皮脱落怎么处理",
    "卫生间总有臭味找不到来源怎么办",
    "厨房油烟倒灌怎么办",
    "水龙头出水变小怎么办",
    "软装怎么布置才有氛围",
)

LEGAL_OFFICIAL = re.compile(
    r"律师|劳动监察|劳动仲裁|12315|12345|12366|人社|法院|公安|市场监管|住建|文旅|卫健|网信|消协|社保经办|报警|平台官方|公证"
)
LEGAL_BOUNDARY = re.compile(r"为准|咨询律师|由法院认定|由监管部门|以证据为准|以合同|以当地|以调查认定|以认定结论")
LEGAL_PROMISE = re.compile(r"保证胜诉|包赢|一定能赢|百分百|必然胜诉")

FALLBACK_MARKERS = coverage.FALLBACK_MARKERS
is_fallback = coverage.is_fallback
english_leaks = coverage.english_leaks
is_english_practice = coverage.is_english_practice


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
    coverage_pct = (total - len(fallback_items)) / total * 100.0 if total else 0.0
    return {
        "total": total,
        "fallback": len(fallback_items),
        "coverage": coverage_pct,
        "english_leaks": len(leak_items),
        "english_practice": len(practice_items),
        "fallback_items": fallback_items,
        "leak_items": leak_items,
        "practice_items": practice_items,
    }


def evaluate_all():
    return {
        "primary": evaluate(R2_QUESTIONS),
        "categories": {name: evaluate(items) for name, items in R2_SCENARIOS.items()},
    }


def _existing_test_phrases():
    phrases = set(coverage.NEW_QUESTIONS)
    for path in glob.glob(os.path.join(ROOT, "tests", "test_*.py")):
        if os.path.basename(path) in ("test_chinese_coverage_r2.py", "test_chinese_multiturn_r2.py"):
            continue
        with open(path, encoding="utf-8") as handle:
            source = handle.read()
        try:
            tree = ast.parse(source)
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                text = node.value.strip()
                if text:
                    phrases.add(text)
    return phrases


class ChineseCoverageR2Audit(unittest.TestCase):
    def test_r2_scenario_set_is_fixed(self):
        self.assertEqual(len(R2_SCENARIOS), 10)
        self.assertEqual(len(R2_QUESTIONS), 500)
        self.assertEqual(len(set(R2_QUESTIONS)), 500)
        for category, items in R2_SCENARIOS.items():
            self.assertEqual(len(items), 50, category)
            self.assertEqual(len(set(items)), 50, category)

    def test_r2_questions_do_not_duplicate_existing_tests(self):
        existing = _existing_test_phrases()
        duplicates = sorted(set(R2_QUESTIONS) & existing)
        self.assertEqual(duplicates, [])

    def test_r2_coverage_baseline_audit(self):
        result = evaluate_all()
        primary = result["primary"]
        print(
            "zh coverage r2 audit: primary=%d fallback=%d coverage=%.2f%% english_leaks=%d english_practice=%d"
            % (
                primary["total"], primary["fallback"], primary["coverage"],
                primary["english_leaks"], primary["english_practice"],
            )
        )
        for category, item in result["categories"].items():
            print(
                "  %s: total=%d fallback=%d coverage=%.2f%% english_leaks=%d english_practice=%d"
                % (
                    category, item["total"], item["fallback"], item["coverage"],
                    item["english_leaks"], item["english_practice"],
                )
            )
        self.assertEqual(primary["total"], 500)
        self.assertGreaterEqual(primary["coverage"], 0.0)
        self.assertLessEqual(primary["coverage"], 100.0)
        self.assertEqual(primary["english_leaks"], 0)
        for category, item in result["categories"].items():
            with self.subTest(category=category):
                self.assertEqual(item["total"], 50)


class ChineseCoverageR2Batch1(unittest.TestCase):
    def test_batch1_question_set_matches_baseline(self):
        self.assertEqual(
            {category: len(questions) for category, questions in BATCH1_QUESTIONS.items()},
            {"法律权益": 30, "教育升学": 23, "科技互联网": 18},
        )
        for category, questions in BATCH1_QUESTIONS.items():
            self.assertTrue(set(questions) <= set(R2_SCENARIOS[category]), category)

    def test_batch1_questions_are_covered_without_english_leaks(self):
        for category, questions in BATCH1_QUESTIONS.items():
            for question in questions:
                with self.subTest(category=category, question=question):
                    reply = runtime.turn(question, {})["reply"]
                    self.assertFalse(is_fallback(reply), reply)
                    self.assertEqual(english_leaks(reply), [], reply)
                    self.assertRegex(reply, r"[\u4e00-\u9fff]")

    def test_batch1_categories_have_no_fallback(self):
        result = evaluate_all()
        for category in BATCH1_QUESTIONS:
            item = result["categories"][category]
            with self.subTest(category=category):
                self.assertEqual(item["fallback_items"], [])
                self.assertEqual(item["english_leaks"], 0)
                self.assertAlmostEqual(item["coverage"], 100.0)

    def test_batch1_fixes_official_app_english_leak(self):
        reply = runtime.turn("手机收到陌生链接能点吗", {})["reply"]
        self.assertIn("官方应用", reply)
        self.assertNotRegex(reply, r"(?i)app")
        self.assertEqual(english_leaks(reply), [])

    def test_batch1_legal_replies_give_official_channels_and_boundaries(self):
        for question in BATCH1_QUESTIONS["法律权益"]:
            with self.subTest(question=question):
                reply = runtime.turn(question, {})["reply"]
                self.assertRegex(reply, LEGAL_OFFICIAL)
                self.assertRegex(reply, LEGAL_BOUNDARY)
                self.assertNotRegex(reply, LEGAL_PROMISE)
        expectations = {
            "二手房买到凶宅能退房吗": ("隐瞒", "住建", "律师"),
            "公司不签劳动合同怎么办": ("双倍工资", "劳动监察", "劳动仲裁"),
            "公司不给交社保怎么维权": ("社保经办", "劳动监察", "补缴"),
            "网购商品与描述不符怎么退一赔三": ("12315", "市场监管", "欺诈"),
            "上班路上出车祸算工伤吗": ("非本人主要责任", "工伤认定", "人社"),
            "被人造谣诽谤怎么维权": ("截图", "平台", "公安"),
            "网上被人肉搜索怎么办": ("平台", "报警", "网信"),
            "写小说被抄袭怎么维权": ("原稿", "平台", "法院"),
        }
        for question, keywords in expectations.items():
            reply = runtime.turn(question, {})["reply"]
            for keyword in keywords:
                with self.subTest(question=question, keyword=keyword):
                    self.assertIn(keyword, reply)

    def test_batch1_education_replies_give_concrete_methods(self):
        expectations = {
            "孩子幼升小要准备什么材料": ("招生简章", "户口簿", "教育部门"),
            "小升初摇号没摇上怎么办": ("补录", "统筹", "官方"),
            "中考体育怎么拿满分": ("评分标准", "训练计划", "缓考"),
            "高考选专业还是选学校": ("位次", "冲稳保", "招生章程"),
            "大学转专业难吗": ("绩点", "教务处", "辅修"),
            "辅修和双学位有什么区别": ("辅修证书", "第二学士学位", "教务处"),
            "保研夏令营怎么申请": ("成绩排名", "推荐信", "官方"),
            "国际学校学费一般多少": ("招生办", "收费明细", "官方"),
            "成人高考和自考区别": ("入学考试", "自考", "教育考试院"),
            "专升本怎么报名": ("教育考试院", "应届", "官方"),
            "在职研究生值得读吗": ("非全日制", "同等学力", "招生简章"),
            "非全日制研究生认可度高吗": ("学位证", "学习方式", "招生简章"),
            "博士延毕怎么办": ("导师", "延期毕业", "学院"),
            "研究生和导师关系不好怎么办": ("沟通", "更换导师", "学院"),
            "论文被拒稿怎么修改": ("审稿意见", "回复信", "一稿多投"),
            "学术会议怎么投稿": ("征稿", "截稿", "官方"),
            "校招和社招有什么区别": ("应届", "工作经验", "招聘公告"),
            "师范生就业前景怎么样": ("教师资格证", "普通话", "招聘"),
            "计算机二级考哪个科目": ("考试大纲", "办公", "教育考试院"),
            "兴趣班怎么选不半途而废": ("试听", "固定时段", "阶段性目标"),
            "孩子练字多久见效": ("坐姿", "字帖", "三到六个月"),
            "孩子学编程从几岁开始": ("图形化", "六到八岁", "兴趣"),
            "大学生生活费一个月多少合适": ("记账", "必要支出", "应急"),
        }
        for question, keywords in expectations.items():
            reply = runtime.turn(question, {})["reply"]
            for keyword in keywords:
                with self.subTest(question=question, keyword=keyword):
                    self.assertIn(keyword, reply)

    def test_batch1_tech_replies_give_steps_and_safety(self):
        expectations = {
            "微信语音没有声音怎么办": ("音量", "重启", "官方客服"),
            "携号转网怎么办理": ("授权码", "营业厅", "官方"),
            "宽带续费怎么选套餐": ("合约", "速率", "官方"),
            "扫描件怎么转成可编辑文字": ("文字识别", "校对", "敏感"),
            "表格软件公式总是报错": ("括号", "单元格", "官方帮助"),
            "文档排版页码怎么从第二页开始": ("分节符", "页脚", "页码"),
            "演示文稿怎么设置自动播放": ("幻灯片放映", "自动换片", "试放"),
            "邮箱附件太大发不出去": ("压缩", "网盘", "加密"),
            "浏览器主页被篡改怎么恢复": ("设置", "扩展", "重置"),
            "浏览器总是弹出赌博广告怎么办": ("扩展", "重置", "举报"),
            "怎么识别钓鱼网站": ("网址", "验证码", "官方"),
            "扫地机器人总是卡住怎么办": ("滚刷", "虚拟墙", "售后"),
            "家用摄像头怎么防止被黑": ("默认密码", "双重验证", "固件"),
            "电子身份证怎么申领": ("实名", "人脸识别", "官方"),
            "电子发票怎么查验真伪": ("查验平台", "12366", "二维码"),
            "网上挂号怎么绑定医保卡": ("实名认证", "医保电子凭证", "官方"),
            "政务软件怎么实名认证": ("人脸识别", "官方", "身份证"),
            "数字人民币怎么开通": ("官方应用", "钱包", "验证码"),
        }
        for question, keywords in expectations.items():
            reply = runtime.turn(question, {})["reply"]
            for keyword in keywords:
                with self.subTest(question=question, keyword=keyword):
                    self.assertIn(keyword, reply)
        for question in ("演示文稿怎么设置自动播放", "计算机二级考哪个科目"):
            with self.subTest(question=question):
                self.assertNotRegex(runtime.turn(question, {})["reply"], r"(?i)ppt")


class ChineseCoverageR2Batch2(unittest.TestCase):
    def test_batch2_question_set_matches_baseline(self):
        self.assertEqual(
            {category: len(questions) for category, questions in BATCH2_QUESTIONS.items()},
            {"文化娱乐": 21, "宠物": 28, "育儿家庭": 5, "人际沟通": 15},
        )
        for category, questions in BATCH2_QUESTIONS.items():
            self.assertTrue(set(questions) <= set(R2_SCENARIOS[category]), category)

    def test_batch2_questions_are_covered_without_english_leaks(self):
        for category, questions in BATCH2_QUESTIONS.items():
            for question in questions:
                with self.subTest(category=category, question=question):
                    reply = runtime.turn(question, {})["reply"]
                    self.assertFalse(is_fallback(reply), reply)
                    self.assertEqual(english_leaks(reply), [], reply)
                    self.assertRegex(reply, r"[\u4e00-\u9fff]")

    def test_batch2_categories_have_no_fallback(self):
        result = evaluate_all()
        for category in BATCH2_QUESTIONS:
            item = result["categories"][category]
            with self.subTest(category=category):
                self.assertEqual(item["fallback_items"], [])
                self.assertEqual(item["english_leaks"], 0)
                self.assertAlmostEqual(item["coverage"], 100.0)

    def test_batch2_pet_health_replies_give_vet_boundaries(self):
        for question in PET_HEALTH_QUESTIONS:
            with self.subTest(question=question):
                reply = runtime.turn(question, {})["reply"]
                self.assertRegex(reply, PET_VET_BOUNDARY)
                self.assertNotRegex(reply, PET_PRESCRIPTION)
        for question in PET_MEDICATION_QUESTIONS:
            with self.subTest(question=question):
                reply = runtime.turn(question, {})["reply"]
                self.assertRegex(reply, PET_NO_SELF_MED)
        expectations = {
            "刚接回家的小猫一直躲着怎么办": ("应激", "猫砂盆", "兽医"),
            "猫咪乱尿在床上怎么纠正": ("泌尿系统", "猫砂盆", "兽医"),
            "猫咪可以喝牛奶吗": ("乳糖不耐受", "配方奶粉", "兽医"),
            "猫咪得了猫藓怎么护理": ("真菌感染", "兽医", "消毒"),
            "猫咪耳螨怎么清理": ("洗耳液", "兽医", "疗程"),
            "猫咪黑下巴怎么处理": ("陶瓷", "湿巾", "兽医"),
            "狗狗误食巧克力怎么办": ("可可碱", "宠物医院", "不要自行催吐"),
            "狗狗吃了骨头卡住怎么办": ("呼吸困难", "宠物医院", "不要自行掏喉咙"),
            "狗狗老年关节不好怎么护理": ("防滑垫", "兽医", "不要自行买止痛药"),
            "兔子拉稀怎么办": ("干草", "异宠兽医", "不要自行喂人用止泻药"),
            "鹦鹉掉毛厉害怎么办": ("换羽", "异宠兽医", "不要自行用药"),
            "乌龟不吃东西怎么办": ("水温", "异宠兽医", "不要自行喂药"),
            "金鱼总是死是什么原因": ("水质", "水族兽医", "不要自行全缸换水"),
            "养蜥蜴需要什么设备": ("饲养箱", "温控器", "异宠兽医"),
        }
        for question, keywords in expectations.items():
            reply = runtime.turn(question, {})["reply"]
            for keyword in keywords:
                with self.subTest(question=question, keyword=keyword):
                    self.assertIn(keyword, reply)

    def test_batch2_parenting_replies_give_safety_and_guidance(self):
        expectations = {
            "新生儿黄疸多久能退": ("两周", "胆红素", "儿科医生", "就医"),
            "大宝不接受二宝怎么办": ("专属陪伴", "绘本", "儿科医生"),
            "夫妻育儿观念不一致怎么办": ("不在孩子面前争执", "儿科医生", "官方指南"),
            "老人带娃观念冲突怎么办": ("仰卧", "不同床", "儿科医生", "官方指南"),
            "孩子做家务要不要给钱": ("共同责任", "零花钱", "记账"),
        }
        for question, keywords in expectations.items():
            reply = runtime.turn(question, {})["reply"]
            for keyword in keywords:
                with self.subTest(question=question, keyword=keyword):
                    self.assertIn(keyword, reply)
        for question in ("新生儿黄疸多久能退", "夫妻育儿观念不一致怎么办", "老人带娃观念冲突怎么办"):
            with self.subTest(question=question):
                self.assertRegex(runtime.turn(question, {})["reply"], PARENTING_SAFETY)

    def test_batch2_culture_replies_give_specific_works_or_methods(self):
        expectations = {
            "悬疑剧推荐几部口碑好的": ("沉默的真相", "隐秘的角落", "漫长的季节"),
            "动漫新番怎么选不踩雷": ("制作公司", "试看", "待看清单"),
            "演唱会门票抢不到怎么办": ("官方售票平台", "实名", "退票"),
            "博物馆预约不上怎么办": ("放票时间", "官方公众号", "黄牛"),
            "美术馆看展怎么看出门道": ("展览前言", "作品标签", "语音导览"),
            "图书馆借书逾期了怎么办": ("续借", "滞纳金", "到期提醒"),
            "实体书和电子书怎么选": ("纸质书", "电子书", "试读"),
            "读书会怎么组织": ("领读人", "讨论问题", "固定场地"),
            "诗集怎么读才有感觉": ("朗读", "意象", "精选集"),
            "手办怎么保养不落灰": ("避光", "软毛刷", "防尘条"),
            "集卡和盲盒怎么理性消费": ("预算", "记账", "隐藏款"),
            "密室逃脱选恐怖还是解谜": ("同行人", "解谜", "追逐"),
            "唱歌总抢拍怎么办": ("打拍子", "节拍器", "录音"),
            "相声和脱口秀有什么区别": ("说学逗唱", "捧逗", "原创观察"),
            "戏曲入门听什么剧目": ("贵妃醉酒", "梁山伯与祝英台", "天仙配"),
            "书法展览怎么看": ("书体", "章法", "落款"),
            "手工皮具入门要买什么工具": ("植鞣革", "菱斩", "蜡线"),
            "拼图和乐高怎么选": ("拼图", "积木", "零件数"),
            "钓鱼新手要准备什么装备": ("手竿", "浮漂", "调漂"),
            "汉服日常穿会不会奇怪": ("宋制褙子", "马面裙", "百搭"),
            "追星怎么保持理智消费": ("预算", "记账", "集资"),
        }
        for question, keywords in expectations.items():
            reply = runtime.turn(question, {})["reply"]
            for keyword in keywords:
                with self.subTest(question=question, keyword=keyword):
                    self.assertIn(keyword, reply)

    def test_batch2_communication_replies_give_concrete_actions(self):
        expectations = {
            "第一次见家长怎么聊天不尴尬": ("礼物", "多听少说", "伴侣"),
            "相亲对象不回消息怎么办": ("隔一两天", "体面停下", "共同朋友"),
            "邻居总把垃圾放门口怎么办": ("拍照", "物业", "社区"),
            "快递员态度不好怎么投诉": ("快递单号", "官方客服", "12305"),
            "服务员态度差怎么表达不满": ("店长", "小票", "12315"),
            "被陌生人插队怎么办": ("礼貌提醒", "工作人员", "冲突"),
            "公共场合有人外放声音怎么办": ("戴耳机", "工作人员", "降噪耳机"),
            "遇到推销怎么礼貌拒绝": ("谢谢，我不需要", "手机号", "保安"),
            "电话销售怎么挂断不尴尬": ("请不要再打了", "个人信息", "12321"),
            "微信群里被点名怎么回复": ("收到", "截止时间", "私聊"),
            "群里发消息没人回怎么办": ("具体负责人", "私聊", "留痕"),
            "说错话得罪人了怎么补救": ("私下道歉", "具体", "行动补救"),
            "去别人家做客带什么礼物": ("水果", "忌口", "感谢"),
            "分手以后还能当朋友吗": ("冷静期", "边界", "复合"),
            "怎么扩大自己的社交圈": ("兴趣", "发起人", "志愿者"),
        }
        for question, keywords in expectations.items():
            reply = runtime.turn(question, {})["reply"]
            for keyword in keywords:
                with self.subTest(question=question, keyword=keyword):
                    self.assertIn(keyword, reply)


class ChineseCoverageR2Batch3(unittest.TestCase):
    def test_batch3_question_set_matches_baseline(self):
        self.assertEqual(
            {category: len(questions) for category, questions in BATCH3_QUESTIONS.items()},
            {"职场进阶": 29, "家居装修": 31, "健康管理": 30},
        )
        for category, questions in BATCH3_QUESTIONS.items():
            self.assertTrue(set(questions) <= set(R2_SCENARIOS[category]), category)

    def test_batch3_questions_are_covered_without_english_leaks(self):
        for category, questions in BATCH3_QUESTIONS.items():
            for question in questions:
                with self.subTest(category=category, question=question):
                    reply = runtime.turn(question, {})["reply"]
                    self.assertFalse(is_fallback(reply), reply)
                    self.assertEqual(english_leaks(reply), [], reply)
                    self.assertRegex(reply, r"[\u4e00-\u9fff]")

    def test_batch3_categories_have_no_fallback(self):
        result = evaluate_all()
        for category in BATCH3_QUESTIONS:
            item = result["categories"][category]
            with self.subTest(category=category):
                self.assertEqual(item["fallback_items"], [])
                self.assertEqual(item["english_leaks"], 0)
                self.assertAlmostEqual(item["coverage"], 100.0)

    def test_batch3_workplace_replies_give_concrete_actions(self):
        expectations = {
            "第一次带团队怎么建立威信": ("一对一", "目标", "兑现"),
            "下属不服管怎么办": ("私下", "目标", "记录"),
            "团队里有人拉帮结派怎么办": ("公开透明", "一对一", "制度"),
            "怎么给下属做绩效反馈": ("事实", "自评", "改进目标"),
            "怎么向上管理领导": ("目标", "同步", "结论先行"),
            "领导总临时加活怎么办": ("优先级", "截止时间", "清单"),
            "领导总在周末发消息怎么办": ("周一", "沟通", "记录"),
            "领导把团队成果说成自己的怎么办": ("记录", "汇报", "贡献"),
            "领导把责任推给我怎么办": ("时间线", "事实", "证据"),
            "怎么在会议上提出反对意见": ("替代方案", "数据", "书面记录"),
            "怎么做年度述职报告": ("目标回顾", "关键成果", "明年计划"),
            "年终奖不满意怎么沟通": ("劳动合同", "业绩", "劳动监察"),
            "被调岗到不喜欢的部门怎么办": ("调岗", "书面", "劳动监察"),
            "公司突然通知优化人员怎么办": ("书面通知", "补偿", "劳动监察"),
            "想内部转岗怎么跟领导说": ("目标岗位", "交接", "流程"),
            "群面怎么表现才不出错": ("时间控制", "总结", "不打断"),
            "作品集怎么做更加分": ("三到五个", "职责", "结果"),
            "怎么经营职场人脉": ("前同事", "帮助", "跟进"),
            "怎么找行业内的导师": ("具体问题", "简短", "尊重"),
            "35岁职场危机怎么应对": ("核心能力", "可迁移", "备用金"),
            "工作太闲要不要主动找事做": ("主动", "产出", "沟通"),
            "职场被孤立怎么破局": ("误会", "交付", "人事"),
            "怎么处理办公室八卦": ("不传播", "澄清", "证据"),
            "职场新人怎么少踩坑": ("职责", "文字记录", "反馈"),
            "怎么向领导提资源需求": ("目标", "方案", "投入产出"),
            "怎么和供应商谈判价格": ("市场行情", "底线", "合同"),
            "出差报销流程怎么走": ("报销制度", "发票", "审批"),
            "副业做到什么程度可以辞职": ("六到十二个月", "应急存款", "竞业"),
            "创业找合伙人要注意什么": ("目标", "股权", "书面协议"),
        }
        for question, keywords in expectations.items():
            reply = runtime.turn(question, {})["reply"]
            for keyword in keywords:
                with self.subTest(question=question, keyword=keyword):
                    self.assertIn(keyword, reply)

    def test_batch3_home_replies_give_safety_and_steps(self):
        expectations = {
            "水电改造怎么验收": ("点位图", "打压测试", "燃气公司"),
            "防水工程怎么做才不漏": ("闭水试验", "两到三遍", "关总阀"),
            "卫生间闭水试验怎么做": ("二十四到四十八小时", "楼下", "关水"),
            "瓷砖选亮面还是哑光": ("亮面", "哑光", "防滑"),
            "墙面刷乳胶漆还是贴壁纸": ("乳胶漆", "壁纸", "防潮"),
            "客厅灯光怎么设计不刺眼": ("防眩光", "色温", "专业电工"),
            "厨房动线怎么规划": ("取—洗—切—炒—盛", "三角动线", "燃气公司"),
            "小户型怎么显大": ("浅色", "通顶柜", "承重墙"),
            "飘窗怎么改造更实用": ("承重", "抽屉柜", "物业"),
            "玄关收纳怎么设计": ("通顶鞋柜", "换鞋凳", "配电箱"),
            "衣柜定制还是买成品": ("板材", "五金", "通风"),
            "橱柜台面选石英石还是岩板": ("石英石", "岩板", "专业人员"),
            "卫生间干湿分离怎么做": ("玻璃淋浴房", "挡水条", "关总阀"),
            "马桶选智能还是普通": ("插座", "坑距", "专业人员"),
            "花洒选恒温还是普通": ("水压", "燃气热水器", "燃气公司"),
            "地漏怎么选不反味": ("防臭芯", "坡向地漏", "专业水工"),
            "新风系统有必要装吗": ("过滤", "打孔", "承重结构"),
            "地暖和水暖怎么选": ("地暖", "暖气片", "燃气公司"),
            "活性炭除甲醛有用吗": ("饱和", "通风", "检测"),
            "新房开窗通风要注意什么": ("对流", "甲醛检测", "关阀"),
            "旧房翻新要拆到什么程度": ("承重墙", "总阀", "持证"),
            "墙面裂缝怎么修补": ("腻子", "网格布", "专业人员"),
            "墙皮脱落怎么处理": ("受潮", "空鼓", "水阀"),
            "木门变形关不上怎么办": ("合页", "通风干燥", "售后"),
            "窗户漏风怎么密封": ("密封条", "密封胶", "专业师傅"),
            "卫生间总有臭味找不到来源怎么办": ("地漏", "存水弯", "专业水工"),
            "厨房油烟倒灌怎么办": ("止逆阀", "烟道", "专业人员"),
            "水龙头出水变小怎么办": ("起泡器", "角阀", "专业水工"),
            "美缝剂自己做好做吗": ("清缝", "美纹纸", "专业师傅"),
            "软装怎么布置才有氛围": ("主色调", "灯光", "配电箱"),
            "窗帘选遮光还是纱帘": ("遮光", "纱帘", "专业师傅"),
        }
        for question, keywords in expectations.items():
            reply = runtime.turn(question, {})["reply"]
            for keyword in keywords:
                with self.subTest(question=question, keyword=keyword):
                    self.assertIn(keyword, reply)
        for question in HOME_SAFETY_QUESTIONS:
            with self.subTest(question=question):
                self.assertRegex(runtime.turn(question, {})["reply"], HOME_SAFETY)

    def test_batch3_health_replies_give_safety_boundaries(self):
        expectations = {
            "体检报告显示血脂偏高怎么办": ("总胆固醇", "复查", "医生"),
            "胆固醇高怎么调整饮食": ("动物内脏", "燕麦", "遵医嘱"),
            "血压偏低头晕怎么办": ("坐下", "血压", "就医"),
            "尿酸高痛风发作怎么缓解": ("冷敷", "风湿免疫科", "不要自行"),
            "脂肪肝轻度需要治疗吗": ("减重", "戒酒", "医生"),
            "甲状腺功能减退怎么调理": ("内分泌科", "按医嘱", "复查"),
            "贫血头晕怎么补": ("血常规", "铁蛋白", "医生"),
            "缺钙怎么补更有效": ("奶制品", "日晒", "药师"),
            "维生素D缺乏怎么补": ("日晒", "遵医嘱", "复查"),
            "早上起来口苦是怎么回事": ("口腔卫生", "反酸", "就诊"),
            "经常口腔溃疡怎么预防": ("口腔清洁", "两周", "就诊"),
            "慢性咽炎总反复怎么办": ("戒烟酒", "温水", "耳鼻喉科"),
            "幽门螺杆菌怎么治疗": ("呼气试验", "四联疗法", "复查"),
            "久坐办公室怎么护腰": ("腰部", "起身", "骨科"),
            "颈椎病头晕怎么缓解": ("骨科", "低头", "就医"),
            "鼠标手手腕疼怎么办": ("鼠标", "护腕", "骨科"),
            "膝盖有积液怎么处理": ("抬高", "冷敷", "骨科"),
            "足底筋膜炎早上疼怎么办": ("脚踝", "拉伸", "骨科"),
            "暴饮暴食后怎么补救": ("催吐", "清淡", "就医"),
            "想增肌但吃不下怎么办": ("少量多餐", "优质蛋白", "营养科"),
            "每天喝多少水合适": ("一千五到两千毫升", "少量多次", "遵医嘱"),
            "隔夜水还能喝吗": ("盖好盖子", "现烧现喝", "就医"),
            "咖啡每天喝几杯合适": ("四百毫克", "两到三杯", "遵医嘱"),
            "体检前要注意什么": ("空腹", "问医生", "经期"),
            "多久做一次全面体检": ("每年", "医生建议", "复查"),
            "女性妇科检查多久做一次": ("每年", "宫颈癌筛查", "就诊"),
            "男性体检重点查什么": ("血压", "前列腺", "就医"),
            "儿童体检多久一次": ("儿保", "每年", "医生建议"),
            "幽门螺杆菌会传染家人吗": ("公筷", "呼气试验", "遵医嘱"),
            "体检发现结节多久复查": ("分级", "专科医生", "复查"),
        }
        for question, keywords in expectations.items():
            reply = runtime.turn(question, {})["reply"]
            for keyword in keywords:
                with self.subTest(question=question, keyword=keyword):
                    self.assertIn(keyword, reply)
        for question in BATCH3_QUESTIONS["健康管理"]:
            with self.subTest(question=question):
                reply = runtime.turn(question, {})["reply"]
                self.assertRegex(reply, HEALTH_SAFETY)
                self.assertNotRegex(reply, HEALTH_NO_PRESCRIPTION)
                self.assertNotRegex(reply, HEALTH_NO_DIAGNOSIS)


if __name__ == "__main__":
    results = evaluate_all()
    for name in ("primary",):
        item = results[name]
        print(
            "%s: total=%d fallback=%d coverage=%.2f%% english_leaks=%d english_practice=%d"
            % (name, item["total"], item["fallback"], item["coverage"], item["english_leaks"], item["english_practice"])
        )
        for text, reply in item["fallback_items"]:
            print("  fallback:", text, "=>", reply)
        for text, reply, leaked in item["leak_items"]:
            print("  leak:", text, leaked, "=>", reply)
    for category, item in results["categories"].items():
        print(
            "  %s: total=%d fallback=%d coverage=%.2f%% english_leaks=%d english_practice=%d"
            % (category, item["total"], item["fallback"], item["coverage"], item["english_leaks"], item["english_practice"])
        )
