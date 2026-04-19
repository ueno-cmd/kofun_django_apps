# 古墳AIマップ 実装計画

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 赤色立体地図＋Claude AIを組み合わせ、古墳の解説・未発見候補地点の推測ができるDjango Webアプリを構築する。

**Architecture:** Djangoテンプレートをフロントエンドとして使用し、Leaflet.jsで地図表示、fetch APIでバックエンドと通信する。バックエンドはDjango ViewがClaude APIを呼び出し、チャット応答・古墳データを返す。

**Tech Stack:** Python 3.11+, Django 5.x, Leaflet.js, anthropic SDK, SQLite

---

## ファイル一覧

| パス | 役割 |
|---|---|
| `manage.py` | Djangoコマンドラインツール |
| `requirements.txt` | 依存パッケージ |
| `config/__init__.py` | プロジェクトパッケージ |
| `config/settings.py` | Django設定（DB・静的ファイル・環境変数） |
| `config/urls.py` | プロジェクトURLルーティング |
| `config/wsgi.py` | WSGIエントリーポイント |
| `kofun/__init__.py` | アプリパッケージ |
| `kofun/models.py` | Kofunモデル定義 |
| `kofun/views.py` | MapView・ChatAPIView・KofunListAPIView |
| `kofun/urls.py` | アプリURLルーティング |
| `kofun/admin.py` | Django管理画面登録 |
| `kofun/fixtures/kofun_dummy.json` | ダミーデータ（20〜30件） |
| `kofun/templates/kofun/map.html` | メイン画面テンプレート |
| `.env` | 環境変数（ANTHROPIC_API_KEY） |
| `tests/test_models.py` | Kofunモデルのテスト |
| `tests/test_views.py` | View・APIエンドポイントのテスト |

---

## Task 1: Djangoプロジェクトの初期セットアップ

**Files:**
- Create: `requirements.txt`
- Create: `config/__init__.py`
- Create: `config/settings.py`
- Create: `config/urls.py`
- Create: `config/wsgi.py`
- Create: `manage.py`
- Create: `.env`

- [ ] **Step 1: 仮想環境を作成してDjangoをインストール**

```bash
cd /mnt/storage/projects/kofun_django_apps
python3 -m venv venv
source venv/bin/activate
pip install django anthropic python-dotenv
pip freeze > requirements.txt
```

- [ ] **Step 2: Djangoプロジェクトを作成**

```bash
django-admin startproject config .
```

- [ ] **Step 3: kofunアプリを作成**

```bash
python manage.py startapp kofun
```

- [ ] **Step 4: .envファイルを作成**

`.env` を作成し、以下を記述（APIキーは実際の値に置き換える）：

```
ANTHROPIC_API_KEY=your_api_key_here
SECRET_KEY=django-insecure-replace-me-with-real-secret-key
DEBUG=True
```

- [ ] **Step 5: config/settings.py を編集**

`config/settings.py` の先頭に以下を追加し、`kofun` アプリを登録する：

```python
from pathlib import Path
import os
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.environ.get('SECRET_KEY', 'django-insecure-fallback')

DEBUG = os.environ.get('DEBUG', 'True') == 'True'

ALLOWED_HOSTS = ['*']

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'kofun',  # 追加
]

# 以降はデフォルト設定のまま
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

STATIC_URL = '/static/'
LANGUAGE_CODE = 'ja'
TIME_ZONE = 'Asia/Tokyo'
```

- [ ] **Step 6: 起動確認**

```bash
python manage.py migrate
python manage.py runserver
```

ブラウザで `http://127.0.0.1:8000/` を開き、Djangoのウェルカムページが表示されることを確認する。

- [ ] **Step 7: コミット**

```bash
git init
git add manage.py requirements.txt config/ kofun/
git commit -m "feat: Djangoプロジェクト初期セットアップ"
```

---

## Task 2: Kofunモデルの定義とテスト

**Files:**
- Create: `kofun/models.py`
- Create: `tests/__init__.py`
- Create: `tests/test_models.py`

- [ ] **Step 1: テストファイルを作成**

`tests/__init__.py` を空ファイルで作成。

`tests/test_models.py` を以下の内容で作成：

```python
import pytest
from kofun.models import Kofun

@pytest.mark.django_db
def test_kofun_model_creation():
    """Kofunモデルが正しく作成できることを確認"""
    kofun = Kofun.objects.create(
        name='大仙古墳',
        latitude=34.5655,
        longitude=135.4876,
        type='前方後円墳',
        era='古墳時代中期',
        description='日本最大の前方後円墳。仁徳天皇陵とも呼ばれる。',
        is_confirmed=True,
    )
    assert kofun.name == '大仙古墳'
    assert kofun.is_confirmed is True
    assert str(kofun) == '大仙古墳'

@pytest.mark.django_db
def test_kofun_default_is_confirmed():
    """is_confirmedのデフォルト値がTrueであることを確認"""
    kofun = Kofun.objects.create(
        name='テスト古墳',
        latitude=34.0,
        longitude=135.0,
        type='円墳',
        era='古墳時代後期',
        description='テスト用古墳',
    )
    assert kofun.is_confirmed is True
```

