from django.db import models


class Kofun(models.Model):
    """古墳情報モデル"""

    # 種別の選択肢（DB制約ではなくフォームバリデーション上の制限）
    TYPE_CHOICES = [
        ('前方後円墳', '前方後円墳'),
        ('円墳', '円墳'),
        ('方墳', '方墳'),
        ('前方後方墳', '前方後方墳'),
        ('帆立貝形古墳', '帆立貝形古墳'),
    ]

    # 時代の選択肢（DB制約ではなくフォームバリデーション上の制限）
    ERA_CHOICES = [
        ('古墳時代前期', '古墳時代前期'),
        ('古墳時代中期', '古墳時代中期'),
        ('古墳時代後期', '古墳時代後期'),
    ]

    name = models.CharField('古墳名', max_length=100)
    # 地理座標にはDecimalFieldを使用（FloatFieldは精度が保証されないため）
    latitude = models.DecimalField('緯度', max_digits=9, decimal_places=6)
    longitude = models.DecimalField('経度', max_digits=10, decimal_places=6)
    # Pythonの組み込みtype()と衝突しないようkofun_typeとする
    kofun_type = models.CharField('種別', max_length=50, choices=TYPE_CHOICES)
    era = models.CharField('時代', max_length=50, choices=ERA_CHOICES)
    description = models.TextField('解説', blank=True)
    # デフォルトTrueは「登録済み＝確認済み」というポリシーに基づく。AI推測候補はFalseで登録する
    is_confirmed = models.BooleanField('確認済み', default=True)

    class Meta:
        verbose_name = '古墳'
        verbose_name_plural = '古墳一覧'

    def __str__(self):
        return self.name
