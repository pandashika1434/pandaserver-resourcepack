# GitHubのフォルダ階層からリソースパックを自動生成する

Minecraft Java版のサーバーリソースパックは、クライアントが **zipファイルのURL** を
ダウンロードする仕組みです。`assets/minecraft/...` のフォルダ階層そのものを
URLに指定しても読み込めません。

そこで、GitHubリポジトリにはフォルダ階層で置き、GitHub Actionsが
pushのたびにzipとSHA-1を自動生成します。

## リポジトリの構成

```text
pandaserver-resourcepack/
├─ map/
│  ├─ pack.mcmeta
│  └─ assets/
│     └─ minecraft/
│        └─ textures/
│           └─ block/
│              └─ white_lined_grass.png
├─ scripts/
│  └─ build_resourcepack.py
├─ .github/
│  └─ workflows/
│     └─ build-resourcepack.yml
└─ dist/                                  ← Actionsが自動生成（手で編集しない）
   ├─ ndschoolmcmap-resourcepack.zip      ← 常に最新版（固定URL）
   ├─ ndschoolmcmap-resourcepack.sha1.txt ← 参考用のSHA-1
   └─ archive/                           ← 置き換え前のzip（SHA-1先頭8桁付き）
```

大事なのは、zipの中身の最上位に `pack.mcmeta` と `assets/` が来ることです。
`map/` フォルダごとzipに入れると読み込めません。このキットのスクリプトは
`map/` の中身だけをzip化します。

## 使い方

1. このキットの `.github/` と `scripts/` をリポジトリのルートへコピーする
2. パックの中身を `map/pack.mcmeta` と `map/assets/...` の形で置いてpushする
3. GitHub Actionsが `dist/` にzipを生成してコミットする
   （置き換え前のzipは `dist/archive/` へ退避される）
4. 建築サーバーの `server.properties` を次の2行にして、**最初に1回だけ**
   サーバーを再起動する

```properties
resource-pack=https://raw.githubusercontent.com/pandashika1434/pandaserver-resourcepack/main/dist/ndschoolmcmap-resourcepack.zip
resource-pack-sha1=
```

## 更新するとき（SHA-1なし運用）

`map/` の中身を編集してpushするだけです。Actionsが固定URLのzipを
差し替えるので、サーバーの設定変更も再起動も要りません。
プレイヤーは次に入り直したときに新しいzipをダウンロードします。

代償として、SHA-1がないとクライアントはキャッシュを使わず
**入るたびにzipを再ダウンロード**します。このパックは約59KBなので
実質問題になりませんが、数MB級に育ったらSHA-1あり運用
（更新のたびに `resource-pack-sha1` を書き換えて再起動）へ
戻すことを検討してください。ダウンロードしたzipの完全性チェックも
なくなる点は承知の上で使ってください（HTTPSでの取得自体は維持されます）。

注意点:

- 既に入っているプレイヤーには自動で配り直されません。入り直すか、
  Lobby→建築サーバーへ移動し直すと新しいパックになります
- raw.githubusercontent.com には最大5分程度のキャッシュ
  （`Cache-Control: max-age=300`）があるため、push直後は
  古いzipが配られることがあります。少し待って入り直してください
- ロールバックしたいときは `dist/archive/` のzipを
  `dist/ndschoolmcmap-resourcepack.zip` へ戻してpushするか、
  `map/` を前の状態へ戻してpushしてください

## ローカルで試す

```bash
python3 scripts/build_resourcepack.py --source map
```

`dist/` にzipとSHA-1ができます。zipは決定的（同じ中身なら同じSHA-1）に
生成されるので、中身が変わっていないのにSHA-1だけ変わることはありません。
