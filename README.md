# Quiet TV 天气壁纸组件

本仓库包含 QuietTV 可选组件的资源、打包工具和 [Android 组件下载接入代码](client/android/README.md)。动态天气组件 2.0.0 使用独立 `weather-v2.0.0` 标签发布，主程序安装包继续在 `BeatsAD/quiet-tv` 管理。这里不包含桌面界面、完整主程序工程或 APK。

## 使用

组件是天气渲染资源 ZIP，不能直接安装为 Android 应用。需要支持 hostApi1、内置此组件签名公钥并使用独立天气下载地址的 QuietTV 电视客户端。电视须满足 Android 5.0 / API21、GLES3 和非低内存设备条件，实际效果取决于设备 GPU 与固件。下载和校验完成后，用户再选择动态天气壁纸。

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

`weather-static` 是面向 Android 4.4 及以上电视的独立图包。高配电视仍可优先使用动态天气，动态渲染过载时可切换到已安装的静态图包。图包从 Quiet TV 主工程的 GLES 渲染器离线生成，静态帧使用 3840×2160 JPEG。电视按屏幕和可用内存降采样。

在已装同源调试包的本地 GLES3 Android 模拟器上，从 Quiet TV 主仓库运行 `python3 scripts/export_static_weather.py --help`。把导出的 `frames` 目录传给打包脚本。

```sh
python3 scripts/build_components.py pack --kind weather-static --target tv --version 1.0.0 --static-frames <frames目录> --output output/weather-static-1.0.0
python3 scripts/build_components.py index --artifact output/weather-static-1.0.0/QuietTV_tv_weather-static_1.0.0.json --revision 1001 --key <外部组件私钥路径> --output output/weather-static-1.0.0/QuietTV_components.json
```

`index.json` 的 `weatherMapping` 将天气键映射到 `groups`。各组提供 `dayDefault` 和分别用于日升、日落的太阳高度角锚点。日升和日落的最低锚点使用同一夜间帧，最高锚点使用同一日间帧。客户端验证索引里引用的图片都列在签名清单里。

首版使用 `weather-static-v1.0.0` 标签。每个后续版本使用独立标签和 ZIP，签名清单提高修订号，并在发布审核后将同一份已签名清单提交到 `main` 的 `feeds/weather-static.json`。客户端从这个固定地址检查更新，旧标签及附件保留原样。动态天气的清单与发布独立维护。

## 旧版兼容

保留 `weather-v1.0.0` 的标签、清单和附件。旧版电视仍可使用原地址。2.0.0 沿用现有信任公钥，清单修订号为 6。