- [ ] **Step 2: pytestをインストールしてテストが失敗することを確認**

```bash
pip install pytest pytest-django
echo "[pytest]
DJANGO_SETTINGS_MODULE = config.settings
python_files = tests/test_*.py" > pytest.ini
pytest tests/test_models.py -v
```

期待結果：`ImportError: cannot import name 'Kofun' from 'kofun.models'`

- [ ] **Step 3: Kofunモデルを実装**

`kofun/models.py` を以下の内容で書き換える：

```python
from django.db import models


class Kofun(models.Model):
    """古墳情報モデル"""

    # 種別の選択肢
    TYPE_CHOICES = [
        ('前方後円墳', '前方後円墳'),
        ('円墳', '円墳'),
        ('方墳', '方墳'),
        ('前方後方墳', '前方後方墳'),
        ('帆立貝形古墳', '帆立貝形古墳'),
    ]

    # 時代の選択肢
    ERA_CHOICES = [
        ('古墳時代前期', '古墳時代前期'),
        ('古墳時代中期', '古墳時代中期'),
        ('古墳時代後期', '古墳時代後期'),
    ]

    name = models.CharField('古墳名', max_length=100)
    latitude = models.FloatField('緯度')
    longitude = models.FloatField('経度')
    type = models.CharField('種別', max_length=50, choices=TYPE_CHOICES)
    era = models.CharField('時代', max_length=50, choices=ERA_CHOICES)
    description = models.TextField('解説')
    is_confirmed = models.BooleanField('確認済み', default=True)

    class Meta:
        verbose_name = '古墳'
        verbose_name_plural = '古墳一覧'

    def __str__(self):
        return self.name
```

- [ ] **Step 4: マイグレーションを作成して適用**

```bash
python manage.py makemigrations kofun
python manage.py migrate
```

期待結果：`Applying kofun.0001_initial... OK`

- [ ] **Step 5: テストを実行して通過を確認**

```bash
pytest tests/test_models.py -v
```

期待結果：`2 passed`

- [ ] **Step 6: コミット**

```bash
git add kofun/models.py kofun/migrations/ tests/ pytest.ini
git commit -m "feat: Kofunモデル定義とテスト追加"
```

---

## Task 3: ダミーデータの作成とロード

**Files:**
- Create: `kofun/fixtures/kofun_dummy.json`

- [ ] **Step 1: ダミーデータJSONを作成**

`kofun/fixtures/kofun_dummy.json` を以下の内容で作成：

