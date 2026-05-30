# PRD → XMind 参考文档

## JSON 结构

Step 3 生成的中间 JSON 必须符合以下结构：

```json
{
  "title": "用户登录",
  "categories": [
    {
      "name": "核心功能",
      "modules": [
        {
          "name": "账号密码登录",
          "cases": [
            {
              "id": "TC-001",
              "title": "输入正确账号密码登录系统",
              "priority": "P0",
              "precondition": "用户已注册且账号状态正常",
              "steps": [
                "打开登录页",
                "输入正确手机号和密码",
                "点击登录按钮"
              ],
              "expected": "登录成功，跳转至首页，展示用户昵称"
            }
          ]
        }
      ]
    }
  ],
  "pending_questions": [
    {
      "id": "Q-001",
      "question": "密码错误超过5次是否锁定账号？锁定时长？"
    }
  ]
}
```

### 字段说明

| 字段 | 必填 | 说明 |
|------|------|------|
| `title` | 是 | 需求/功能名称，脚本会自动追加「测试用例」 |
| `categories` | 是 | 用例分类数组，对应 Step 2 的测试维度 |
| `categories[].name` | 是 | 分类名：核心功能、交互功能、异常场景等 |
| `categories[].modules` | 是 | 子模块列表 |
| `modules[].name` | 是 | 子模块/功能点名称 |
| `modules[].cases` | 是 | 该模块下的用例列表 |
| `cases[].id` | 是 | 用例编号，如 TC-001 |
| `cases[].title` | 是 | 用例标题，**10~30 字**，操作+场景+结果方向，见下方标题规范 |

## 用例标题规范

与 Step 2 §2.2.1 一致，生成 JSON 时必须遵守：

- **长度**：10~30 个汉字
- **原则**：简洁、表意唯一、无歧义、见名知意
- **写法**：操作 + 场景/条件 + 预期结果方向
- **禁止**：「测试功能」「正常使用」等模糊表述

```
❌ 测试登录功能
✅ 输入正确账号密码登录系统
```
| `cases[].priority` | 否 | P0 / P1 / P2 |
| `cases[].precondition` | 否 | 前置条件 |
| `cases[].steps` | 是 | 字符串数组，或换行分隔的字符串 |
| `cases[].expected` | 是 | 预期结果 |
| `pending_questions` | 否 | Step 1 待确认点，会单独生成「待确认项」分支 |

## 推荐分类名

与 Step 2 保持一致，按需选用：

- 核心功能
- 用户场景（子模块可按场景类型分组：典型使用、工作场景、生活场景、复杂场景、长步骤场景）
- 交互功能
- 异常场景
- 边界场景
- 兼容性
- 权限与安全
- 性能体验

## 用例编号规则

- 全局递增：`TC-001`, `TC-002`, ...
- 待确认点：`Q-001`, `Q-002`, ...（仅出现在 pending_questions）
- 需求条目：`FR-001`（显性）、`IR-001`（隐性）— 仅 Step 1 使用

## 优先级定义

| 级别 | 含义 |
|------|------|
| P0 | 主流程、阻塞发布、核心规则 |
| P1 | 重要分支、常见异常、关键交互 |
| P2 | 边界、体验优化、低频场景 |

## 脚本用法

```bash
# 基本用法（输出与 JSON 同目录、同名 .xmind）
python scripts/generate_xmind.py output/login-testcases.json

# 指定输出路径
python scripts/generate_xmind.py output/login-testcases.json output/login-testcases.xmind
```

依赖：Python 3.8+，仅标准库，无需 pip install。

## Skill 安装

将 `prd-to-xmind-testcases` 目录复制到：

- **个人全局**：`~/.cursor/skills/prd-to-xmind-testcases/`
- **项目级**：`.cursor/skills/prd-to-xmind-testcases/`

复制后在 Cursor 中说「用 prd-to-xmind-testcases 分析这份 PRD」即可触发。
