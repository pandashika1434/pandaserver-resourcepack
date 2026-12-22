# 導入手順（SHA-1なし・固定URL運用）

このzipの中身は、現在の公開zip（SHA-1: 3cc05da7...）を展開した `map/` と、
GitHub Actionsのワークフロー、生成済みの `dist/` です。
生成済みzipの中身が現在の公開zipと全ファイル一致することを確認済みです。

## 1. GitHubリポジトリへ入れてpushする

PowerShellで:

```powershell
git clone https://github.com/pandashika1434/pandaserver-resourcepack.git
cd pandaserver-resourcepack
```

このzipを展開し、中身（`.github`、`scripts`、`map`、`dist`、`README.md`、
`SETUP.md`）をリポジトリのルートへコピーしてから:

```powershell
git status
git add .github scripts map dist README.md SETUP.md
git commit -m "Build resource pack from map/ with GitHub Actions"
git push
```

ルートにある旧 `ndschoolmcmap-resourcepack.zip` は、サーバー側の切り替えが
終わるまで消さないでください（今のサーバーがまだそれを参照しています）。

## 2. GitHub Actionsの成功を確認する

リポジトリの **Actions** タブで「Build resource pack」が成功（緑のチェック）に
なっていることを確認します。`dist/` は生成済みの状態で入れてあるので、
初回はbotの追加コミットがなくても正常です。

pushで403エラーになる場合は、リポジトリの
**Settings → Actions → General → Workflow permissions** を
「Read and write permissions」にして保存し、Actionsタブから再実行してください。

次のURLがダウンロードできることも確認します:

```text
https://raw.githubusercontent.com/pandashika1434/pandaserver-resourcepack/main/dist/ndschoolmcmap-resourcepack.zip
```

## 3. Altareの建築サーバーを1回だけ切り替える

まず現在の起動コマンドを控えます（再起動時に同じものを使うため）:

```bash
for p in $(pgrep java); do echo "== $p $(readlink /proc/$p/cwd)"; tr '\0' ' ' < /proc/$p/cmdline; echo; done
grep -E '^resource-pack' ~/minecraft-test/04_survival/server.properties
```

建築サーバーだけ止めます:

```bash
tmux send-keys -t mc-server1 "stop" Enter
tmux ls
```

`mc-server1` が消えたら、設定を書き換えます:

```bash
cd ~/minecraft-test/04_survival
cp server.properties server.properties.bak-20261222
sed -i -E 's|^resource-pack=.*|resource-pack=https://raw.githubusercontent.com/pandashika1434/pandaserver-resourcepack/main/dist/ndschoolmcmap-resourcepack.zip|; s|^resource-pack-sha1=.*|resource-pack-sha1=|' server.properties
grep -E '^resource-pack' server.properties
```

`resource-pack-sha1=` が空になっていることを確認して、控えた起動コマンドで
再起動します。jar名が分からない場合は `ls *.jar` で確認してください。
例（ヒープとjar名は実際のものに合わせる）:

```bash
tmux new-session -d -s mc-server1 "cd ~/minecraft-test/04_survival && exec java -Xms1G -Xmx1408M -XX:+UseG1GC -Dfile.encoding=UTF-8 -jar paper-1.21.8-60.jar nogui >>~/minecraft-test/survival-console.log 2>&1"
sleep 20
tail -n 50 ~/minecraft-test/survival-console.log
```

`Done` が出たら、`mc.pandashika1434.loc.cc` から入って
Lobby→建築サーバーへ移動し、パックが適用されることを確認します。

## 4. 以後の更新（再起動なし）

1. `map/` の中身を編集してcommit・pushする
2. Actionsが成功するのを待つ（旧zipは `dist/archive/` へ自動退避）
3. raw配信のキャッシュで最大5分ほど遅れる場合があるので、少し待つ
4. サーバーへ入り直すか、Lobby→建築サーバーへ移動し直す

サーバーの再起動も `server.properties` の変更も不要です。
既に入っているプレイヤーには自動で配り直されません。

## 5. 後片付け（任意）

切り替えと更新テストが確認できたら、ルートの旧zip
（`ndschoolmcmap-resourcepack.zip`、`ndschoolmcmap-resourcepack_old261222.zip`）は
削除して構いません。履歴と `dist/archive/` に残ります。