```json
[
  {"model": "kofun.kofun", "pk": 1, "fields": {"name": "大仙古墳（仁徳天皇陵）", "latitude": 34.5655, "longitude": 135.4876, "type": "前方後円墳", "era": "古墳時代中期", "description": "日本最大の前方後円墳。全長約486m。堺市に位置し、世界遺産「百舌鳥・古市古墳群」の中核をなす。", "is_confirmed": true}},
  {"model": "kofun.kofun", "pk": 2, "fields": {"name": "誉田御廟山古墳（応神天皇陵）", "latitude": 34.5485, "longitude": 135.6012, "type": "前方後円墳", "era": "古墳時代中期", "description": "全長約425mの前方後円墳。羽曳野市に位置し、百舌鳥・古市古墳群の一つ。", "is_confirmed": true}},
  {"model": "kofun.kofun", "pk": 3, "fields": {"name": "履中天皇陵古墳", "latitude": 34.5601, "longitude": 135.4812, "type": "前方後円墳", "era": "古墳時代中期", "description": "全長約365mの前方後円墳。堺市に位置し、百舌鳥古墳群の一つ。", "is_confirmed": true}},
  {"model": "kofun.kofun", "pk": 4, "fields": {"name": "箸墓古墳", "latitude": 34.5387, "longitude": 135.8412, "type": "前方後円墳", "era": "古墳時代前期", "description": "全長約278mの前方後円墳。桜井市に位置し、卑弥呼の墓という説もある日本最古級の前方後円墳。", "is_confirmed": true}},
  {"model": "kofun.kofun", "pk": 5, "fields": {"name": "高松塚古墳", "latitude": 34.4587, "longitude": 135.8312, "type": "円墳", "era": "古墳時代後期", "description": "直径約23mの円墳。明日香村に位置し、極彩色壁画で有名。1972年に発掘され、国宝に指定。", "is_confirmed": true}},
  {"model": "kofun.kofun", "pk": 6, "fields": {"name": "キトラ古墳", "latitude": 34.4512, "longitude": 135.8156, "type": "円墳", "era": "古墳時代後期", "description": "直径約13mの円墳。明日香村に位置し、四神（青龍・白虎・朱雀・玄武）の壁画が描かれている。", "is_confirmed": true}},
  {"model": "kofun.kofun", "pk": 7, "fields": {"name": "石舞台古墳", "latitude": 34.4712, "longitude": 135.8256, "type": "方墳", "era": "古墳時代後期", "description": "一辺約55mの方墳。明日香村に位置し、蘇我馬子の墓と伝わる。巨大な露出した石室が特徴。", "is_confirmed": true}},
  {"model": "kofun.kofun", "pk": 8, "fields": {"name": "今城塚古墳", "latitude": 34.8512, "longitude": 135.6356, "type": "前方後円墳", "era": "古墳時代中期", "description": "全長約190mの前方後円墳。高槻市に位置し、継体天皇の真の陵墓と考えられている。", "is_confirmed": true}},
  {"model": "kofun.kofun", "pk": 9, "fields": {"name": "西都原古墳群・仲哀天皇陵古墳", "latitude": 34.5712, "longitude": 135.6056, "type": "前方後円墳", "era": "古墳時代中期", "description": "全長約242mの前方後円墳。羽曳野市に位置する百舌鳥・古市古墳群の一つ。", "is_confirmed": true}},
  {"model": "kofun.kofun", "pk": 10, "fields": {"name": "見瀬丸山古墳", "latitude": 34.5012, "longitude": 135.8356, "type": "前方後円墳", "era": "古墳時代後期", "description": "全長約310mの前方後円墳。橿原市に位置し、奈良県最大の古墳。欽明天皇陵とも比定される。", "is_confirmed": true}},
  {"model": "kofun.kofun", "pk": 11, "fields": {"name": "五色塚古墳", "latitude": 34.6312, "longitude": 135.0056, "type": "前方後円墳", "era": "古墳時代中期", "description": "全長約194mの前方後円墳。神戸市垂水区に位置し、葺石が復元整備された兵庫県最大の古墳。", "is_confirmed": true}},
  {"model": "kofun.kofun", "pk": 12, "fields": {"name": "津堂城山古墳", "latitude": 34.5612, "longitude": 135.6256, "type": "前方後円墳", "era": "古墳時代中期", "description": "全長約208mの前方後円墳。藤井寺市に位置する百舌鳥・古市古墳群の一つ。", "is_confirmed": true}},
  {"model": "kofun.kofun", "pk": 13, "fields": {"name": "丸山古墳（羽曳野）", "latitude": 34.5412, "longitude": 135.5956, "type": "前方後円墳", "era": "古墳時代中期", "description": "全長約227mの前方後円墳。羽曳野市に位置する百舌鳥・古市古墳群の一つ。", "is_confirmed": true}},
  {"model": "kofun.kofun", "pk": 14, "fields": {"name": "桜井茶臼山古墳", "latitude": 34.5187, "longitude": 135.8512, "type": "前方後円墳", "era": "古墳時代前期", "description": "全長約207mの前方後円墳。桜井市に位置し、4世紀前半の築造とされる。", "is_confirmed": true}},
  {"model": "kofun.kofun", "pk": 15, "fields": {"name": "メスリ山古墳", "latitude": 34.5287, "longitude": 135.8612, "type": "前方後円墳", "era": "古墳時代前期", "description": "全長約224mの前方後円墳。桜井市に位置し、4世紀前半の築造とされる。巨大な円筒埴輪が出土。", "is_confirmed": true}},
  {"model": "kofun.kofun", "pk": 16, "fields": {"name": "天王山古墳", "latitude": 34.5887, "longitude": 135.7812, "type": "前方後方墳", "era": "古墳時代前期", "description": "全長約60mの前方後方墳。奈良市に位置する初期古墳の一つ。", "is_confirmed": true}},
  {"model": "kofun.kofun", "pk": 17, "fields": {"name": "ニサンザイ古墳", "latitude": 34.5512, "longitude": 135.4956, "type": "前方後円墳", "era": "古墳時代中期", "description": "全長約300mの前方後円墳。堺市に位置する百舌鳥古墳群の一つ。", "is_confirmed": true}},
  {"model": "kofun.kofun", "pk": 18, "fields": {"name": "岡ミサンザイ古墳（仲哀天皇陵）", "latitude": 34.5637, "longitude": 135.6137, "type": "前方後円墳", "era": "古墳時代中期", "description": "全長約245mの前方後円墳。藤井寺市に位置する百舌鳥・古市古墳群の一つ。", "is_confirmed": true}},
  {"model": "kofun.kofun", "pk": 19, "fields": {"name": "峯ヶ塚古墳", "latitude": 34.5362, "longitude": 135.6062, "type": "前方後円墳", "era": "古墳時代後期", "description": "全長約96mの前方後円墳。羽曳野市に位置し、金銅製馬具などの豪華副葬品が出土。", "is_confirmed": true}},
  {"model": "kofun.kofun", "pk": 20, "fields": {"name": "古市大溝古墳", "latitude": 34.5462, "longitude": 135.6162, "type": "円墳", "era": "古墳時代後期", "description": "直径約30mの円墳。羽曳野市に位置する古市古墳群の陪塚の一つ。", "is_confirmed": true}},
  {"model": "kofun.kofun", "pk": 21, "fields": {"name": "鑵子塚古墳", "latitude": 34.6012, "longitude": 135.7212, "type": "前方後円墳", "era": "古墳時代前期", "description": "全長約100mの前方後円墳。奈良市に位置し、4世紀の築造とされる。", "is_confirmed": true}},
  {"model": "kofun.kofun", "pk": 22, "fields": {"name": "富雄丸山古墳", "latitude": 34.6712, "longitude": 135.6912, "type": "円墳", "era": "古墳時代前期", "description": "直径約109mの円墳。奈良市に位置し、日本最大の円墳。2023年に蛇行剣と盾形銅鏡が出土し注目を集めた。", "is_confirmed": true}},
  {"model": "kofun.kofun", "pk": 23, "fields": {"name": "黒塚古墳", "latitude": 34.5512, "longitude": 135.8212, "type": "前方後円墳", "era": "古墳時代前期", "description": "全長約130mの前方後円墳。天理市に位置し、三角縁神獣鏡33面が出土した。", "is_confirmed": true}},
  {"model": "kofun.kofun", "pk": 24, "fields": {"name": "椿井大塚山古墳", "latitude": 34.7512, "longitude": 135.7912, "type": "前方後円墳", "era": "古墳時代前期", "description": "全長約175mの前方後円墳。木津川市に位置し、三角縁神獣鏡が多数出土。", "is_confirmed": true}},
  {"model": "kofun.kofun", "pk": 25, "fields": {"name": "行灯山古墳（崇神天皇陵）", "latitude": 34.5812, "longitude": 135.8412, "type": "前方後円墳", "era": "古墳時代前期", "description": "全長約242mの前方後円墳。天理市に位置し、崇神天皇陵として宮内庁が管理する。", "is_confirmed": true}}
]
```

