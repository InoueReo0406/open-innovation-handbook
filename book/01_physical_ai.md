# Physical AI

![](images/cover_g1_door_1111.jpg) ![](images/nexus_flywheel.svg)

![](images/nexus_four.svg)

*図は Physical AI Nexus Japan のサイト（03 FLYWHEEL・04 WHAT IS NEXUS）の図をもとに作成*

<!-- 出典（印刷しない）：和文は https://painexusjapan.com/ の冒頭の文をそのまま写した（2026-12-08）。英文はその訳（サイトの英語版の文ではない） -->

**日本のフィジカルAIを前へ進める、共創の結節点。**

AIは、画面の中から現実世界へ。そしてロボティクスの競争は、「良い機械をつくる競争」から、AI × データ × ロボットを現場で回し続ける競争へ。現場に入れる。データが生まれる。AIが学ぶ。実装が進化する。そして、次の現場へ。Physical AI Nexus Japanは、技術・現場・人・資本・計算基盤をつなぎ、この循環を日本から生み出していく実践のNexusです。

**A nexus of co-creation that moves Japan's Physical AI forward.**

AI is moving out of the screen and into the real world. In robotics, the race is shifting from building better machines to keeping AI, data, and robots running together in the field. Put robots on site. Data is created. AI learns. The deployment evolves. Then on to the next site. Physical AI Nexus Japan is a hands-on nexus that links technology, sites, people, capital, and computing infrastructure to start this cycle from Japan.

**参考 / References**

