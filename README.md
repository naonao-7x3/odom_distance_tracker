# odom_distance_tracker

`odom_distance_tracker` は、ROS 2 のオドメトリからロボットの XY 平面上の走行距離を累積して配信する Python パッケージです。シミュレーターや実機から送られる位置情報を使って、移動した距離を確認できます。

## 動作環境

- Ubuntu 24.04
- ROS 2 Jazzy Jalisco
- Python 3.12

GitHub Actions でも Ubuntu 24.04 と ROS 2 Jazzy を使用してビルド・テストしています。

## 依存パッケージ

実行時に次の ROS 2 パッケージを使用します。

- `rclpy`
- `nav_msgs`
- `std_msgs`
- `std_srvs`

テストでは `ament_pytest` を使用します。追加の pip パッケージは必要ありません。

## ノード

### `distance_accumulator`

`nav_msgs/msg/Odometry` からロボットの位置を受信し、前回の位置から今回の位置までの XY 平面上の距離を累積するノードです。累積距離をトピックで配信し、サービスを呼び出すと累積距離を 0 にリセットします。

## ROS 2 インターフェース

| 種類 | 名前 | メッセージ型 | 機能 |
| --- | --- | --- | --- |
| Subscribe | `/odom` | `nav_msgs/msg/Odometry` | ロボットの位置情報を受信します。 |
| Publish | `/travelled_distance` | `std_msgs/msg/Float64` | 累積走行距離をメートル単位で配信します。 |
| Service | `/reset_distance` | `std_srvs/srv/Trigger` | 累積走行距離を 0 にリセットします。 |

## 動作

- 受信した位置の `x` と `y` を使って距離を計算します。`z` は使用しません。
- 最初に受信した有効な位置は基準位置として記録し、その時点では距離を加算しません。
- 2 回目以降は、前回の位置から今回の位置までの距離を累積します。
- NaN または無限大を含む位置データは無視します。その場合、累積距離と基準位置は変更しません。
- リセット後に最初に受信した有効な位置を新しい基準位置にします。

## ビルド

ROS 2 Jazzy がインストールされている環境で、ワークスペースの `src` にこのリポジトリを配置してビルドします。

```bash
$ source /opt/ros/jazzy/setup.bash
$ mkdir -p ~/ros2_ws/src
$ cd ~/ros2_ws/src
$ git clone https://github.com/naonao-7x3/odom_distance_tracker.git
$ cd ~/ros2_ws
$ rosdep install --from-paths src --ignore-src -r -y
$ colcon build --packages-select odom_distance_tracker
$ source install/setup.bash
```

## 実行

```bash
$ source /opt/ros/jazzy/setup.bash
$ source ~/ros2_ws/install/setup.bash
$ ros2 run odom_distance_tracker distance_accumulator
```

ノードが起動すると、`/odom` の受信と `/travelled_distance` の配信を開始します。

## 動作確認

ノードを起動した端末はそのままにして、別の端末で出力トピックを監視します。

```bash
$ source /opt/ros/jazzy/setup.bash
$ source ~/ros2_ws/install/setup.bash
$ ros2 topic echo /travelled_distance
```

さらに別の端末から、テスト用のオドメトリを 2 回送信します。

```bash
$ source /opt/ros/jazzy/setup.bash
$ source ~/ros2_ws/install/setup.bash
$ ros2 topic pub --once /odom nav_msgs/msg/Odometry "{pose: {pose: {position: {x: 0.0, y: 0.0}}}}"
$ ros2 topic pub --once /odom nav_msgs/msg/Odometry "{pose: {pose: {position: {x: 3.0, y: 4.0}}}}"
```

最初の位置 `(0.0, 0.0)` が基準位置になり、2 番目の位置 `(3.0, 4.0)` までの距離として `5.0` メートルが配信されます。さらに `(3.0, 6.0)` を送信すると、累積距離は `7.0` メートルになります。

## 走行距離のリセット

別の端末から次のサービスを呼び出すと、累積距離が 0 に戻ります。

```bash
$ source /opt/ros/jazzy/setup.bash
$ source ~/ros2_ws/install/setup.bash
$ ros2 service call /reset_distance std_srvs/srv/Trigger "{}"
```

リセット後の最初の有効なオドメトリは新しい基準位置として扱います。その次に受信した位置から距離を加算します。

## テスト

```bash
$ source /opt/ros/jazzy/setup.bash
$ cd ~/ros2_ws
$ colcon test --packages-select odom_distance_tracker
$ colcon test-result --verbose
```

単体テストでは、初期位置、直線移動、斜め移動、複数区間の累積、リセット、無効な座標を確認します。ROS 2 通信テストでは、`/odom` の受信、`/travelled_distance` の配信、`/reset_distance` サービスによるリセットを確認します。

## 計算方法と注意点

連続する 2 点を `(x1, y1)` と `(x2, y2)` とすると、加算する距離は次の式で求めます。

```text
distance = sqrt((x2 - x1)^2 + (y2 - y1)^2)
```

このパッケージは XY 平面上の位置差を合計します。オドメトリの誤差やドリフトは補正しません。また、オドメトリの座標系が途中でリセットされたり、大きく飛んだりした場合、その位置差も距離として加算されることがあります。連続した座標系のオドメトリを使用してください。

## ライセンス

Copyright 2026 Naomi Miura

このパッケージは Apache License 2.0 の下で公開しています。詳細は [LICENSE](LICENSE) を参照してください。