- [ ] **Step 2: ダミーデータをロード**

```bash
python manage.py loaddata kofun/fixtures/kofun_dummy.json
```

期待結果：`Installed 25 object(s) from 1 fixture(s)`

- [ ] **Step 3: 確認**

```bash
python manage.py shell -c "from kofun.models import Kofun; print(Kofun.objects.count())"
```

期待結果：`25`

- [ ] **Step 4: コミット**

```bash
git add kofun/fixtures/
git commit -m "feat: 古墳ダミーデータ25件追加（大阪・奈良エリア）"
```

---

## Task 4: KofunListAPIView と ChatAPIView の実装

**Files:**
- Modify: `kofun/views.py`
- Modify: `kofun/urls.py`
- Modify: `config/urls.py`
- Modify: `kofun/admin.py`
- Create: `tests/test_views.py`

- [ ] **Step 1: テストを作成**

`tests/test_views.py` を以下の内容で作成：

```python
import json
import pytest
from django.test import Client
from kofun.models import Kofun


@pytest.fixture
def client():
    return Client()


@pytest.fixture
def sample_kofun(db):
    return Kofun.objects.create(
        name='大仙古墳',
        latitude=34.5655,
        longitude=135.4876,
        type='前方後円墳',
        era='古墳時代中期',
        description='日本最大の前方後円墳。',
        is_confirmed=True,
    )


@pytest.mark.django_db
def test_kofun_list_api(client, sample_kofun):
    """古墳一覧APIが正しいJSONを返すことを確認"""
    response = client.get('/api/kofun/')
    assert response.status_code == 200
    data = json.loads(response.content)
    assert len(data) == 1
    assert data[0]['name'] == '大仙古墳'
    assert data[0]['latitude'] == 34.5655
    assert data[0]['longitude'] == 135.4876
    assert data[0]['is_confirmed'] is True


@pytest.mark.django_db
def test_map_view(client):
    """メイン地図ページが200を返すことを確認"""
    response = client.get('/')
    assert response.status_code == 200
```

- [ ] **Step 2: テストが失敗することを確認**

```bash
pytest tests/test_views.py -v
```

期待結果：`ERROR` または `404 != 200`（URLが未定義のため）

- [ ] **Step 3: kofun/admin.py を実装**

```python
from django.contrib import admin
from .models import Kofun


@admin.register(Kofun)
class KofunAdmin(admin.ModelAdmin):
    """古墳管理画面"""
    list_display = ('name', 'type', 'era', 'latitude', 'longitude', 'is_confirmed')
    list_filter = ('type', 'era', 'is_confirmed')
    search_fields = ('name',)
```

- [ ] **Step 4: kofun/views.py を実装**