1. [Physical AI Nexus Japan（https://painexusjapan.com/）](https://painexusjapan.com/)

---

<!-- テーマ t001 2026-09 -->
## Night Patrol

*Autonomous Building Patrol by a Map-Carrying Humanoid*

![主図](images/n0_walk_ops3.jpg)
![主図](images/2026-09-29_ops3_walk_rviz.jpg)

*指した所まで歩く G1（左）と、そのときの地図の画面（右）。9 月 29 日*

▶ 動画：未定

夜のビルでは警備員が決まった道順を歩いて見回ります。
これをヒューマノイドに任せるには、建物の地図を持ち、自分の居場所を知りながら、思わぬところで止まらずに回り続ける必要があります。
そこで、ロボット(G1) のセンサー(LiDAR)で部屋を歩いて 3D の地図を作り、その上に巡回の点を置いて、点から点へ自動で歩かせました。
歩きながら周りの形を地図と照らし合わせて居場所を確かめ、カメラの映像と現在地は無線で警備の画面に送ります。
本物の G1 が 指定した 6 か所の地点を 回り切り、センサー(RGBカメラ)で監視を実現できることを確認しました。

At night, guards patrol buildings by walking set routes.
To take this over, a humanoid must carry a building map, know where it is, and keep going without stopping unexpectedly.
The robot (G1) walked the room to build a 3D map with its sensor (LiDAR); we placed patrol points on the map and had it walk between them on its own.
While walking, it matches its surroundings to the map to check its position, and sends camera images and its location wirelessly to a security screen.
The real G1 visited all six designated points, and we confirmed it can monitor with its sensor (RGB camera).

![副図](images/n0_map_pair.png)

*後ろを歩いた人の跡を消した地図（左が消す前）*

| 6 か所 | 92.4% |
|:---:|:---:|
| 本物で 1 周回り切った巡回の点 | 地図から消せた、後ろを歩いた人の跡 |

**ことば / Terms**

- **距離センサー**　光で周りの物までの距離を測る装置（LiDAR）。G1 の頭にあります。
- **3D の地図**　周りの形を、点の集まりで立体的に記録した地図。

**メンバー / Members**

井上玲於（富士通）、石川路元（大学生）、稲垣漢人（大学生）、林栄介（大学生）、三好俊尭（大学生）、田中裕士（富士通）、辻陽行（株式会社BrainPad AAA）、青山駿一（株式会社BrainPad）、渡邊蒼大（経営者）、矢田裕紀（株式会社LinkedVerse代表）、ほか

**参考 / References**

1. [最終発表スライド「フィジカルAI ヒューマノイドによる警備」](https://docs.google.com/presentation/d/1zqksltU7A7abmVfExKAgaEh0-b2X_EuAFpzoFi-O8QY/edit?usp=sharing)
2. [GitHub airlayout/G1_Hackason（main ブランチ）](https://github.com/airlayout/G1_Hackason/tree/main)

<!-- 出典（印刷しない）
- 記録 ← 作業ログ 2026-09-05「地図に焼き付いた追従者を OctoMap で消す」
- 記録 ← 開発記録 2026-09-25「巡回を実機で 1 周通した」
- 記録 ← 開発記録 2026-10-14「無線で巡回を 1 周した結果」
- 記録 ← 開発記録 2026-10-26「無線で地図上の現在地を見る」
- 約半数は 60 歳以上 ← 最終発表スライド（1123_東急不動産様警備_最終発表）14 枚目「警備員の年齢構成」60 歳以上 45.8%（警察庁データ）
- 6 か所 ← G1_Hackason の origin/Dev/Navigation02 のコミット（2026-09-25）「collision ahead の原因を突き止め、巡回を実機で1周通した」本文「実機(room_a)で巡回路6点を1周完走した」
- 無線で 1 周・通信が切れず ← 同ブランチのコミット（2026-10-14）「room_a で巡回6点を Physical_AI_5G 経由で1周（FAULT・通信断 0 回）」
- 92.4% ← 作業ログ 2026-09-05_1 冒頭の数字の欄・比べの表（技術報告 deck/content/overview_nav_lessons.md の N1 で確認済み）
- 映像と現在地を無線で警備の画面に ← origin/Dev/SecurityUI のコミット（2026-10-26）「無線で地図上の現在地を見られるようにし、人の検知で画面全体を赤く点滅させる」、最終発表スライド 4 枚目「カメラ映像、位置を監視するアプリを作成」
- 主図は 1 周の回ではない ← 9 月 29 日のデモ 3（地図の上でクリックした 1 点まで歩く）の 1 こま。6 点の 1 周の回の写真は手元に無い
-->

---

<!-- テーマ t002 2026-10 -->
## Door Opening

*Pressing a Lever and Pushing a Door Open with Fingerless Hands*

![主図](images/f1_s2_lever.jpg)
![主図](images/f1_s4_push.jpg)

*レバーを押し下げ（左）、手のひらで扉を押す（右）G1。11 月 13 日*

▶ 動画：未定

夜間警備では、扉を開けて部屋に入り、中に異常がないかを確かめる必要があります。
指のない G1 の手でレバーを下げ、扉を押し開けるのは難しい課題です。仮想空間で 8〜9 割成功した動きも、本物では毎回ちがう理由で失敗しました。
そこで、仮想空間での完璧を目指すのをやめ、「仮想空間で練習し、本物で試す」を 11 回くり返しました。
歩くのはメーカー純正の歩き方に任せ、扉までの距離はカメラと距離センサーで測り、腕の動きは複数のステップに分けて実施しました。
その結果として、本物の G1 が手のひらでレバーを押し下げ、通り抜けることを確認し、部屋内の夜間警備タスクの実現ができる手段を確立しました。

Night security requires opening doors, entering rooms, and checking that nothing is wrong inside.
With fingerless hands, pressing the lever and pushing the door is hard; motions that worked 80–90% of the time in simulation failed on the real robot, for a new reason each time.
Rather than perfect the simulation, we cycled between simulation practice and real-robot tests 11 times.
Walking used the maker's standard gait, a camera and distance sensor measured the door distance, and the arm moved in several steps.
As a result, we confirmed the real G1 can press the lever down with its palm and walk through, enabling night security inside rooms.

![副図](images/g2_sim.jpg)

*仮想空間で扉を開けて通る練習（10 月 7 日）*

| 11 回 | 10° |
|:---:|:---:|
| 仮想空間と本物のくり返し | 本物で押し開けた最大の角度 |

**ことば / Terms**

- **仮想空間**　コンピュータの中に作った部屋とロボット。壊れずに何度でも練習できます。
- **純正の歩き方**　G1 のメーカーが用意している、歩くための制御です。

**メンバー / Members**

井上玲於（富士通）、石川路元（大学生）、稲垣漢人（大学生）、林栄介（大学生）、三好俊尭（大学生）、田中裕士（富士通）、辻陽行（株式会社BrainPad AAA）、青山駿一（株式会社BrainPad）、渡邊蒼大（経営者）、矢田裕紀（株式会社LinkedVerse代表）、ほか

**参考 / References**

1. [最終発表スライド「フィジカルAI ヒューマノイドによる警備」](https://docs.google.com/presentation/d/1zqksltU7A7abmVfExKAgaEh0-b2X_EuAFpzoFi-O8QY/edit?usp=sharing)
2. [GitHub airlayout/G1_Hackason（main ブランチ）](https://github.com/airlayout/G1_Hackason/tree/main)

<!-- 出典（印刷しない）
- 記録 ← 作業ログ 2026-10-06「DoorMan を指なし G1 で」
- 記録 ← 作業ログ 2026-11-12「台本で段 1〜3 実機」
- 記録 ← 作業ログ 2026-11-13「台本 3c と脚の制御」
- 記録 ← 最終発表 2026-11-23「ドアの開閉」
- 8〜9 割 ← 最終発表スライド（1123_東急不動産様警備_最終発表）5 枚目「シミュレータでは 8〜9 割成功したが、実機では毎回ちがう理由で失敗した」。シムの最高は 95.7%（245/256・作業ログ 10-29 12 章、技術報告 deck/content/door_F_G.md の F4）
- 11 回 ← 同 5 枚目「『シミュレータで学習 → 実機で試す』を結果的に 11 回繰り返した」
- 純正の歩き方・カメラと距離センサー・段に分ける ← 同 5 枚目の失敗例 1〜3（足が暴れる → メーカー標準の歩き方、距離が分からずぶつかる → センサーの使い方、手を伸ばせない → 動きを分割）
- 10° ← 作業ログ 2026-11-12 の 1 章（10 回目）。手のひらの進みからの読みで、扉そのものは測っていない（door_F_G.md の F4 のノート）
- 通り抜けはこれから ← 技術報告 deck/content/overview_nav_lessons.md の s7「掛け金は外れた回あり・通り抜けは未」
-->

---

<!-- テーマ t003 2026-11 -->
## Proto

*A Human-Sized Wooden Humanoid Built in One Month*

![主図](images/proto_chair.jpg)
![主図](images/proto_uis.jpg)

*椅子に座るプロト（左）と UiS の展示の前（右）。12 月 9 日*

▶ 動画：未定

人のそばで働くロボットには、怖くない見た目と、すぐに作り直せる体が求められます。
開発者はソフトウェア一筋で、ハードウェアは初めてでした。重力や摩擦で生まれるずれも未知でした。
そこで、自分でのこぎりで切れる木を使い、角のない丸い人型「プロト」を約 1 か月で作りました。
小さなコンピューター 1 台から関節のモーターに指示を送り、動かし方は AI に聞きながら学びました。
12 月 9 日で生後 3 日、上半身が動きます。R-1 の予選にも出ました。今後は UiS で配信し、歩行をめざします。

Robots that work near people need a friendly look and a body that is quick to rebuild.
The developer had worked only in software and had never built hardware; small errors from gravity and friction were new.
So he built Proto, a rounded, human-sized humanoid, from wood he could cut with a saw, in about a month.
One small computer sends commands to the joint motors, and he learned how to move them by asking AI.
On December 9, at three days old, its upper body moved; it also entered an R-1 comedy preliminary, and will learn to walk at UiS.

![副図](images/proto_inside.jpg)

*木の体の中に並ぶ、モーターを動かす基板*

| 生後 3 日 | 約 1 か月 |
|:---:|:---:|
| 12 月 9 日の時点 | 設計から上半身が動くまで |

**ことば / Terms**

- **関節のモーター**　腕や足を曲げ伸ばしする、小さなモーターです。

**メンバー / Members**

高橋純一

**参考 / References**

1. [（要確認）ライブ配信のページ](https://example.com)

<!-- 出典（印刷しない）
- 記録 ← 2026-12-09 高橋さんインタビュー（音声の自動書き起こし）
- 約 1 か月 ← 設計 2 週間と組み立て 2 週間。同インタビューでの本人の発言
- 生後 3 日 ← 写真フォルダ名「高橋さん_プロトくん_生後３日目」（12 月 9 日撮影）と施設の担当者の確認
- R-1 の予選に出た ← 2026-12-14 福島の確認（予選に出場したのみ）
- 上半身だけ動く ← 同インタビューでの本人の発言
- UiS で配信しながら成長を見せる・アルミで作り直す・歩行はこれから ← 同インタビューと施設の担当者の確認（今後 UiS で実証実験として続ける）
- 写真 ← Google ドライブ「高橋さん_プロトくん_生後３日目」の DSC_6243・DSC_6212・DSC_6197。DSC_6212 は奥の人をぼかした
-->
