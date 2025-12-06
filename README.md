# NanoBanana Pro (画像生成アプリ)

Google Gemini API (Gemini 3 Pro) を利用した、MacOS用デスクトップ画像生成アプリケーションです。
高画質・多機能な画像生成を、シンプルで使いやすいUIで提供します。

<img width="600" alt="スクリーンショット" src="https://via.placeholder.com/600x400?text=App+Screenshot+Here">
<!-- 必要に応じてスクリーンショット画像を配置してください -->

## 特徴
*   **最新AIモデル**: `gemini-3-pro-image-preview` (Nano Banana Pro) モデルを使用。
*   **画質選択**: 1K / 2K (デフォルト) / 4K の解像度を選択可能。
*   **アスペクト比選択**: 1:1, 4:3, 3:4, 16:9, 9:16 など多様な比率に対応。
*   **参照画像**: 最大3枚の画像を参考にして生成が可能。
*   **安全・清潔**: 仮想環境 (`.venv`) で動作するためシステムを汚しません。APIキーは保存されずセキュアです。

## 必要要件
*   **OS**: macOS
*   **Python**: バージョン 3.11 以上
    *   インストール確認: ターミナルで `python3 --version`
    *   Homebrewでのインストール推奨: `brew install python`

## インストールと起動

### macOS / Linux
1.  ターミナルで `run_app.command` (Linuxの場合は `bash run_app.command` として実行許可が必要かもしれません) を実行します。
    ```bash
    ./run_app.command
    ```

### Windows
1.  フォルダ内の **`run_app_windows.bat`** をダブルクリックします。
    *   コマンドプロンプトが開き、セットアップと起動が自動で行われます。

3.  初回起動時は自動的にセットアップ（依存ライブラリのインストールなど）が行われます。次回以降はすぐに起動します。

## 使い方
1.  **API Key**: Google GenAIのAPIキーを入力します。
2.  **Resolution / Aspect Ratio**: 画質と縦横比を選択します。
3.  **Prompt**: 生成したい画像のイメージを英語(または日本語)で入力します。
4.  **Generate**: ボタンを押して生成開始！
5.  **Download**: 気に入った画像ができたら「Download Image」で保存できます。

## ディレクトリ構成
```
.
├── app/
│   ├── main.py            # アプリケーション本体
│   └── requirements.txt   # 依存ライブラリ一覧
├── run_app.command        # 起動用スクリプト (macOS)
└── README.md              # ドキュメント
```

## ライセンス
MIT License (または任意のライセンス)