```python
import json
import re
import os
import anthropic
from django.shortcuts import render
from django.http import JsonResponse
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from .models import Kofun

# システムプロンプト
SYSTEM_PROMPT = """あなたは古墳専門の考古学AIアシスタントです。
赤色立体地図の地形データと既知古墳の分布パターンをもとに、
未発見古墳の候補地点を推測する専門家として振る舞ってください。
観光案内や解説を求められた場合は、親しみやすく分かりやすい日本語で回答してください。
未発見古墳の候補地点を推測する際は、必ず以下の形式で緯度・経度を含めてください：
「候補地点：緯度XX.XXXX、経度XXX.XXXX」"""


class MapView(View):
    """メイン地図画面"""

    def get(self, request):
        return render(request, 'kofun/map.html')


class KofunListAPIView(View):
    """古墳一覧を返すAPIエンドポイント"""

    def get(self, request):
        kofuns = Kofun.objects.all().values(
            'id', 'name', 'latitude', 'longitude',
            'type', 'era', 'description', 'is_confirmed'
        )
        return JsonResponse(list(kofuns), safe=False)


@method_decorator(csrf_exempt, name='dispatch')
class ChatAPIView(View):
    """Claude APIを呼び出してチャット応答を返すエンドポイント"""

    def post(self, request):
        try:
            body = json.loads(request.body)
            user_message = body.get('message', '').strip()
            if not user_message:
                return JsonResponse({'error': 'メッセージが空です'}, status=400)

            # 近隣古墳の情報をコンテキストとして追加
            kofun_context = self._build_kofun_context(body.get('bounds'))

            # Claude APIを呼び出す
            client = anthropic.Anthropic(api_key=os.environ.get('ANTHROPIC_API_KEY'))
            message = client.messages.create(
                model='claude-opus-4-6',
                max_tokens=1024,
                system=SYSTEM_PROMPT + kofun_context,
                messages=[{'role': 'user', 'content': user_message}],
            )
            ai_response = message.content[0].text

            # 応答から候補地点座標を抽出
            candidates = self._extract_candidates(ai_response)

            return JsonResponse({
                'response': ai_response,
                'candidates': candidates,
            })

        except anthropic.APIError as e:
            return JsonResponse({'error': f'AI APIエラー: {str(e)}'}, status=500)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'リクエストの形式が不正です'}, status=400)

    def _build_kofun_context(self, bounds):
        """選択エリア内の既知古墳情報をコンテキスト文字列として構築する"""
        if not bounds:
            # 全古墳リストを簡潔に返す
            kofuns = Kofun.objects.filter(is_confirmed=True)
            if not kofuns.exists():
                return ''
            names = '、'.join([k.name for k in kofuns[:10]])
            return f'\n\n【参考：近隣の主な古墳】{names} など'

        # バウンズ内の古墳を取得
        south = bounds.get('south', 0)
        north = bounds.get('north', 0)
        west = bounds.get('west', 0)
        east = bounds.get('east', 0)

        kofuns = Kofun.objects.filter(
            is_confirmed=True,
            latitude__gte=south,
            latitude__lte=north,
            longitude__gte=west,
            longitude__lte=east,
        )

        if not kofuns.exists():
            return '\n\n【選択エリア内の既知古墳】なし'

        context = '\n\n【選択エリア内の既知古墳】\n'
        for k in kofuns:
            context += f'- {k.name}（{k.type}、{k.era}）緯度{k.latitude}、経度{k.longitude}\n'
        return context

    def _extract_candidates(self, text):
        """AIの応答テキストから「候補地点：緯度XX.XXXX、経度XXX.XXXX」形式の座標を抽出する"""
        pattern = r'候補地点[：:]\s*緯度\s*(\d+\.\d+)[、,]\s*経度\s*(\d+\.\d+)'
        matches = re.findall(pattern, text)
        return [
            {'latitude': float(lat), 'longitude': float(lng)}
            for lat, lng in matches
        ]
```

- [ ] **Step 5: kofun/urls.py を作成**

```python
from django.urls import path
from . import views

urlpatterns = [
    path('', views.MapView.as_view(), name='map'),
    path('api/kofun/', views.KofunListAPIView.as_view(), name='kofun-list'),
    path('api/chat/', views.ChatAPIView.as_view(), name='chat'),
]
```

- [ ] **Step 6: config/urls.py を編集**

```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('kofun.urls')),
]
```

- [ ] **Step 7: テストを実行して通過を確認**

```bash
pytest tests/test_views.py -v
```

期待結果：`2 passed`（ChatAPIViewはAPIキー不要のテストのみ）

- [ ] **Step 8: コミット**

```bash
git add kofun/views.py kofun/urls.py kofun/admin.py config/urls.py tests/test_views.py
git commit -m "feat: MapView・KofunListAPIView・ChatAPIView実装"
```

---

## Task 5: メイン画面テンプレートの実装

**Files:**
- Create: `kofun/templates/kofun/map.html`

- [ ] **Step 1: テンプレートディレクトリを作成**

```bash
mkdir -p kofun/templates/kofun
```

