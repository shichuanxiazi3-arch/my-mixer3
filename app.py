import streamlit as st
import os
import subprocess

# 画面設定
st.set_page_config(page_title="音源分離ミキサー", layout="wide")
st.title("🎵 音源分離ミキサー")

# メモリ節約のアナウンス
st.warning("⚠️ 無料サーバーのため、5分以上の長い曲はエラーになることがあります。")

uploaded_file = st.file_uploader("音楽ファイルを選択（mp3 / wav）", type=["mp3", "wav"])

if uploaded_file:
    # ファイル名を短くしてエラーを回避
    input_path = "in.mp3"
    with open(input_path, "wb") as f:
        f.write(uploaded_file.getbuffer())

    if st.button("分離を開始する"):
        with st.spinner("軽量モードで分離中..."):
            # 【ここが重要】
            # --two-stems vocals: 声とそれ以外のみに絞る
            # -n mdx_extra_q: 精度を少し下げてメモリ消費を大幅に抑えるモデル
            cmd = ["python3", "-m", "demucs.separate", "--two-stems", "vocals", "-n", "mdx_extra_q", input_path]
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode != 0:
                st.error("メモリ不足で停止しました。もっと短いファイルで試してください。")
                st.expander("エラー詳細").text(result.stderr)
            else:
                st.success("分離完了！")

        # 出力先の確認
        path = "separated/mdx_extra_q/in/"
        
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("🎤 ボーカル")
            if os.path.exists(f"{path}vocals.wav"):
                st.audio(f"{path}vocals.wav")

        with col2:
            st.subheader("🎸 バッキング（コーラス込）")
            if os.path.exists(f"{path}no_vocals.wav"):
                st.audio(f"{path}no_vocals.wav")