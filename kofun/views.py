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
回答は200字以内で簡潔にまとめてください。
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
            'kofun_type', 'era', 'description', 'is_confirmed'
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
                max_tokens=600,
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
            context += f'- {k.name}（{k.kofun_type}、{k.era}）緯度{k.latitude}、経度{k.longitude}\n'
        return context

    def _extract_candidates(self, text):
        """AIの応答テキストから「候補地点：緯度XX.XXXX、経度XXX.XXXX」形式の座標を抽出する"""
        pattern = r'候補地点[：:]\s*緯度\s*(\d+\.\d+)[、,]\s*経度\s*(\d+\.\d+)'
        matches = re.findall(pattern, text)
        return [
            {'latitude': float(lat), 'longitude': float(lng)}
            for lat, lng in matches
        ]