- [ ] **Step 2: map.html を作成**

`kofun/templates/kofun/map.html` を以下の内容で作成：

```html
<!DOCTYPE html>
<html lang="ja">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>古墳AIマップ</title>

  <!-- Leaflet.js -->
  <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
  <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>

  <!-- Leaflet.draw（矩形選択プラグイン） -->
  <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/leaflet.draw/1.0.4/leaflet.draw.css" />
  <script src="https://cdnjs.cloudflare.com/ajax/libs/leaflet.draw/1.0.4/leaflet.draw.js"></script>

  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }

    body {
      font-family: 'Hiragino Kaku Gothic ProN', 'Meiryo', sans-serif;
      display: flex;
      flex-direction: column;
      height: 100vh;
      background: #1a1a2e;
      color: #e0e0e0;
    }

    /* ヘッダー */
    header {
      background: #16213e;
      padding: 12px 20px;
      border-bottom: 2px solid #e94560;
      flex-shrink: 0;
    }

    header h1 {
      font-size: 1.4rem;
      color: #e94560;
      letter-spacing: 2px;
    }

    header p {
      font-size: 0.8rem;
      color: #888;
      margin-top: 2px;
    }

    /* メインコンテンツ */
    .main-content {
      display: flex;
      flex: 1;
      overflow: hidden;
    }

    /* 地図エリア */
    #map {
      flex: 1;
      z-index: 1;
    }

    /* チャットパネル */
    .chat-panel {
      width: 380px;
      flex-shrink: 0;
      background: #16213e;
      border-left: 2px solid #0f3460;
      display: flex;
      flex-direction: column;
    }

    .chat-panel-header {
      padding: 12px 16px;
      background: #0f3460;
      font-size: 0.9rem;
      font-weight: bold;
      color: #e94560;
      border-bottom: 1px solid #1a4a8a;
    }

    /* チャットメッセージ表示エリア */
    #chat-messages {
      flex: 1;
      overflow-y: auto;
      padding: 12px;
      display: flex;
      flex-direction: column;
      gap: 10px;
    }

    .message {
      max-width: 90%;
      padding: 10px 14px;
      border-radius: 12px;
      font-size: 0.85rem;
      line-height: 1.6;
      white-space: pre-wrap;
    }

    .message.user {
      background: #0f3460;
      align-self: flex-end;
      border-bottom-right-radius: 4px;
      color: #b0c4de;
    }

    .message.ai {
      background: #1e3a5f;
      align-self: flex-start;
      border-bottom-left-radius: 4px;
      color: #e0e0e0;
    }

    .message.system {
      background: #2a1a2e;
      align-self: center;
      color: #888;
      font-size: 0.75rem;
      font-style: italic;
    }

    .message.loading {
      background: #1e3a5f;
      align-self: flex-start;
      color: #888;
    }

    /* チャット入力エリア */
    .chat-input-area {
      padding: 12px;
      border-top: 1px solid #0f3460;
      display: flex;
      flex-direction: column;
      gap: 8px;
    }

    #chat-input {
      width: 100%;
      padding: 10px;
      background: #0f3460;
      border: 1px solid #1a4a8a;
      border-radius: 8px;
      color: #e0e0e0;
      font-size: 0.85rem;
      resize: none;
      font-family: inherit;
    }

    #chat-input:focus {
      outline: none;
      border-color: #e94560;
    }

    .chat-buttons {
      display: flex;
      gap: 8px;
    }

    button {
      padding: 8px 14px;
      border: none;
      border-radius: 6px;
      cursor: pointer;
      font-size: 0.8rem;
      font-family: inherit;
      transition: background 0.2s;
    }

    #send-btn {
      flex: 1;
      background: #e94560;
      color: white;
      font-weight: bold;
    }

    #send-btn:hover { background: #c73652; }
    #send-btn:disabled { background: #555; cursor: not-allowed; }

    #rect-select-btn {
      background: #0f3460;
      color: #e0e0e0;
      border: 1px solid #1a4a8a;
    }

    #rect-select-btn:hover { background: #1a4a8a; }
    #rect-select-btn.active { background: #e94560; border-color: #e94560; }

    /* レジェンド */
    .legend {
      font-size: 0.75rem;
      color: #888;
      text-align: center;
      padding: 4px 0;
    }

    .legend span { margin: 0 8px; }
  </style>
</head>
<body>

<header>
  <h1>⛰ 古墳AIマップ</h1>
  <p>赤色立体地図 × Claude AI で古墳を探索・推測する</p>
</header>

<div class="main-content">
  <!-- 地図エリア -->
  <div id="map"></div>

  <!-- チャットパネル -->
  <div class="chat-panel">
    <div class="chat-panel-header">🤖 古墳AIアシスタント</div>

    <div id="chat-messages">
      <div class="message system">地図上の古墳マーカーをクリックするか、チャットで質問してください。<br>矩形選択ボタンでエリアを選ぶと未発見古墳を推測します。</div>
    </div>

    <div class="chat-input-area">
      <div class="legend">
        <span>🔴 確認済み古墳</span>
        <span>🟡 AI推測候補</span>
      </div>
      <textarea id="chat-input" rows="3" placeholder="古墳について質問してください..."></textarea>
      <div class="chat-buttons">
        <button id="rect-select-btn" title="地図上でエリアを矩形選択して未発見古墳を推測">📐 エリア選択</button>
        <button id="send-btn">送信</button>
      </div>
    </div>
  </div>
</div>

<script>
// ========================
// 地図の初期化（大阪・奈良中心）
// ========================
const map = L.map('map').setView([34.55, 135.65], 10);

// 赤色立体地図タイル（国土地理院）
L.tileLayer('https://cyberjapandata.gsi.go.jp/xyz/sekishoku/{z}/{x}/{y}.png', {
  attribution: '&copy; <a href="https://maps.gsi.go.jp/development/ichiran.html">国土地理院</a>',
  maxZoom: 18,
}).addTo(map);

// ========================
// マーカーアイコン定義
// ========================
const confirmedIcon = L.divIcon({
  html: '<div style="width:16px;height:16px;background:#e94560;border:2px solid #fff;border-radius:50%;box-shadow:0 0 6px rgba(233,69,96,0.8);"></div>',
  className: '',
  iconSize: [16, 16],
  iconAnchor: [8, 8],
  popupAnchor: [0, -10],
});

const candidateIcon = L.divIcon({
  html: '<div style="width:14px;height:14px;background:#f0c040;border:2px solid #fff;border-radius:50%;box-shadow:0 0 6px rgba(240,192,64,0.8);"></div>',
  className: '',
  iconSize: [14, 14],
  iconAnchor: [7, 7],
  popupAnchor: [0, -8],
});

// ========================
// 古墳データの読み込みとマーカー表示
// ========================
let selectedBounds = null;
let candidateMarkers = [];

async function loadKofunMarkers() {
  const res = await fetch('/api/kofun/');
  const kofuns = await res.json();
  kofuns.forEach(k => {
    const marker = L.marker([k.latitude, k.longitude], { icon: confirmedIcon });
    marker.bindPopup(`
      <strong>${k.name}</strong><br>
      種別：${k.type}<br>
      時代：${k.era}<br>
      <button onclick="askAboutKofun('${k.name}')"
        style="margin-top:6px;padding:4px 10px;background:#e94560;color:#fff;border:none;border-radius:4px;cursor:pointer;">
        AIに聞く
      </button>
    `);
    marker.addTo(map);
  });
}

loadKofunMarkers();

// ========================
// Leaflet.draw による矩形選択
// ========================
const drawnItems = new L.FeatureGroup();
map.addLayer(drawnItems);

const drawControl = new L.Control.Draw({
  draw: {
    rectangle: true,
    polygon: false,
    polyline: false,
    circle: false,
    marker: false,
    circlemarker: false,
  },
  edit: { featureGroup: drawnItems },
});

let drawActive = false;
const rectBtn = document.getElementById('rect-select-btn');

rectBtn.addEventListener('click', () => {
  if (!drawActive) {
    // 矩形描画モード開始
    map.addControl(drawControl);
    new L.Draw.Rectangle(map, drawControl.options.draw.rectangle).enable();
    rectBtn.classList.add('active');
    rectBtn.textContent = '✕ キャンセル';
    drawActive = true;
  } else {
    // キャンセル
    map.removeControl(drawControl);
    drawnItems.clearLayers();
    rectBtn.classList.remove('active');
    rectBtn.textContent = '📐 エリア選択';
    drawActive = false;
    selectedBounds = null;
  }
});

map.on(L.Draw.Event.CREATED, function(event) {
  drawnItems.clearLayers();
  drawnItems.addLayer(event.layer);
  selectedBounds = event.layer.getBounds();

  // 選択エリア情報をチャットにセット
  const sw = selectedBounds.getSouthWest();
  const ne = selectedBounds.getNorthEast();
  const inputEl = document.getElementById('chat-input');
  inputEl.value = `選択エリア（南西：緯度${sw.lat.toFixed(4)}, 経度${sw.lng.toFixed(4)} / 北東：緯度${ne.lat.toFixed(4)}, 経度${ne.lng.toFixed(4)}）の地形から、未発見古墳の候補地点を推測してください。`;

  // ボタンをリセット
  rectBtn.classList.remove('active');
  rectBtn.textContent = '📐 エリア選択';
  drawActive = false;

  addMessage('system', `エリアを選択しました。「送信」ボタンで未発見古墳を推測します。`);
});

// ========================
// チャット機能
// ========================
function addMessage(role, text) {
  const container = document.getElementById('chat-messages');
  const div = document.createElement('div');
  div.className = `message ${role}`;
  div.textContent = text;
  container.appendChild(div);
  container.scrollTop = container.scrollHeight;
  return div;
}

function addCandidateMarkers(candidates) {
  // 既存の候補マーカーを削除
  candidateMarkers.forEach(m => map.removeLayer(m));
  candidateMarkers = [];

  candidates.forEach((c, i) => {
    const marker = L.marker([c.latitude, c.longitude], { icon: candidateIcon });
    marker.bindPopup(`
      <strong>AI推測候補 ${i + 1}</strong><br>
      緯度：${c.latitude.toFixed(4)}<br>
      経度：${c.longitude.toFixed(4)}
    `);
    marker.addTo(map);
    candidateMarkers.push(marker);
  });
}

async function sendMessage(message) {
  const sendBtn = document.getElementById('send-btn');
  sendBtn.disabled = true;

  addMessage('user', message);
  const loadingDiv = addMessage('loading', 'AIが考えています...');

  // バウンズ情報を構築
  let boundsData = null;
  if (selectedBounds) {
    const sw = selectedBounds.getSouthWest();
    const ne = selectedBounds.getNorthEast();
    boundsData = { south: sw.lat, north: ne.lat, west: sw.lng, east: ne.lng };
  }

  try {
    const res = await fetch('/api/chat/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message, bounds: boundsData }),
    });

    const data = await res.json();
    loadingDiv.remove();

    if (data.error) {
      addMessage('system', `エラー: ${data.error}`);
    } else {
      addMessage('ai', data.response);
      if (data.candidates && data.candidates.length > 0) {
        addCandidateMarkers(data.candidates);
        addMessage('system', `🟡 ${data.candidates.length}件の候補地点を地図に表示しました。`);
      }
    }
  } catch (e) {
    loadingDiv.remove();
    addMessage('system', 'ネットワークエラーが発生しました。');
  }

  // エリア選択をリセット
  selectedBounds = null;
  drawnItems.clearLayers();
  sendBtn.disabled = false;
}

// マーカークリックからAIに質問する関数
function askAboutKofun(name) {
  const input = document.getElementById('chat-input');
  input.value = `${name}について詳しく教えてください。`;
  map.closePopup();
}

// 送信ボタン
document.getElementById('send-btn').addEventListener('click', () => {
  const input = document.getElementById('chat-input');
  const msg = input.value.trim();
  if (!msg) return;
  input.value = '';
  sendMessage(msg);
});

// Enterキーで送信（Shift+Enterは改行）
document.getElementById('chat-input').addEventListener('keydown', (e) => {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault();
    document.getElementById('send-btn').click();
  }
});
</script>
</body>
</html>
```

