# Streamlit × Gemini で作るAIライティングツール — コード完全解説

## 全体の構造：たった1ファイルで動く

このアプリは `app.py` 1ファイルだけで完結しています。フレームワークやルーティング設定は不要で、Streamlit が「上から順に読んで画面を描く」という仕組みを使っています。

大きく分けると4つのブロックです。

```
① 初期設定・スタイル
② サイドバー（ナビゲーション）
③ Gemini API ヘルパー関数
④ 各ツールのUI（5本のif/elif）
```

---

## ① 初期設定（1〜22行目）

```python
load_dotenv()  # .env ファイルを読み込む
```

`load_dotenv()` を呼ぶと、`.env` に書いた `GEMINI_API_KEY=AIza...` が環境変数として使えるようになります。アプリ起動時に一度だけ実行されます。

```python
st.set_page_config(
    page_title="AI ライティングツール",
    layout="wide",           # 画面を広く使う
    initial_sidebar_state="expanded",
)
```

`st.set_page_config` はブラウザのタブタイトルやレイアウトを決める設定で、**必ずファイルの先頭に置く**ルールがあります。

その後の `st.markdown("""<style>...</style>""")` はCSSを直接流し込んでいます。Streamlit の標準デザインを上書きするための裏技的な書き方です。

---

## ② サイドバー（24〜61行目）

```python
with st.sidebar:
    api_key = st.text_input("🔑 Gemini API Key", type="password")
    model_name = st.selectbox("🤖 モデル", ["gemini-2.5-flash", ...])
    selected = st.radio("ツールを選択", list(TOOLS.keys()))
    tool = TOOLS[selected]  # 例: "blog", "email", "summary" ...
```

`with st.sidebar:` ブロックの中身はすべて左サイドバーに表示されます。

重要なのが `TOOLS` という辞書です。

```python
TOOLS = {
    "📝 ブログ記事作成": "blog",
    "📧 メール返信作成": "email",
    "📋 文章要約":       "summary",
    "✏️ 文章校正":       "proofread",
    "📱 SNS投稿生成":    "sns",
}
```

画面に表示するラベル（キー）と、内部で使う短い識別子（バリュー）を対応させています。`tool` 変数には `"blog"` や `"email"` といった短い文字列が入り、これが④のルーティングに使われます。

---

## ③ Gemini APIヘルパー関数（65〜84行目）

アプリ全体で使い回す3つの小さな関数です。

### `get_model()` — モデルを準備する

```python
def get_model():
    if not api_key:
        st.error("APIキーを入力してください")
        st.stop()          # ← ここで処理を止める
    genai.configure(api_key=api_key)
    return genai.GenerativeModel(model_name)
```

`st.stop()` はStreamlit特有の命令で、「ここ以降の処理をやめて画面を表示する」という意味です。APIキーがないまま生成ボタンを押されたときの安全装置です。

### `stream_content(prompt)` — テキストをストリーミング生成する

```python
def stream_content(prompt: str):
    model = get_model()
    for chunk in model.generate_content(prompt, stream=True):
        if chunk.text:
            yield chunk.text   # ← 少しずつ返す（ジェネレータ）
```

`stream=True` にすることで、全文生成を待たずに**文字が届くたびに画面に表示**できます。`yield` を使っているのでこの関数はジェネレータです。呼び出し側の `st.write_stream()` がこのジェネレータを受け取り、タイピング風のアニメーションで表示してくれます。

### `save_button(data, filename)` — 保存ボタン

```python
def save_button(data: str, filename: str):
    st.download_button("💾 テキストとして保存", data=data, file_name=filename)
```

生成結果をテキストファイルとしてダウンロードできるボタンを1行で出します。

---

## ④ 各ツールのUI（88行目〜）

5つのツールはすべて同じパターンで書かれています。

```python
if tool == "blog":
    # 1. 入力フォームを描く
    topic = st.text_input("記事のトピック")
    tone  = st.selectbox("文体", [...])

    # 2. ボタンが押されたら
    if st.button("✨ 記事を生成"):

        # 3. プロンプトを組み立てる
        prompt = f"""あなたはプロのブログライターです。
        【トピック】{topic}
        【文体】{tone} ..."""

        # 4. ストリーミングで表示
        result = st.write_stream(stream_content(prompt))

        # 5. 保存ボタンを出す
        if result:
            save_button(result, "blog_article.txt")

elif tool == "email":
    # 同じパターンの繰り返し...
```

**プロンプトエンジニアリング**がこのアプリの核心です。ユーザーがフォームで選んだ設定（トーン・文字数・言語など）をすべてプロンプト文字列に埋め込み、Gemini への指示として渡しています。

---

## データの流れまとめ

```
ユーザーが入力
    ↓
サイドバーの tool 変数でルーティング
    ↓
各ツールブロックでプロンプト文字列を組み立て
    ↓
stream_content(prompt) → Gemini API へ送信
    ↓
st.write_stream() → 画面にリアルタイム表示
    ↓
save_button() → .txt ダウンロード
```

Streamlit はボタンを押すたびに**ファイル全体を上から再実行**する仕組みです。変数の値はその都度ウィジェットから読み直されるため、セッション状態を意識せずシンプルに書けています。
