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
        latitude='34.565500',
        longitude='135.487600',
        kofun_type='前方後円墳',
        era='古墳時代中期',
        description='日本最大の前方後円墳。',
        is_confirmed=True,
    )


@pytest.mark.django_db
def test_map_view(client):
    """メイン地図ページが200を返すことを確認"""
    response = client.get('/')
    assert response.status_code == 200


@pytest.mark.django_db
def test_kofun_list_api(client, sample_kofun):
    """古墳一覧APIが正しいJSONを返すことを確認"""
    response = client.get('/api/kofun/')
    assert response.status_code == 200
    data = json.loads(response.content)
    assert len(data) == 1
    assert data[0]['name'] == '大仙古墳'
    assert data[0]['is_confirmed'] is True


@pytest.mark.django_db
def test_kofun_list_api_fields(client, sample_kofun):
    """古墳一覧APIが必要なフィールドを含むことを確認"""
    response = client.get('/api/kofun/')
    data = json.loads(response.content)
    kofun = data[0]
    assert 'id' in kofun
    assert 'name' in kofun
    assert 'latitude' in kofun
    assert 'longitude' in kofun
    assert 'kofun_type' in kofun
    assert 'era' in kofun
    assert 'description' in kofun
    assert 'is_confirmed' in kofun


@pytest.mark.django_db
def test_chat_api_requires_post(client):
    """チャットAPIはPOSTのみ受け付けることを確認"""
    response = client.get('/api/chat/')
    assert response.status_code == 405