- [ ] **Step 3: 動作確認**

```bash
python manage.py runserver
```

ブラウザで `http://127.0.0.1:8000/` を開き、以下を確認：
- 赤色立体地図が表示される
- 赤いマーカーが25件表示される
- マーカーをクリックするとポップアップが表示される
- チャットパネルが右側に表示される

- [ ] **Step 4: コミット**

```bash
git add kofun/templates/
git commit -m "feat: メイン画面テンプレート実装（地図＋チャットパネル）"
```

---

## Task 6: Claude APIキーの設定と動作確認

**Files:**
- Modify: `.env`

- [ ] **Step 1: Anthropic APIキーを取得して.envに設定**

`.env` の `ANTHROPIC_API_KEY` に実際のキーを設定する：

```
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxxxxxxxxx
SECRET_KEY=django-insecure-replace-me-with-real-secret-key
DEBUG=True
```

- [ ] **Step 2: サーバーを起動して動作確認**

```bash
python manage.py runserver
```

- [ ] **Step 3: チャット動作確認**

ブラウザで以下を試す：
1. チャットで「大仙古墳について教えてください」と送信 → AIが解説を返すことを確認
2. 「エリア選択」ボタンを押して大阪・奈良エリアをドラッグ選択 → 自動メッセージが入力されることを確認
3. 送信して候補地点が黄色マーカーで表示されることを確認

- [ ] **Step 4: 最終コミット**

```bash
git add .env
git commit -m "feat: 古墳AIマップ 全機能実装完了"
```

---

## テスト実行コマンド一覧

```bash
# 全テスト実行
pytest tests/ -v

# モデルテストのみ
pytest tests/test_models.py -v

# Viewテストのみ
pytest tests/test_views.py -v
```

## 動作確認チェックリスト

- [ ] `http://127.0.0.1:8000/` で地図が表示される
- [ ] `http://127.0.0.1:8000/api/kofun/` でJSON（25件）が返る
- [ ] 赤色立体地図タイルが表示される
- [ ] 古墳マーカー（赤）が25件表示される
- [ ] マーカークリックでポップアップが表示される
- [ ] 「AIに聞く」ボタンでチャット入力欄に質問がセットされる
- [ ] チャット送信でAIが応答する
- [ ] エリア選択→送信で黄色の候補マーカーが地図に表示される
