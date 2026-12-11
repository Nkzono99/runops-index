# runops-index

[runops](https://github.com/Nkzono99/runops) で運用できるシミュレータの索引です。どのシミュレータが
何に使えて、どこまで検証されていて、どの package が runops の adapter を持つかを 1 か所にまとめます。
一覧は [INDEX.md](INDEX.md) です。`runo init NAME`（runops 2.14 以降）は `simulators/NAME.toml` を読み、
`[adapter]` の package と実行ファイルを `runops.toml` に書きます。

エージェントは、計算の相談を受けたらまず INDEX.md を読み、問いに合うシミュレータと、その検証の
程度を確かめてから選びます。研究に使う計算では、`tested` 以上のものを使います。

## 構成

```text
simulators/<name>.toml   1 シミュレータ 1 ファイル。<name> は runops.toml の adapter 名
adapters/<name>/         外部のシミュレータのために、この索引で用意した adapter だけの package
INDEX.md                 simulators/ から生成した一覧（tools/build_index.py）
```

## 項目

| key | 内容 |
|---|---|
| `name`, `title`, `summary` | adapter 名、表示名、何をするかの 1 文 |
| `use_for`, `not_for` | 答えられる問いと、向かない用途・既知の制約 |
| `source`, `docs`, `access`, `license` | 入手先、文書、`public` / `private`（private は権限のある人だけが入手できる）、license |
| `[adapter].package` | runops の adapter（`runops.adapters` entry point）を含む package の pip 指定 |
| `[adapter].provided_by` | `upstream`（シミュレータ自身の package）か `index`（この索引の `adapters/<name>/`） |
| `[adapter].runops` | adapter が前提とする runops の版 |
| `[adapter].executable`, `ships_executable` | 実行ファイル名と、package を入れるとその実行ファイルも入るか。`false` なら `runo init` は `resolver_mode = "local_executable"` を書き、build した実行ファイルの path を指定するよう案内する |
| `[adapter].continue`, `checks_inputs` | `runo new --continue` の対応、入力検査（`check_inputs`）の有無 |
| `[verification].level` | 下の 3 段階 |
| `[verification].tested_versions` | adapter と組み合わせて確かめたシミュレータの版 |
| `[verification].evidence` | 検証の根拠（論文、検証文書、テスト） |

## 検証の段階

| level | 条件 |
|---|---|
| `experimental` | adapter があり、runops で run を作れることを確かめた |
| `tested` | シミュレータに自動テストがあり、adapter にもテストがある。根拠を `evidence` に書く |
| `validated` | 解析解、ベンチマーク、公表された結果との比較で物理を検証した。根拠となる文書や論文を `evidence` に書く |

エージェントが新しく足す項目は `experimental` から始めます。`tested` 以上に上げるのは、根拠を
確かめた人が pull request で行います。

## 外部のシミュレータを使う

自分たちで開発していないシミュレータでも、adapter だけをこの索引の `adapters/<name>/` に
package として置けば runops で運用できます（`provided_by = "index"`）。その場合は、adapter を
確かめた上流の版を `tested_versions` に書き、adapter の `collect_provenance` で実行ファイルの版を
manifest に残します。インストールは
`pip install "runops-adapter-<name> @ git+https://github.com/Nkzono99/runops-index.git#subdirectory=adapters/<name>"`
の形になります。adapter の書き方は runops の [adapter ガイド](https://github.com/Nkzono99/runops/blob/main/docs/adapter.md)にあります。

## 更新

```bash
python3 tools/build_index.py          # INDEX.md を作り直す
python3 tools/build_index.py --check  # 項目の検査（CI でも実行）
```
