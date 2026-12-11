# Index

`tools/build_index.py` が `simulators/*.toml` から生成します。手で編集しないでください。

| simulator | 何をするか | 検証 | adapter | 入手 |
|---|---|---|---|---|
| [BEACH](#beach) (`beach`) | 三角形メッシュで表した物体表面の帯電を、境界要素法の電場と荷電粒子の追跡で求める（BEM + 電荷蓄積） | tested | upstream | public |
| [DRIFT](#drift) (`drift`) | 帯電ダスト粒子の放出・飛翔・衝突を、与えた場の中で時間正方向に追うテスト粒子シミュレーター | experimental | upstream | public |
| [MPIEMSES3D](#emses) (`emses`) | OhHelp で負荷分散する 3 次元の電磁・静電粒子（PIC）シミュレーションで、宇宙機・天体表面とプラズマの相互作用を解く | tested | upstream | private |
| [GRAIN](#grain) (`grain`) | 月面レゴリスのような微粒子の層を 3 次元の個別要素法（DEM）で堆積させ、充填構造と接触帯電を求める | tested | upstream | public |

## beach

**BEACH** — 三角形メッシュで表した物体表面の帯電を、境界要素法の電場と荷電粒子の追跡で求める（BEM + 電荷蓄積）

- source: https://github.com/Nkzono99/BEACH（public、license: Apache-2.0）
- package: `beach-bem>=4.6.1`（adapter: upstream、runops >=2.13、実行ファイル `beach`）
- `runo new --continue`: 対応、入力検査（`check_inputs`）: なし
- 検証: **tested**（確認した版 4.6.1）

使える問い:

- 月面レゴリス粒子、岩、探査機などの表面の帯電の時間発展と、平衡に近い表面電位
- 光電子・二次電子放出、浮遊導体、x・y 周期セルを含む表面帯電
- 外部シースモデル（sheath-model）と接続した、日照面・日周変化のある月面の帯電

向かない用途・制約:

- プラズマ自身の空間電荷が作る電場（場は表面電荷だけから求めるテスト粒子法）
- 磁場の時間変化や電磁波を伴う現象

根拠:

- L1/L2 の自動テストと物理契約テスト（GitHub Actions の portable-l2、physics-contracts）
- リリース前の物理ゲート（make test-physics-release）
- runops adapter のテスト（tests/python/tooling/test_runops_adapter.py）

## drift

**DRIFT** — 帯電ダスト粒子の放出・飛翔・衝突を、与えた場の中で時間正方向に追うテスト粒子シミュレーター

- source: https://github.com/Nkzono99/DRIFT（public、license: Apache-2.0）
- package: `drift-simulator @ git+https://github.com/Nkzono99/DRIFT@v0.2.0`（adapter: upstream、runops >=2.13、実行ファイル `drift-sim`。package では入らず、build して path を指定する）
- `runo new --continue`: 非対応、入力検査（`check_inputs`）: あり
- 検証: **experimental**（確認した版 0.2.0）

使える問い:

- EMSES などが出した電場の中での、帯電ダストの放出から衝突・脱出までの軌道と統計
- 帯電モデル（平衡、電流バランス、確率的）や放出分布の違いが輸送に与える影響

向かない用途・制約:

- ダストがプラズマや場に与える影響（場は与えたまま変えない）
- 実ケースの物理検証はまだ途中（リポジトリの計画書を参照）
- pip では Python 側だけが入り、drift-sim（Fortran 本体）は入らない。DRIFT の checkout で build し、runops.toml の executable にその path を書く
- drift-sim は途中から再開できないので、runo new --continue は使えない

根拠:

- runops adapter のテスト（tests/test_runops_adapter.py）

## emses

**MPIEMSES3D** — OhHelp で負荷分散する 3 次元の電磁・静電粒子（PIC）シミュレーションで、宇宙機・天体表面とプラズマの相互作用を解く

- source: https://github.com/CS12-Laboratory/MPIEMSES3D（private、license: 本体はリポジトリの LICENSE を参照（一部は不明確）、adapter の mpiemses3d-tools は MIT）
- package: `mpiemses3d-tools>=4.29.0`（adapter: upstream、runops >=2.13、実行ファイル `mpiemses3D`。package では入らず、build して path を指定する）
- `runo new --continue`: 対応、入力検査（`check_inputs`）: あり
- 検証: **tested**（確認した版 4.29.0）

使える問い:

- 宇宙機や月面の地形・縦孔のまわりのプラズマ構造と表面帯電（導体・誘電体）
- 光電子シース、太陽風との相互作用、局所磁場のある環境
- DRIFT などのテスト粒子計算に渡す電場・プラズマの場

向かない用途・制約:

- 物体の内部の物理（物体は境界条件として扱う）
- 格子より小さいダスト粒子の個々の軌道（EMSES の場を DRIFT に渡す）

根拠:

- Miyake and Usui (2009), Phys. Plasmas 16, 062904, doi:10.1063/1.3147922
- 統合テストとベンチマーク（リポジトリ内の test/integration、CS12-Laboratory/EMSES-benchmarks）

## grain

**GRAIN** — 月面レゴリスのような微粒子の層を 3 次元の個別要素法（DEM）で堆積させ、充填構造と接触帯電を求める

- source: https://github.com/Nkzono99/GRAIN（public、license: MPL-2.0 AND MIT AND Apache-2.0 AND LicenseRef-NIST-Data）
- package: `grain-dem @ git+https://github.com/Nkzono99/GRAIN.git@v0.5.0`（adapter: upstream、runops >=2.13、実行ファイル `grain-sim`。package では入らず、build して path を指定する）
- `runo new --continue`: 対応、入力検査（`check_inputs`）: なし
- 検証: **tested**（確認した版 0.5.0）

使える問い:

- 球・球集合・CT 由来の level-set 剛体の堆積、振動、付着を含む粒子層の充填構造
- 接触帯電（donor-acceptor モデル）と Coulomb 力を含む粒子層
- BEACH の case に渡す不規則な粒子配置の生成

向かない用途・制約:

- 流体やプラズマとの連成
- 球集合と level-set 剛体の機能は実験的（制約は docs/guide の各ページ）

根拠:

- 検証の要約 https://github.com/Nkzono99/GRAIN/blob/main/docs/validation.md
- GitHub Actions の debug/release、CLI 契約、Python、runops の各テスト
