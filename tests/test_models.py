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
