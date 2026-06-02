import os
import streamlit as st
from google import genai
from google.genai import types

# 画面のタイトル設定
st.title("🧩 ASD ⇄ NT 相互翻訳シミュレーター")
st.caption("ASD（自閉スペクトラム症）とNT（定型発達）の言葉のギャップを埋める試作品です。")

# 1. APIキーの設定（環境変数または画面からの入力）
# 安全のため、実際の運用では環境変数から読み込むか、バックエンドで処理してください。
api_key = st.sidebar.text_input("Gemini API Key を入力してください", type="password")

# 2. 翻訳設定の入力 UI
direction = st.radio(
    "翻訳の方向を選択してください：",
    ("NT（定型発達） ➔ ASD（自閉スペクトラム症）", "ASD（自閉スペクトラム症） ➔ NT（定型発達）")
)

user_input = st.text_area("翻訳したい言葉を入力してください：", placeholder="（例）これ、適当にやっておいて。 / あなたの意見は非効率です。")

# 3. 翻訳の実行ボタン
if st.button("翻訳する"):
    if not api_key:
        st.error("左側のサイドバーに Gemini API Key を入力してください。")
    elif not user_input.strip():
        st.warning("テキストを入力してください。")
    else:
        with st.spinner("AIが翻訳中..."):
            try:
                # クライアントの初期化
                client = genai.Client(api_key=api_key)
                
                # 翻訳の方向に応じた指示文（プロンプト）の切り替え
                if direction == "NT（定型発達） ➔ ASD（自閉スペクトラム症）":
                    system_instruction = """
                    あなたはASDとNTの間のコミュニケーションを円滑にする専門カウンセラーです。
                    NT（定型発達）の発言を受け取り、ASD（自閉スペクトラム症）の人に誤解なく伝わるように翻訳してください。
                    
                    【翻訳ルール】
                    1. 曖昧な表現（適当に、適度に、適当な時間など）を排除し、数値や具体的な行動に置き換える。
                    2. 「言わなくてもわかること（暗黙の了解）」をすべて言語化する。
                    3. 優先順位や期限を明確にする。
                    """
                else:
                    system_instruction = """
                    あなたはASDとNTの間のコミュニケーションを円滑にする専門カウンセラーです。
                    ASD（自閉スペクトラム症）の発言を受け取り、NT（定型発達）の人に角が立たないように翻訳してください。
                    
                    【翻訳ルール】
                    1. 事実の指摘がストレートすぎて攻撃的に聞こえる部分を緩和する。
                    2. 感謝、配慮、クッション言葉（恐れ入りますが、など）を適切に補う。
                    3. 発言の背景にある「悪気のない純粋な意図」が伝わるようにする。
                    """
                
                # 共通の出力フォーマット指示
                system_instruction += """
                必ず以下の【出力フォーマット】の通りに3つのセクションで出力してください。余計な挨拶は不要です。
                
                【出力フォーマット】
                ■ 元の発言に隠された意図・背景
                （ここに解説を記述）
                
                ■ 相手に伝わる翻訳
                （ここに具体的な翻訳文を記述）
                
                ■ コミュニケーションのアドバイス
                （ここに今後の注意点を記述）
                """

                # Gemini APIの呼び出し (軽量・高速な gemini-2.5-flash を使用)
                response = client.models.generate_content(
                    model='gemini-2.5-flash',
                    contents=user_input,
                    config=types.GenerateContentConfig(
                        system_instruction=system_instruction,
                        temperature=0.3, # 出力のブレを抑えて安定させる
                    ),
                )
                
                # 結果の表示
                st.success("翻訳が完了しました！")
                st.markdown(response.text)
                
            except Exception as e:
                st.error(f"エラーが発生しました: {e}")