# Astra 创作助手

[GPT6.3Astra灵感集](https://astra-playbook.sacred-puppy-2215.chatgpt.site/)配套的创作 Skill，用于视频、音频、交互、3D 建模、网站、设计、图文。它为 49 个案例分别准备了一个同类创作任务、一种制作方法、一个检查办法和一个返修建议。

## 直接试一个

在[作品页](https://astra-playbook.sacred-puppy-2215.chatgpt.site/#works)点图，点「复制同款指令」，发给 ChatGPT 或 Codex。每条指令都带了这件作品的做法，不安装也可以开始。项目能否生成真实媒体文件取决于可用工具和素材。

## 在 Codex 中安装

把下面这段话发给 Codex，安装在当前项目。仓库里的 Skill 路径是 `skills/astra-creator`。

```text
请从 https://github.com/aigaoqianboy-pixel/astra-creator 获取 skills/astra-creator 目录并检查路径和内容。若无法访问 GitHub，读取 https://astra-playbook.sacred-puppy-2215.chatgpt.site/astra-release.json ，获取同站的 astra-creator.zip 并核对 SHA-256。检查说明和脚本，只放到当前项目的 .agents/skills/astra-creator 目录，已有同名技能时不覆盖。核对 SKILL.md 和 references/index.md 可读，安装时不执行随包脚本。告诉我能否找到 x1184 案例。
```

在同一项目新建对话，选中 Astra 创作助手，给出项目目标。也可以直接试下面这段。

```text
用 $astra-creator 的 x1184 方法，做一个可以弹奏的原创水母乐器。点按水母时播放合成琴音，水面产生同步涟漪。请交付手机也能打开的网页，实测一次连续敲击、静音和复位。
```

用自己的素材时，说清想保留的画面、用途、比例和文件格式。遇到专用软件缺失，先看助手列出的实际限制。

## 七类方法

[视频](skills/astra-creator/references/film.md) · [音频](skills/astra-creator/references/audio.md) · [交互](skills/astra-creator/references/interactive.md) · [三维](skills/astra-creator/references/space.md) · [网站](skills/astra-creator/references/web.md) · [设计](skills/astra-creator/references/design.md) · [图文](skills/astra-creator/references/editorial.md)

可以用 Python 3 在本地检索，也可以直接读[索引](skills/astra-creator/references/index.md)。

```sh
python3 skills/astra-creator/scripts/find.py x1184
python3 skills/astra-creator/scripts/find.py 录屏 按钮
```

包里的[录屏示范](skills/astra-creator/references/screen.md)带一段本站自制的 3D 样板店视频。需要 Python 3.9 以上、FFmpeg、ffprobe 与中文字体。其他案例按需要选择工具。

## 版本与共创

本版案例编号为 `f363409d`。站内新投稿单独展示，后续收录时再核对来源、重写制作方法和验证步骤。已安装的 Skill 不会自行更新。可在[共创投稿](https://astra-playbook.sacred-puppy-2215.chatgpt.site/#submit)复制整理指令，再提交作品和公开资料。

## 来源

本项目独立整理，案例按公开信息提炼并附原作者与链接。参考 [Flowith 公开目录](https://github.com/flowith-ai/awesome-gpt-6.3-astra)与作者原帖。创作指令由本站编写。原作品权利归相应权利人，包内不含第三方作品视频、封面或未公开提示词。请使用自己有权处理的材料。

[安装与使用](https://astra-playbook.sacred-puppy-2215.chatgpt.site/#skills) · [反馈](https://astra-playbook.sacred-puppy-2215.chatgpt.site/#join)
