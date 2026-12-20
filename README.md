# Quiet TV 在线服务组件

[在线服务首页](https://beatsad.github.io/quiet-tv-components/) 提供电视桌面在线内容。电视及手机助手的应用安装包由 [Quiet TV 主仓库](https://github.com/BeatsAD/quiet-tv) 管理。

| 服务 | 维护入口 | 公开内容 |
| --- | --- | --- |
| 应用图标 | [图标库](icons/README.md) | [浏览与下载](https://beatsad.github.io/quiet-tv-components/icons/) |
| 在线屏保 | [屏保库](screensavers/README.md) | [签名目录](screensavers/latest.signed.json) |
| 每日电影 | [生成器](cinema/README.md) | [今日推荐](https://beatsad.github.io/quiet-tv-components/cinema/) |
| 每日格言 | [格言库](quotes/README.md) | [日期接口](https://beatsad.github.io/quiet-tv-components/quotes/) |
| 手机助手更新 | [清单校验](scripts/verify_mobile.py) | [独立签名清单](feeds/mobile-v1.json) |
| 桌面离线素材 | [素材文件](media/) | [签名清单](feeds/desktop-media.json) |
| 天气壁纸 | [静态壁纸清单](feeds/weather-static.json) | [组件下载](https://github.com/BeatsAD/quiet-tv-components/releases) |

## 维护与兼容

进入对应的子目录执行该服务的制作命令，按服务保留原签名公钥、内容版本和不可变文件名。不同服务的签名私钥、令牌及应用签名材料不得提交。电影数据保存在独立的 [cinema-data 分支](https://github.com/BeatsAD/quiet-tv-components/tree/cinema-data)，由本仓库独立选片、生成、签名和发布。其他服务随主分支更新。

[站点工作流](.github/workflows/online.yml) 合并各目录后一次性部署，每次构建保留所有服务。单项验证失败不会替换上次成功发布的站点。旧服务仓库仅保留历史数据，统一站点不读取旧仓库。已安装且固定使用旧地址的客户端需要升级才能收到后续更新。图标、影片资料及第三方资源的权利归属见各目录说明。

手机助手沿用独立的签名公钥。修订号 2 的清单只有已签名的暂无更新状态，不提供安装包。后续有新版本时使用主仓库的手机专用发布标签和更高修订号，验证通过后更新同一清单。

## 天气组件

本仓库包含 QuietTV 可选组件的资源、打包工具和 [Android 组件下载接入代码](client/android/README.md)。动态天气组件 2.0.0 使用独立 `weather-v2.0.0` 标签发布，主程序安装包继续在 `BeatsAD/quiet-tv` 管理。这里不包含桌面界面、完整主程序工程或 APK。

## 桌面离线素材

[签名清单](feeds/desktop-media.json) 按主程序兼容档位列出 [ZIP 原文件](media/)。文件名含内容摘要，已使用的文件名不可覆盖。节日祝福有 PNG 和 WebP 两种版本，儿童休息背景和屏保预览图共用。雨声与雷声适用于支持动态天气的安卓 5 及以上版本。手机扫码设置可从“更新与帮助 → 离线素材”导入页面所示的 ZIP，无需解压。

支持本清单的电视会按需下载，保留校验通过的素材供离线使用。新修订须沿用同一套文件名和格式约定。更新主程序打包工具生成的三个档位目录后，用外部桌面素材私钥签名，修订号须递增。仓库只保存公钥，天气组件的密钥和清单保持独立。

```sh
# 三个子目录名依次为 standard、legacy14、legacy19
python3 scripts/desktop_media.py --input <素材目录> --revision <新修订号> --key <仓库外的桌面素材私钥路径>
python3 scripts/desktop_media.py
```

## 使用

组件是天气渲染资源 ZIP，不能直接安装为 Android 应用。需要支持 hostApi1、内置此组件签名公钥并使用独立天气下载地址的 QuietTV 电视客户端。动态天气须满足 Android 5.0 / API21、GLES3 和非低内存设备条件，实际效果取决于设备 GPU 与固件。下载和校验完成后，用户再选择动态天气壁纸。Android 4.4 及以上设备也可以使用[静态天气壁纸](#静态天气壁纸)。仓库中 `client/android` 是动态组件接入示例，静态图包的读取、轮播和渐变由支持该组件的 Quiet TV 主程序实现。

## 客户端下载

Android 接入代码已同步镜像切换、有限重试和 ZIP 断点续传。组件清单和 ZIP 共用主程序的镜像顺序：`ghfast.top` → `gh-proxy.com` → `v4.gh-proxy.org` → GitHub 原站；镜像失败后依次切换，仍保留签名清单、防回退、ZIP 和逐文件 SHA-256 校验。

天气组件 2.0.0 在原有 14 个资源文件基础上增加 NASA 月面纹理。请先将主程序更新到 2.2.2，再从电视或扫码页更新资源。月相、月食、雨雪、Dock 互动和自适应画质由主程序渲染。原有 1.0.0 资源仍可使用。接入方法及验证边界见 [Android 接入说明](client/android/README.md)。

## 构建

依赖 Python 3 标准库；签名额外需要 OpenSSL 及仓库外持有的原签名私钥。公开源码不含私钥。

```sh
python3 scripts/build_components.py pack --kind weather --target tv --version 2.0.0 --release-tag weather-v2.0.0 --output output/weather
python3 scripts/build_components.py index --artifact output/weather/QuietTV_tv_weather_2.0.0.json --revision 6 --key <外部私钥路径> --output output/weather/QuietTV_components.json
```

打包过程独占创建文件，不覆盖已有产物。ZIP、逐文件大小与 SHA-256 由同一组资源生成；签名清单仅包含电视天气组件，不包含组网组件。签名公钥位于 `app/src/main/assets/components/public-key.der`。

## 许可

工具源码遵循 [LICENSE](LICENSE)。天气材质来源及许可见 [材质声明](app/src/main/assets/licenses/quiet-weather-materials-CC0.txt) 与 [生成材料](scripts/weather-materials/README.md)。

## 静态天气壁纸

`weather-static` 是面向 Android 4.4 及以上电视的独立下载图包。1.1.0 按晴、多云、阴、雾、小雨、大雨、雷暴、小雪和大雪分为九组。每组提供清晨、两张白天、傍晚和夜间画面，共 45 张。图片由 AI 生成，原图为 1672 × 941，按图包规范以 3840 × 2160 JPEG 编码。

动态渲染不可用时，在支持该图包的电视或手机扫码设置中选择“随天气变化”，确认“下载并使用”后由电视下载并自动启用。客户端按当地天气和太阳高度选择图片。白天同组图片每 30 分钟轮换。关闭昼夜变化时只使用白天图。用户取消或下载失败时保留原壁纸。

准备包含 `index.json` 和全部 JPEG 的本地目录。输入图片不放进主程序 APK。打包脚本检查文件名、尺寸及索引版本，签名时校验现有组件公钥。

```sh
python3 scripts/build_components.py pack --kind weather-static --target tv --version 1.1.0 --static-frames <frames目录> --output output/weather-static-1.1.0
python3 scripts/build_components.py index --artifact output/weather-static-1.1.0/QuietTV_tv_weather-static_1.1.0.json --revision 1002 --key <外部组件私钥路径> --output output/weather-static-1.1.0/QuietTV_components.json
```

`index.json` 的 `weatherMapping` 将天气键映射到 `groups`。各组的 `dayDefault` 指定白天主图，可选的 `dayAlternates` 列出同组其他白天图片。缺省时沿用单张白天图。`keyframes` 记录日升、日落各自的太阳高度锚点，两者共用最低处的夜间帧和最高处的白天主图。所有图片都须列入签名清单。

首个公开版本拟使用 `weather-static-v1.1.0` 标签。审核通过后上传独立 ZIP 和签名清单，将同一份清单提交到 `main` 的 `feeds/weather-static.json`。后续更新使用新标签和更高的清单修订号，保留历史附件。静态图包与动态天气独立更新。

## 旧版兼容

保留 `weather-v1.0.0` 的标签、清单和附件。旧版电视仍可使用原地址。2.0.0 沿用现有信任公钥，清单修订号为 6。
