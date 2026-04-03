import pytest
from kofun.models import Kofun


@pytest.mark.django_db
def test_kofun_model_creation():
    """Kofunモデルが正しく作成できることを確認"""
    kofun = Kofun.objects.create(
        name='大仙古墳',
        latitude='34.565500',
        longitude='135.487600',
        kofun_type='前方後円墳',
        era='古墳時代中期',
        description='日本最大の前方後円墳。仁徳天皇陵とも呼ばれる。',
        is_confirmed=True,
    )
    assert kofun.name == '大仙古墳'
    assert float(kofun.latitude) == pytest.approx(34.5655, abs=0.001)
    assert float(kofun.longitude) == pytest.approx(135.4876, abs=0.001)
    assert kofun.kofun_type == '前方後円墳'
    assert kofun.era == '古墳時代中期'
    assert kofun.is_confirmed is True
    assert str(kofun) == '大仙古墳'


@pytest.mark.django_db
def test_kofun_default_is_confirmed():
    """is_confirmedのデフォルト値がTrueであることを確認"""
    kofun = Kofun.objects.create(
        name='テスト古墳',
        latitude='34.000000',
        longitude='135.000000',
        kofun_type='円墳',
        era='古墳時代後期',
    )
    assert kofun.is_confirmed is True


@pytest.mark.django_db
def test_kofun_is_confirmed_false():
    """is_confirmed=FalseでAI推測候補を登録できることを確認"""
    kofun = Kofun.objects.create(
        name='AI候補古墳',
        latitude='34.100000',
        longitude='135.100000',
        kofun_type='円墳',
        era='古墳時代後期',
        is_confirmed=False,
    )
    assert kofun.is_confirmed is False


@pytest.mark.django_db
def test_kofun_choices_not_enforced_at_db_level():
    """choicesはフォームバリデーション上の制限であり、DB制約でないことを確認"""
    # ORM経由ではchoices外の値も保存できる（意図した設計）
    kofun = Kofun.objects.create(
        name='不明種別古墳',
        latitude='34.200000',
        longitude='135.200000',
        kofun_type='不明',  # choices外の値
        era='不明',          # choices外の値
    )
    assert kofun.kofun_type == '不明'
    assert kofun.era == '不明'
