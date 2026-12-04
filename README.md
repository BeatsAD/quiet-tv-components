# Quiet TV 动态天气组件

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

## 旧版兼容

保留 `weather-v1.0.0` 的标签、清单和附件。旧版电视仍可使用原地址。2.0.0 沿用现有信任公钥，清单修订号为 6。
