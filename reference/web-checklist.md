# Web CTF 通用清单（可移植版）

这份清单不依赖任何本机资产。作者的私有工具集与手册不在仓库里时，以本文件为准。

它只回答「先看什么、怎么判定」，**不提供 payload**——按 T3MP3ST 的教训，预制 payload 会封顶模型能力。

---

## 一、侦察顺序（不要跳步）

1. **响应头与指纹**：`Server`、`X-Powered-By`、`Set-Cookie` 名、错误页文风、favicon hash
2. **暴露面**：`robots.txt`、`sitemap.xml`、`/.git/config`、`/.svn/entries`、`/.DS_Store`、
   `www.zip` / `wwwroot.rar`、`index.php~`、`.index.php.swp`
3. **目录与文件**：先小字典找目录，再针对目录找文件，最后对找到的文件 fuzz 参数
4. **端口**：非常规端口极常见（8080/8081/9090/6379/3306/7001/8088）
5. **WAF**：`wafw00f`；注意 403 可能有多种原因（路径、方法、UA、IP）

判完这五项再提漏洞假设。

## 二、每类漏洞的「判定问题」

不是「怎么打」，是「先回答哪个问题才能确定该不该打」。

| 方向 | 第一个要回答的问题 |
| --- | --- |
| SQLi | 报错 / 布尔 / 时间 / 联合，是哪一类？DBMS 是什么？ |
| XSS | 我的输入最终落在 HTML 正文、属性、JS 字符串，还是 URL 里？过滤在前端还是后端？ |
| 文件上传 | 拦在哪一层：前端、Content-Type、后缀、内容检测、二次渲染？ |
| 命令执行 | 拼接方式是什么？有没有回显？没有回显走时间差还是带外？ |
| 文件包含 | 参数可控吗？能不能用伪协议？日志文件里有我的输入吗？ |
| SSRF | 能不能访问内网/回环？支持哪些协议？有没有回显？ |
| SSTI | 用的什么模板引擎？（判引擎靠报错特征，不靠猜） |
| 反序列化 | 什么语言？什么框架？入口在哪（cookie/参数/文件）？有 gadget 吗？ |
| XXE | 解析器禁用外部实体了吗？有没有回显？ |
| JWT | 签名算法能改吗？密钥可爆破吗？`kid` 可控吗？ |
| 越权/逻辑 | 改 id、改参数、跳过步骤直连下游，哪个能通？ |

## 三、源码审计的入口

先找危险 sink，再回溯 source 是否可控：

- PHP：`eval` `assert` `system` `exec` `shell_exec` `include` `require` `unserialize`
  `file_get_contents` `preg_replace /e` `create_function` `$$var`
- Java：`Runtime.exec` `ProcessBuilder` `ObjectInputStream` `SpelExpressionParser`
  `ScriptEngine` `Class.forName`
- Python：`eval` `exec` `pickle.loads` `yaml.load` `subprocess` `render_template_string`
- 配置文件与依赖版本同样算攻击面（`pom.xml` / `composer.json` / `requirements.txt`）

## 四、卡住时按这个顺序自检

1. 我是不是在打一个**不存在**的假设？（回去看状态卡的 facts 有没有证据）
2. 同一条路上失败几次了？同一手段 2 次、同一攻击类 3 轮，就该换
3. 有没有漏掉**入口**？（不是所有输入都在表单里：header、cookie、文件名、JSON 字段、URL path）
4. 有没有漏掉**层级**？（前面有反代先怀疑反代；源码干净说明问题在配置或依赖）
5. 有没有漏掉**版本**？（框架/中间件版本直接决定该用哪个 CVE）

## 五、flag 常见位置

`/flag`、`/flag.txt`、`/tmp`、`/root`、环境变量（`env`）、数据库表、
后台管理页、命令回显、`/proc/self/environ`。

拿到 shell 但没 flag 时，一处一处列全再翻，不要凭印象跳。

## 六、边界

- 只打你被授权的目标
- 不做破坏性操作（不 DROP/DELETE 整表、不 `rm -rf`、不压测）
- 不搜原题与 writeup：查「产品 + 版本」的已知漏洞可以，查「比赛 + 题名」不行
