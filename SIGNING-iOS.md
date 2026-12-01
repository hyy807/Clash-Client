# iOS 构建和开发者签名

[GitHub Actions](https://github.com/hyy807/Clash-Client/actions/workflows/ios.yml) 构建 `Clash-iOS-unsigned.ipa`（iPhone/iPad 真机架构、未签名）。它不能直接安装。工作流从 `Dependencies.lock.json` 锁定的源码构建内核。CI 关闭 iCloud 备份，不需要 iCloud 容器；文件导入和 VPN 不依赖 iCloud capability。

## 使用自己的开发者证书在 Xcode 签名

1. 在 Apple Developer 控制台为主 App、`.extension`、`.share`、`.controls` 注册各自的显式 Bundle ID。为主 App 和 `.extension` 启用 Network Extensions / Packet Tunnel。让四个 App ID 加入**同一个**已注册的 `group.*`，重新生成 provisioning profiles。开发或 Ad Hoc 分发时，目标设备 UDID 要在对应 profiles 中。
2. macOS / Xcode 27 上执行以下命令。将三个示例值换成签名团队实际拥有的标识符，不修改 Swift 源码。

   ```bash
   python3 -m venv .build/python-env
   .build/python-env/bin/python -m pip install PyYAML
   .build/python-env/bin/python scripts/bootstrap.py
   .build/python-env/bin/python scripts/configure.py \
     --bundle-base com.example.clash \
     --team ABCDE12345 \
     --app-group group.com.example.clash \
     --without-ios-icloud
   ```

3. 打开 `apple/ClashClient/ClashClient.xcodeproj`，选 `ClashiOS`，选择实际设备。检查主程序和三个扩展的 Signing & Capabilities，确保都使用同一 Team，选择各自匹配的 profile。

## 用已构建 IPA 重签

不要只替换主 App 的签名。每个 `.appex` 都需要自己的匹配 profile 和 entitlement；签名顺序为嵌入框架、扩展、主 App。未签名 IPA 不预设 App Group。重签时，把同一个已授权的 Group 写入四个目标的实际签名。运行时会从描述文件读取组名，按稳定顺序选择第一个当前进程可访问的组；主 App 和扩展应使用相同的授权集合。若要为四个 bundle 指定某个组，可在签名前给它们的 `Info.plist` 加同一个 `ClashAppGroup` 作为选择提示。提示不授予权限。保留扩展 Bundle ID 后缀 `.extension`、`.share` 和 `.controls`。若改主 Bundle ID，同时更新扩展 Bundle IDs 和主 App 的 `BGTaskSchedulerPermittedIdentifiers`（`<主 Bundle ID>.refresh`）。

在最终签名中，四个目标都要带同一个 `com.apple.security.application-groups`，主 App 和 Packet Tunnel 扩展都要带 `com.apple.developer.networking.networkextension = [packet-tunnel-provider]`。系统认可 profile 和代码签名实际授予的权限，对 `Info.plist` 的修改不能代替签名。无 App Group 时，Share Extension 和 VPN 不会正常工作。

## 真机检查

- 在 App 内从“文件”选取本地 YAML 和 iCloud Drive 中的 YAML，确认弹出配置导入；取消时不应导入。
- 从“文件”把 `.yaml` / `.yml` 分享到 **Import to Clash**，点击导入，再打开 Clash，确认出现验证/导入页面。分享扩展只把文件写进收件箱，不会自动打开主 App。
- 用至少一个重新签名后的 Group 重复上面两项，再启动 VPN。未签名 CI 不能替代此检查。
