# odom_distance_tracker

ROS 2パッケージ `odom_distance_tracker` は、`nav_msgs/msg/Odometry` の位置情報からロボットの平面走行距離を累積して配信します。ロボットの移動ログの確認や、走行量を利用するアプリケーションの入力として使用できます。

## 動作環境

- Ubuntu 24.04
- ROS 2 Jazzy Jalisco
- Python 3.12

GitHub ActionsでもUbuntu 24.04とROS 2 Jazzyを使ってビルド・テストします。

## 機能

- `/odom` からオドメトリを受信します。
- 連続する位置のXY平面上のユークリッド距離を加算します。Z座標は計算に使用しません。
- 累積距離を `/travelled_distance` にメートル単位で配信します。
- `/reset_distance` サービスを呼び出すと、累積距離を0に戻します。
- NaNまたは無限大を含む位置データは無視し、累積距離と直前の基準位置を変更しません。

## ROSインターフェース

| 種類 | 名前 | 型 | 説明 |
| --- | --- | --- | --- |
| Subscribe | `/odom` | `nav_msgs/msg/Odometry` | 位置情報を受信します。 |
| Publish | `/travelled_distance` | `std_msgs/msg/Float64` | 累積走行距離をメートル単位で配信します。 |
| Service | `/reset_distance` | `std_srvs/srv/Trigger` | 累積走行距離を0に戻します。 |

## インストール

ROS 2 Jazzyをインストールし、ワークスペースの`src`ディレクトリに本パッケージを配置してください。

```bash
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
$ ros2 run odom_distance_tracker distance_accumulator
```

## 動作確認

別の端末でワークスペースを読み込み、出力トピックを監視します。

```bash
$ source ~/ros2_ws/install/setup.bash
$ ros2 topic echo /travelled_distance
```

さらに別の端末から、テスト用のオドメトリを送信します。

```bash
$ source ~/ros2_ws/install/setup.bash
$ ros2 topic pub --once /odom nav_msgs/msg/Odometry "{pose: {pose: {position: {x: 0.0, y: 0.0}}}}"
$ ros2 topic pub --once /odom nav_msgs/msg/Odometry "{pose: {pose: {position: {x: 3.0, y: 4.0}}}}"
```

`/travelled_distance` に `5.0` が配信されれば、XY平面上の距離計算ができています。次の位置が `(3.0, 6.0)` なら、累積距離は `7.0` になります。

## 走行距離のリセット

```bash
$ ros2 service call /reset_distance std_srvs/srv/Trigger "{}"
```

リセット直後の最初のオドメトリは新しい基準位置として扱い、その時点では距離を加算しません。次のオドメトリから再び距離を加算します。

## テスト

```bash
$ cd ~/ros2_ws
$ colcon test --packages-select odom_distance_tracker
$ colcon test-result --verbose
```

テストでは、初期位置、直線移動、斜め移動、経路長の累積、リセット、無効な座標、およびROS 2トピック・サービス通信を確認します。

## 計算方法と注意点

連続する2点を `(x1, y1)` と `(x2, y2)` とすると、加算する距離は次のとおりです。

`distance = sqrt((x2 - x1)^2 + (y2 - y1)^2)`

このパッケージはXY平面上の位置差を合計します。オドメトリの誤差やドリフトは補正しません。また、オドメトリの座標系が途中でリセットされたり大きく飛んだりした場合、その位置差も距離として加算されることがあります。利用するオドメトリの座標系が連続していることを確認してください。

## ライセンス

このパッケージはApache License 2.0の下で公開します。詳細は`LICENSE`を参照してください。
