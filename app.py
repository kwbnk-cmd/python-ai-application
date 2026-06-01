import os
import streamlit as st
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()

st.set_page_config(
    page_title="AI ライティングツール",
    page_icon="✍️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    [data-testid="stSidebar"] { min-width: 260px; max-width: 260px; }
    .tool-title { font-size: 1.8rem; font-weight: 700; margin-bottom: 0.3rem; }
    .tool-desc  { color: #777; margin-bottom: 1.5rem; font-size: 0.95rem; }
    .stDownloadButton button { width: 100%; }
</style>
""", unsafe_allow_html=True)

# ── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ✍️ AI Writing Tool")
    st.markdown("---")

    api_key = st.text_input(
        "🔑 Gemini API Key",
        value=os.getenv("GEMINI_API_KEY", ""),
        type="password",
        placeholder="AIza...",
        help="Google AI Studio で取得したAPIキーを入力してください",
    )

    model_name = st.selectbox(
        "🤖 モデル",
        ["gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-pro"],
        help="2.5-flash: 最新・高品質（推奨） / 2.0-flash: 高速・高品質",
    )

    st.markdown("---")
    st.markdown("### 🛠️ ツール")

    TOOLS = {
        "📝 ブログ記事作成":  "blog",
        "📧 メール返信作成":  "email",
        "📋 文章要約":        "summary",
        "✏️ 文章校正":        "proofread",
        "📱 SNS投稿生成":     "sns",
    }

    selected = st.radio("ツールを選択", list(TOOLS.keys()), label_visibility="collapsed")
    tool = TOOLS[selected]

    st.markdown("---")
    st.markdown(
        '<p style="text-align:center;color:#aaa;font-size:11px;">Powered by Google Gemini</p>',
        unsafe_allow_html=True,
    )


# ── Gemini helpers ────────────────────────────────────────────────────────────
def get_model():
    if not api_key:
        st.error("⚠️ サイドバーに Gemini API キーを入力してください。")
        st.stop()
    genai.configure(api_key=api_key)
    return genai.GenerativeModel(model_name)


def stream_content(prompt: str):
    model = get_model()
    try:
        for chunk in model.generate_content(prompt, stream=True):
            if chunk.text:
                yield chunk.text
    except Exception as e:
        yield f"\n\n⚠️ エラーが発生しました: {e}"


def save_button(data: str, filename: str):
    st.download_button("💾 テキストとして保存", data=data, file_name=filename, mime="text/plain")


# ── 1. ブログ記事作成 ─────────────────────────────────────────────────────────
if tool == "blog":
    st.markdown('<div class="tool-title">📝 ブログ記事作成</div>', unsafe_allow_html=True)
    st.markdown('<div class="tool-desc">トピックや条件を入力して、読みやすいブログ記事を自動生成します。</div>', unsafe_allow_html=True)

    col1, col2 = st.columns([3, 2])

    with col1:
        topic = st.text_input("📌 記事のトピック *", placeholder="例: Pythonで始める機械学習入門")
        keywords = st.text_input("🔍 SEOキーワード（カンマ区切り）", placeholder="例: Python, 機械学習, 入門")
        target = st.text_input("👥 対象読者", placeholder="例: プログラミング初心者、エンジニア")
        notes = st.text_area("📝 追加の指示", placeholder="例: 具体的な例を多く含めてください", height=80)

    with col2:
        tone = st.selectbox("🎨 文体・トーン", ["わかりやすく丁寧", "カジュアル・フレンドリー", "フォーマル・専門的", "エンタメ・楽しい"])
        word_count = st.select_slider("📏 文字数の目安", ["500字", "800字", "1000字", "1500字", "2000字", "3000字"], value="1000字")
        with_headings = st.checkbox("見出し構成（H2/H3）を含める", value=True)
        with_meta = st.checkbox("メタディスクリプションを生成", value=True)

    if st.button("✨ 記事を生成", type="primary", use_container_width=True):
        if not topic:
            st.warning("トピックを入力してください。")
        else:
            prompt = f"""あなたはプロのブログライターです。以下の条件でブログ記事を作成してください。

【トピック】{topic}
【対象読者】{target or "一般読者"}
【キーワード】{keywords or "なし"}
【文体・トーン】{tone}
【文字数の目安】{word_count}
【見出し構成（H2/H3）】{"含める" if with_headings else "含めない"}
【追加指示】{notes or "なし"}

読者にとって価値があり、読みやすく、SEOに効果的な記事を書いてください。
{"記事の最後に150文字程度のメタディスクリプションも追加してください。" if with_meta else ""}
"""
            st.markdown("---")
            st.markdown("### 生成された記事")
            result = st.write_stream(stream_content(prompt))
            if result:
                save_button(result, f"blog_{topic[:20]}.txt")


# ── 2. メール返信作成 ─────────────────────────────────────────────────────────
elif tool == "email":
    st.markdown('<div class="tool-title">📧 メール返信作成</div>', unsafe_allow_html=True)
    st.markdown('<div class="tool-desc">受信メールと返信の意図を入力すると、適切なメール文を自動作成します。</div>', unsafe_allow_html=True)

    col1, col2 = st.columns([3, 2])

    with col1:
        received = st.text_area("📨 受信したメールの内容 *", placeholder="受信メールの本文を貼り付けてください...", height=220)
        intent = st.text_area("💡 返信の意図・要点", placeholder="例: 承諾する / 日程を再調整したい / 丁重にお断りする", height=80)

    with col2:
        email_tone = st.selectbox("🎨 メールのトーン", ["ビジネス丁寧", "フォーマル", "カジュアル", "感謝を伝える", "謝罪する"])
        lang = st.selectbox("📝 言語スタイル", ["日本語（敬語）", "日本語（カジュアル）", "英語（フォーマル）", "英語（カジュアル）"])
        with_greeting = st.checkbox("冒頭の挨拶を含める", value=True)
        with_closing = st.checkbox("末尾の締め文を含める", value=True)
        sender = st.text_input("✍️ 署名（お名前）", placeholder="山田 太郎")

    if st.button("✨ 返信を生成", type="primary", use_container_width=True):
        if not received:
            st.warning("受信メールの内容を入力してください。")
        else:
            prompt = f"""あなたはビジネスメールの専門家です。以下の条件でメール返信文を作成してください。

【受信したメール】
{received}

【返信の意図・要点】{intent or "適切に返信する"}
【トーン】{email_tone}
【言語スタイル】{lang}
【冒頭の挨拶】{"含める" if with_greeting else "省略"}
【末尾の締め文】{"含める" if with_closing else "省略"}
{"【署名】" + sender if sender else ""}

自然で読みやすく、目的を明確に伝えるメール文を作成してください。
"""
            st.markdown("---")
            st.markdown("### 生成されたメール返信")
            result = st.write_stream(stream_content(prompt))
            if result:
                save_button(result, "email_reply.txt")


# ── 3. 文章要約 ───────────────────────────────────────────────────────────────
elif tool == "summary":
    st.markdown('<div class="tool-title">📋 文章要約</div>', unsafe_allow_html=True)
    st.markdown('<div class="tool-desc">長い文章を入力すると、要点をまとめた要約を自動生成します。</div>', unsafe_allow_html=True)

    input_text = st.text_area("📄 要約したい文章 *", placeholder="要約したい文章を貼り付けてください...", height=260)

    col1, col2, col3 = st.columns(3)
    with col1:
        length = st.selectbox("📏 要約の長さ", ["3文以内（超簡潔）", "5〜7文（簡潔）", "10〜15文（標準）", "詳細（段落形式）"])
    with col2:
        fmt = st.selectbox("📋 出力形式", ["段落文章", "箇条書き（・）", "番号付きリスト", "見出し＋箇条書き"])
    with col3:
        focus = st.selectbox("🎯 重点", ["バランスよく全体", "主要な事実・データ", "結論・意見", "行動・アクション項目"])

    extra = st.text_input("追加要件", placeholder="例: 専門用語を平易な言葉に換えてください")

    if st.button("✨ 要約を生成", type="primary", use_container_width=True):
        if not input_text:
            st.warning("要約したい文章を入力してください。")
        elif len(input_text) < 50:
            st.warning("文章が短すぎます。もう少し長い文章を入力してください。")
        else:
            st.info(f"入力文字数: {len(input_text):,} 文字")
            prompt = f"""以下の文章を要約してください。

【文章】
{input_text}

【条件】
- 長さ: {length}
- 出力形式: {fmt}
- 重点: {focus}
{"- 追加要件: " + extra if extra else ""}

原文の意図を保ちながら、明確で読みやすい要約を作成してください。
"""
            st.markdown("---")
            st.markdown("### 要約結果")
            result = st.write_stream(stream_content(prompt))
            if result:
                save_button(result, "summary.txt")


# ── 4. 文章校正 ───────────────────────────────────────────────────────────────
elif tool == "proofread":
    st.markdown('<div class="tool-title">✏️ 文章校正</div>', unsafe_allow_html=True)
    st.markdown('<div class="tool-desc">誤字・脱字、文法ミス、表現の問題を検出して修正案と校正済み文章を提示します。</div>', unsafe_allow_html=True)

    input_text = st.text_area("📄 校正したい文章 *", placeholder="校正したい文章を貼り付けてください...", height=250)

    col1, col2 = st.columns(2)
    with col1:
        level = st.selectbox("🔍 校正レベル", ["基本（誤字・脱字のみ）", "標準（文法・表現も含む）", "詳細（読みやすさも改善）", "プロ（全面的な品質向上）"])
        style = st.selectbox("📝 文章スタイル", ["原文スタイルを維持", "ビジネス文書向け", "ブログ・Web向け", "学術・論文向け"])
    with col2:
        show_diff = st.checkbox("変更箇所を明示する", value=True)
        show_reason = st.checkbox("修正理由を説明する", value=False)
        strict = st.checkbox("意味を厳密に保持する", value=True)

    if st.button("✨ 文章を校正", type="primary", use_container_width=True):
        if not input_text:
            st.warning("校正したい文章を入力してください。")
        else:
            prompt = f"""あなたはプロの校正者です。以下の文章を校正してください。

【校正する文章】
{input_text}

【条件】
- 校正レベル: {level}
- 文章スタイル: {style}
- 意味の保持: {"厳密に保持する" if strict else "改善のために変更可"}
{"- 変更箇所を【修正前】→【修正後】の形式で明示する" if show_diff else ""}
{"- 各修正の理由を簡潔に説明する" if show_reason else ""}

最後に校正済みの完全な文章を「【校正済み文章】」セクションとして提示してください。
"""
            st.markdown("---")
            result = st.write_stream(stream_content(prompt))
            if result:
                save_button(result, "proofread_result.txt")


# ── 5. SNS投稿生成 ────────────────────────────────────────────────────────────
elif tool == "sns":
    st.markdown('<div class="tool-title">📱 SNS投稿生成</div>', unsafe_allow_html=True)
    st.markdown('<div class="tool-desc">内容を入力して、各SNSの特性に最適化された投稿文を一括生成します。</div>', unsafe_allow_html=True)

    col1, col2 = st.columns([3, 2])

    with col1:
        content = st.text_area("📌 投稿したい内容・テーマ *", placeholder="例: 新しいブログ記事を書いた。Pythonで機械学習を始める方法について初心者向けに解説した。", height=130)
        source = st.text_area("📄 元の文章（任意）", placeholder="ブログ記事など長文があれば貼り付けてください（SNS用に要約して使用）", height=100)

    with col2:
        platforms = st.multiselect(
            "📲 プラットフォーム *",
            ["X（Twitter）", "Instagram", "LinkedIn", "Facebook", "Threads"],
            default=["X（Twitter）", "Instagram"],
        )
        sns_tone = st.selectbox("🎨 投稿のトーン", ["フレンドリー・親しみやすい", "プロフェッショナル", "インスパイア・モチベーション", "情報提供・教育的", "エンタメ・楽しい"])
        add_hashtags = st.checkbox("ハッシュタグを追加", value=True)
        add_emoji = st.checkbox("絵文字を追加", value=True)
        add_cta = st.checkbox("CTA（行動喚起）を追加", value=False)

    if st.button("✨ 投稿を生成", type="primary", use_container_width=True):
        if not content:
            st.warning("投稿したい内容を入力してください。")
        elif not platforms:
            st.warning("プラットフォームを1つ以上選択してください。")
        else:
            prompt = f"""あなたはSNSマーケティングの専門家です。以下の条件でSNS投稿文を作成してください。

【投稿内容・テーマ】
{content}

{"【元の文章】" + chr(10) + source + chr(10) if source else ""}
【対象プラットフォームと文字数制限】
{"- X（Twitter）: 140文字以内" if "X（Twitter）" in platforms else ""}
{"- Instagram: 最大2,200文字（改行を活用）" if "Instagram" in platforms else ""}
{"- LinkedIn: プロフェッショナルな長文可（1,300文字程度）" if "LinkedIn" in platforms else ""}
{"- Facebook: 中程度の長さ（400〜800文字）" if "Facebook" in platforms else ""}
{"- Threads: 500文字以内" if "Threads" in platforms else ""}

【トーン】{sns_tone}
【ハッシュタグ】{"各プラットフォームに適切なものを追加" if add_hashtags else "不要"}
【絵文字】{"適切に使用" if add_emoji else "使用しない"}
【CTA（行動喚起）】{"プロフィールリンクへの誘導などを含める" if add_cta else "不要"}

各プラットフォーム名を見出しにして、それぞれの投稿文を作成してください。
"""
            st.markdown("---")
            st.markdown("### 生成されたSNS投稿")
            result = st.write_stream(stream_content(prompt))
            if result:
                save_button(result, "sns_posts.txt")
